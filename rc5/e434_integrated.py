"""P5.20 mixed local workflow with pure transition replay. Research simulator only.
Use a new ledger, exclusively through this API. Controller authenticates principals
and supplies trusted time; neither signatures nor SQLite establish external trust.
"""
import json,re,sqlite3
from copy import deepcopy
from rc5 import e432_delegation as d
op=d.op; w=d.w
PROFILE='P5.20'
def binding(ledger,run,plan_digest,index,history,state,request,now):
    return dict(profile=PROFILE,ledger=ledger,run=run,plan=plan_digest,index=index,history=w.digest(history),head=w.digest(state),request=w.digest(request),time=now)
def transition(before,request,nonce,now):
    """Pure deterministic transition, used for execution and independent replay."""
    d.integer(now); s=deepcopy(before)
    if now<s['clock']:raise ValueError('clock regression')
    s['clock']=now; state=s['state']; grants=s['grants']; kind=request.get('kind')
    if kind=='grant' and set(request)=={'kind','scope'}:
        g=d.scope(request['scope'])
        if g['grantor']+[g['operation']]+g['object'] not in state['grants'] or g['expires']<=now or nonce in grants:raise ValueError('invalid grant')
        grants[nonce]=dict(scope=g,remaining=g['limit'],revoked=False);result={'grant':nonce}
    elif kind=='revoke' and set(request)=={'kind','grant','grantor'}:
        row=grants.get(request['grant'])
        if row is None or row['revoked'] or row['scope']['grantor']!=request['grantor']:raise ValueError('invalid revocation')
        row['revoked']=True;result={'revoked':request['grant']}
    elif kind in ('direct','use') and set(request)==({'kind','input','payload'} if kind=='direct' else {'kind','input','payload','grant'}):
        x,p=request['input'],request['payload'];tmp=deepcopy(state)
        if kind=='use':
            row=grants.get(request['grant'])
            if row is None:raise ValueError('unknown delegation')
            g=row['scope'];e=op.derive(x)
            if row['revoked'] or row['remaining']<=0 or now>=g['expires'] or g['grantor']+[g['operation']]+g['object'] not in state['grants']:raise ValueError('inactive delegation')
            if e['predicate']!=g['operation'] or e['roles']['actor']!=[g['delegate']] or e['roles']['object']!=[g['object']]:raise ValueError('outside delegation')
            tmp['grants'].append(g['delegate']+[g['operation']]+g['object']);row['remaining']-=1
        after,result=op.transition(x,p,tmp,nonce);after['grants']=state['grants'];s['state']=after
    else:raise ValueError('request contract')
    return s,result

def resolve(step,history):
    r=deepcopy(step)
    if 'grant_from' in r:
        i=r.pop('grant_from')
        if 'grant' in r or type(i) is not int or not 0<=i<len(history):raise ValueError('grant reference')
        v=history[i]['receipt']['body']['result']
        if set(v)!={'grant'}:raise ValueError('not a grant')
        r['grant']=v['grant']
    p=r.get('payload')
    if isinstance(p,dict) and 'delivery_from' in p:
        i=p['delivery_from']
        if set(p)!={'delivery_from'} or type(i) is not int or not 0<=i<len(history):raise ValueError('delivery reference')
        v=history[i]['receipt']['body']['result']
        if set(v)!={'delivery'}:raise ValueError('not a delivery')
        r['payload']={'delivery':v['delivery']}
    return r

def plancheck(run,plan,now):
    d.integer(now)
    if type(run) is not str or not re.fullmatch('[0-9a-f]{32}',run) or type(plan) is not list or not 1<=len(plan)<=32 or any(type(s) is not dict for s in plan):raise ValueError('workflow contract')
    return deepcopy(plan)

