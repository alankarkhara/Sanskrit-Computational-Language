"""P5.16: durable single-use permits for bounded pure calculations.
Trusted local SQLite ledger; no external effects or distributed exactly-once claim.
"""
import sqlite3
import re
from copy import deepcopy
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from rc5 import e426_control as c
w=c.w
PROFILE='P5.16'
ID=re.compile(r'[0-9a-f]{32}')

def issue(binding,nonce,ledger_id,key):
    if type(nonce) is not str or not ID.fullmatch(nonce):raise ValueError('permit identity')
    if type(ledger_id) is not str or not ID.fullmatch(ledger_id):raise ValueError('ledger identity')
    b=dict(profile=PROFILE,nonce=nonce,ledger=ledger_id,binding=deepcopy(binding))
    return dict(body=b,signature=w.sign(key,b))

def valid(a,b,ledger_id,pub):
    try:
        n=a['body']['nonce']
        return type(n) is str and bool(ID.fullmatch(n)) and w._check(a,dict(profile=PROFILE,nonce=n,ledger=ledger_id,binding=b),pub)
    except (ValueError,TypeError,KeyError,AttributeError):return False

class Ledger:
    def __init__(self,path,ledger_id):
        if type(ledger_id) is not str or not ID.fullmatch(ledger_id) or str(path)==':memory:':raise ValueError('durable ledger required')
        self.path=str(path);self.identity=ledger_id
        with self.tx() as db:
            db.execute('CREATE TABLE IF NOT EXISTS meta (id TEXT PRIMARY KEY CHECK(length(id)=32))')
            rows=db.execute('SELECT id FROM meta').fetchall()
            if not rows:db.execute('INSERT INTO meta VALUES (?)',(ledger_id,))
            elif rows!=[(ledger_id,)]:raise ValueError('ledger identity mismatch')
            db.execute('CREATE TABLE IF NOT EXISTS permits (nonce TEXT PRIMARY KEY, permit TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN (\'reserved\',\'computed\',\'failed\')), receipt TEXT)')
    @contextmanager
    def tx(self):
        db=sqlite3.connect(self.path,timeout=15,isolation_level=None)
        try:
            db.execute('PRAGMA synchronous=FULL');db.execute('BEGIN IMMEDIATE');yield db;db.commit()
        except BaseException:db.rollback();raise
        finally:db.close()
    def reserve(self,jobs,pub):
        # Validate the whole wave before consuming any permit.
        rows=[]
        for b,a in jobs:
            if not valid(a,b,self.identity,pub):raise ValueError('invalid single-use permit')
            rows.append((a['body']['nonce'],w.canonical(a)))
        try:
            with self.tx() as db:
                db.executemany("INSERT INTO permits VALUES (?,?,'reserved',NULL)",rows)
        except sqlite3.IntegrityError as exc:raise ValueError('permit already consumed') from exc
    def finish(self,a,receipt,state):
        if state not in ('computed','failed'):raise ValueError('terminal state')
        with self.tx() as db:
            n=db.execute("UPDATE permits SET state=?,receipt=? WHERE nonce=? AND permit=? AND state='reserved'",(state,w.canonical(receipt),a['body']['nonce'],w.canonical(a))).rowcount
            if n!=1:raise ValueError('no matching reservation')
    def lookup(self,nonce):
        with self.tx() as db:return db.execute('SELECT permit,state,receipt FROM permits WHERE nonce=?',(nonce,)).fetchone()

def receipt_body(a,status,result=None,error=None):
    return dict(profile=PROFILE,ledger=a['body']['ledger'],nonce=a['body']['nonce'],permit_digest=w.digest(a),status=status,result=result,error=error,external_effects=False)

def execute(x,session,head,authorize,controller_pub,result_key,workflow_key,ledger,workers=4,cache=None):
    if type(workers) is not int or not 1<=workers<=8:raise ValueError('worker budget')
    if any(type(v) is not str or not v for v in (session,head)):raise ValueError('binding identifiers')
    x=deepcopy(x);compiled=c.plan(x);prior={};waves=[];receipts={}
    def compute(b,source,a):
        try:r=c.body(b,source,a,cache)
        except Exception as exc:
            rb=receipt_body(a,'failed',error=type(exc).__name__);rr=dict(body=rb,signature=w.sign(result_key,rb));ledger.finish(a,rr,'failed');raise
        result=dict(body=r,signature=w.sign(result_key,r));rb=receipt_body(a,'computed',result=w.digest(result));rr=dict(body=rb,signature=w.sign(result_key,rb));ledger.finish(a,rr,'computed')
        return dict(status='computed',permit=a,result=result),rr
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for wave in c.p._waves(list(compiled[0][0]),compiled[1]):
            waves.append(wave);jobs={};pending={}
            for k in wave:
                status,b,source=c.decision(x,compiled,k,prior,session,head)
                if status!='computed':pending[k]={'status':status};continue
                jobs[k]=(b,source,deepcopy(authorize(deepcopy(b))))
            ledger.reserve([(b,a) for b,_,a in jobs.values()],controller_pub)
            futures={k:pool.submit(compute,*job) for k,job in jobs.items()}
            for k in wave:
                if k in futures:prior[k],receipts[k]=futures[k].result()
                else:prior[k]=pending[k]
    b=dict(profile=PROFILE,ledger=ledger.identity,session=session,head=head,input_digest=w.digest(x),waves=waves,records=prior,receipts=receipts,external_effects=False)
    return dict(body=b,signature=w.sign(workflow_key,b))

def verify(record,x,session,head,controller_pub,result_pub,workflow_pub,ledger):
    try:
        compiled=c.plan(x);prior={};waves=[];receipts={};supplied=record['body']['records'];rr=record['body']['receipts'];seen=set()
        if set(supplied)!=set(compiled[0][0]):return False
        for wave in c.p._waves(list(compiled[0][0]),compiled[1]):
            waves.append(wave);pending={}
            for k in wave:
                status,b,source=c.decision(x,compiled,k,prior,session,head);r=supplied[k]
                if status!='computed':
                    if r!={'status':status}:return False
                else:
                    if set(r)!={'status','permit','result'} or r['status']!='computed':return False
                    a=r['permit'];n=a['body']['nonce']
                    if n in seen or not valid(a,b,ledger.identity,controller_pub):return False
                    seen.add(n)
                    if not w._check(r['result'],c.body(b,source,a),result_pub):return False
                    if not w._check(rr[k],receipt_body(a,'computed',result=w.digest(r['result'])),result_pub):return False
                    if ledger.lookup(n)!=(w.canonical(a),'computed',w.canonical(rr[k])):return False
                    receipts[k]=rr[k]
                pending[k]=r
            prior.update(pending)
        if set(receipts)!=set(rr):return False
        b=dict(profile=PROFILE,ledger=ledger.identity,session=session,head=head,input_digest=w.digest(x),waves=waves,records=prior,receipts=receipts,external_effects=False)
        return w._check(record,b,workflow_pub)
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError,sqlite3.Error):return False
