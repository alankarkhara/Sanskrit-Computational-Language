"""Atomic local simulator workflow; no external effects. Trusted ledger and controller.
Each step is an E4.28 input and payload. A delivery reference is resolved only
from an earlier signed step. Whole workflow commits atomically, including receipts.
"""
from copy import deepcopy
import json, re, sqlite3
from rc5 import e428_operations as op
w=op.w
PROFILE='P5.18'

def validate(plan):
    if type(plan) is not list or not 1<=len(plan)<=32: raise ValueError('workflow budget')
    for i,step in enumerate(plan):
        if type(step) is not dict or set(step)!={'input','payload'} or type(step['payload']) is not dict: raise ValueError('step contract')
        p=step['payload']
        if 'delivery_from' in p and (set(p)!={'delivery_from'} or type(p['delivery_from']) is not int or not 0<=p['delivery_from']<i): raise ValueError('delivery reference')
    return deepcopy(plan)

def payload(step,history):
    p=step['payload']
    if 'delivery_from' not in p:return deepcopy(p)
    r=history[p['delivery_from']]['receipt']['body']['result']
    if set(r)!={'delivery'}:raise ValueError('not a send result')
    return {'delivery':r['delivery']}

def session(run,plan_digest,i,history):
    return w.digest([PROFILE,run,plan_digest,i,w.digest(history)])

def expected(x,p,state,nonce,b,permit):
    after,result=op.transition(x,p,state,nonce)
    body=dict(binding=b,permit_digest=w.digest(permit),after=w.digest(after),result=result,simulated=True,external_effects=False)
    return after,body

class WorkflowSimulator(op.Simulator):
    def __init__(self,path,ledger_id,genesis):
        super().__init__(path,ledger_id,genesis)
        with self.tx() as db:
            db.execute('CREATE TABLE IF NOT EXISTS sim_workflows (run TEXT PRIMARY KEY, plan_digest TEXT NOT NULL, before TEXT NOT NULL, after TEXT NOT NULL, certificate TEXT NOT NULL)')
    def run(self,run,plan,authorize,controller_pub,result_key,workflow_key):
        if type(run) is not str or not re.fullmatch('[0-9a-f]{32}',run):raise ValueError('run identity')
        plan=validate(plan);pd=w.digest(plan)
        with self.tx() as db:
            old=db.execute('SELECT plan_digest,certificate FROM sim_workflows WHERE run=?',(run,)).fetchone()
            if old is not None: raise ValueError('workflow already committed; reconcile rather than execute')
            before=json.loads(db.execute('SELECT state FROM sim_state').fetchone()[0]);state=deepcopy(before);history=[]
            for i,step in enumerate(plan):
                x=step['input'];p=payload(step,history);s=session(run,pd,i,history)
                b=op.binding(x,p,state,s,self.identity);a=deepcopy(authorize(deepcopy(b)))
                if not op.valid(a,b,self.identity,controller_pub):raise ValueError('invalid workflow step permit')
                n=a['body']['nonce']
                try:db.execute("INSERT INTO permits VALUES (?,?,'reserved',NULL)",(n,w.canonical(a)))
                except sqlite3.IntegrityError as exc:raise ValueError('permit consumed') from exc
                after,body=expected(x,p,state,n,b,a);r=dict(body=body,signature=w.sign(result_key,body))
                db.execute('INSERT INTO sim_history VALUES (?,?,?)',(n,w.canonical(state),w.canonical(after)))
                db.execute("UPDATE permits SET state='computed',receipt=? WHERE nonce=?",(w.canonical(r),n))
                history.append(dict(permit=a,receipt=r));state=after
            body=dict(profile=PROFILE,ledger=self.identity,run=run,plan_digest=pd,before=w.digest(before),after=w.digest(state),history=history,external_effects=False)
            cert=dict(body=body,signature=w.sign(workflow_key,body))
            db.execute('UPDATE sim_state SET state=? WHERE singleton=1',(w.canonical(state),))
            db.execute('INSERT INTO sim_workflows VALUES (?,?,?,?,?)',(run,pd,w.canonical(before),w.canonical(state),w.canonical(cert)))
            return cert
    def reconcile(self,run,plan,controller_pub,result_pub,workflow_pub):
        with self.tx() as db:
            row=db.execute('SELECT certificate FROM sim_workflows WHERE run=?',(run,)).fetchone()
        if row is None:return None
        cert=json.loads(row[0])
        if not self.verify_workflow(run,plan,cert,controller_pub,result_pub,workflow_pub):raise ValueError('invalid committed workflow')
        return cert
    def verify_workflow(self,run,plan,cert,controller_pub,result_pub,workflow_pub):
        try:
            plan=validate(plan);pd=w.digest(plan)
            with self.tx() as db:
                stored=db.execute('SELECT plan_digest,before,after,certificate FROM sim_workflows WHERE run=?',(run,)).fetchone()
                if stored is None or stored[0]!=pd or stored[3]!=w.canonical(cert):return False
                before=json.loads(stored[1]);state=deepcopy(before);history=[];supplied=cert['body']['history']
                if len(supplied)!=len(plan):return False
                for i,step in enumerate(plan):
                    x=step['input'];p=payload(step,history);s=session(run,pd,i,history);b=op.binding(x,p,state,s,self.identity)
                    a,r=supplied[i]['permit'],supplied[i]['receipt'];n=a['body']['nonce']
                    if not op.valid(a,b,self.identity,controller_pub):return False
                    after,body=expected(x,p,state,n,b,a)
                    if not w._check(r,body,result_pub):return False
                    if db.execute('SELECT permit,state,receipt FROM permits WHERE nonce=?',(n,)).fetchone()!=(w.canonical(a),'computed',w.canonical(r)):return False
                    if db.execute('SELECT before,after FROM sim_history WHERE nonce=?',(n,)).fetchone()!=(w.canonical(state),w.canonical(after)):return False
                    history.append(dict(permit=a,receipt=r));state=after
                body=dict(profile=PROFILE,ledger=self.identity,run=run,plan_digest=pd,before=w.digest(before),after=w.digest(state),history=history,external_effects=False)
                return stored[2]==w.canonical(state) and w._check(cert,body,workflow_pub)
        except (ValueError,TypeError,KeyError,AttributeError,sqlite3.Error,OverflowError,RecursionError,IndexError):return False