def receipt(b,a,after,result):return dict(binding=b,permit_digest=w.digest(a),after=w.digest(after),result=result,external_effects=False)
class Integrated(op.Ledger):
    def __init__(self,path,identity,genesis):
        super().__init__(path,identity)
        init=dict(state=op.initial(genesis['objects'],genesis['grants']),grants={},clock=0); self.genesis=w.canonical(init)
        with self.tx() as db:
            if db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sim_state'").fetchone():raise ValueError('dedicated ledger required')
            db.execute('CREATE TABLE IF NOT EXISTS integrated_state (id INTEGER PRIMARY KEY CHECK(id=1), genesis TEXT NOT NULL, state TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS integrated_runs (seq INTEGER PRIMARY KEY, run TEXT UNIQUE NOT NULL, plan TEXT NOT NULL, time INTEGER NOT NULL, cert TEXT NOT NULL)')
            r=db.execute('SELECT genesis FROM integrated_state').fetchone()
            if r is None:db.execute('INSERT INTO integrated_state VALUES (1,?,?)',(w.canonical(init),w.canonical(init)))
            elif r[0]!=w.canonical(init):raise ValueError('genesis mismatch')
    def snapshot(self):
        with self.tx() as db:return json.loads(db.execute('SELECT state FROM integrated_state').fetchone()[0])
    def checkpoint(self):
        with self.tx() as db:
            state=json.loads(db.execute('SELECT state FROM integrated_state').fetchone()[0]);certs=[w.digest(json.loads(r[0])) for r in db.execute('SELECT cert FROM integrated_runs ORDER BY seq')]
            return w.digest([state,certs])
    def run(self,run,plan,now,authorize,controller_pub,result_key,workflow_key):
        plan=plancheck(run,plan,now);pd=w.digest(plan)
        with self.tx() as db:
            if db.execute('SELECT 1 FROM integrated_runs WHERE run=?',(run,)).fetchone():raise ValueError('already committed')
            before=json.loads(db.execute('SELECT state FROM integrated_state').fetchone()[0]);state=before;history=[]
            for i,step in enumerate(plan):
                r=resolve(step,history);b=binding(self.identity,run,pd,i,history,state,r,now);a=deepcopy(authorize(deepcopy(b)))
                if not op.valid(a,b,self.identity,controller_pub):raise ValueError('invalid permit')
                n=a['body']['nonce'];after,result=transition(state,r,n,now);body=receipt(b,a,after,result);rr=dict(body=body,signature=w.sign(result_key,body))
                try:db.execute("INSERT INTO permits VALUES (?,?,'computed',?)",(n,w.canonical(a),w.canonical(rr)))
                except sqlite3.IntegrityError as e:raise ValueError('permit consumed') from e
                history.append(dict(permit=a,receipt=rr));state=after
            body=dict(profile=PROFILE,ledger=self.identity,run=run,plan=pd,time=now,before=w.digest(before),after=w.digest(state),history=history,external_effects=False);cert=dict(body=body,signature=w.sign(workflow_key,body))
            db.execute('INSERT INTO integrated_runs(run,plan,time,cert) VALUES (?,?,?,?)',(run,w.canonical(plan),now,w.canonical(cert)))
            db.execute('UPDATE integrated_state SET state=? WHERE id=1',(w.canonical(state),));return cert
    def audit(self,controller_pub,result_pub,workflow_pub,expected_head):
        """Replay all committed runs from provisioned genesis, including grant state.
        expected_head is an independently maintained current checkpoint, not a DB-derived value.
        """
        with self.tx() as db:
            genesis,current=db.execute('SELECT genesis,state FROM integrated_state').fetchone();state=json.loads(genesis);seen=set();certs={}
            if genesis!=self.genesis:raise ValueError('genesis mismatch')
            for run,p,now,c in db.execute('SELECT run,plan,time,cert FROM integrated_runs ORDER BY seq'):
                plan=plancheck(run,json.loads(p),now);pd=w.digest(plan);cert=json.loads(c);before=state;history=[];records=cert['body']['history']
                if len(records)!=len(plan):raise ValueError('history length')
                for i,step in enumerate(plan):
                    r=resolve(step,history);b=binding(self.identity,run,pd,i,history,state,r,now);a,rr=records[i]['permit'],records[i]['receipt'];n=a['body']['nonce']
                    if n in seen or not op.valid(a,b,self.identity,controller_pub):raise ValueError('invalid historical permit')
                    after,result=transition(state,r,n,now)
                    if not w._check(rr,receipt(b,a,after,result),result_pub):raise ValueError('invalid historical result')
                    if db.execute('SELECT permit,state,receipt FROM permits WHERE nonce=?',(n,)).fetchone()!=(w.canonical(a),'computed',w.canonical(rr)):raise ValueError('ledger mismatch')
                    seen.add(n);history.append(dict(permit=a,receipt=rr));state=after
                body=dict(profile=PROFILE,ledger=self.identity,run=run,plan=pd,time=now,before=w.digest(before),after=w.digest(state),history=history,external_effects=False)
                if not w._check(cert,body,workflow_pub):raise ValueError('invalid workflow certificate')
                certs[run]=cert
            if set(r[0] for r in db.execute('SELECT nonce FROM permits'))!=seen or w.canonical(state)!=current or w.digest([state,[w.digest(c) for c in certs.values()]])!=expected_head:raise ValueError('current checkpoint mismatch')
            return certs
