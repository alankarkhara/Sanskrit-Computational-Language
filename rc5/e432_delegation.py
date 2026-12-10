"""P5.19 bounded local delegation. Trusted clock, principal authentication and SQLite.
No redelegation, external operations or distributed trust claims. A controller signs
both grant changes and each use; the source actor must equal the delegate.
"""
import json, sqlite3
from copy import deepcopy
from rc5 import e429_workflow as wf
op=wf.op; w=op.w
PROFILE='P5.19'

def integer(t):
    if type(t) is not int or t<0:raise ValueError('trusted clock required')
    return t

def scope(g):
    if type(g) is not dict or set(g)!={'grantor','delegate','operation','object','expires','limit'}:raise ValueError('grant fields')
    for k in ('grantor','delegate','object'):
        if type(g[k]) is not list or len(g[k])!=2 or any(type(a) is not str or not a for a in g[k]):raise ValueError('identity')
    if g['grantor']==g['delegate'] or g['operation'] not in set(op.ROLES)-{'send'} or type(g['limit']) is not int or not 1<=g['limit']<=32:raise ValueError('scope')
    integer(g['expires']);return deepcopy(g)

class Delegation:
    def __init__(self,sim):
        self.sim=sim
        with sim.tx() as db:
            db.execute('CREATE TABLE IF NOT EXISTS delegation (id TEXT PRIMARY KEY, grant_json TEXT NOT NULL, remaining INTEGER NOT NULL, revoked INTEGER NOT NULL DEFAULT 0)')
            db.execute('CREATE TABLE IF NOT EXISTS delegation_log (nonce TEXT PRIMARY KEY, receipt TEXT NOT NULL, before TEXT NOT NULL, after TEXT NOT NULL, request TEXT NOT NULL)')
    def snapshot(self,db):
        return {'state':json.loads(db.execute('SELECT state FROM sim_state').fetchone()[0]),'grants':db.execute('SELECT id,grant_json,remaining,revoked FROM delegation ORDER BY id').fetchall()}
    def binding(self,request,now):
        integer(now)
        with self.sim.tx() as db:return self._binding(request,now,self.snapshot(db))
    def _binding(self,request,now,s):
        return dict(profile=PROFILE,ledger=self.sim.identity,head=w.digest(s),request=w.digest(request),time=integer(now))
    def execute(self,request,now,permit,pub,key):
        request,permit=deepcopy((request,permit));integer(now)
        with self.sim.tx() as db:
            before=self.snapshot(db); b=self._binding(request,now,before)
            if not op.valid(permit,b,self.sim.identity,pub):raise ValueError('invalid or stale permit')
            n=permit['body']['nonce'];kind=request.get('kind');state=before['state']
            try:db.execute("INSERT INTO permits VALUES (?,?,'reserved',NULL)",(n,w.canonical(permit)))
            except sqlite3.IntegrityError as e:raise ValueError('permit consumed') from e
            if kind=='grant' and set(request)=={'kind','scope'}:
                g=scope(request['scope']);acl=g['grantor']+[g['operation']]+g['object']
                if acl not in state['grants'] or g['expires']<=now:raise ValueError('grantor lacks direct current authority')
                db.execute('INSERT INTO delegation VALUES (?,?,?,0)',(n,w.canonical(g),g['limit']));result={'grant':n}
            elif kind in ('revoke','use'):
                gid=request.get('grant');row=db.execute('SELECT grant_json,remaining,revoked FROM delegation WHERE id=?',(gid,)).fetchone()
                if row is None:raise ValueError('unknown grant')
                g=json.loads(row[0]);remaining,revoked=row[1:]
                if kind=='revoke' and set(request)=={'kind','grant','grantor'}:
                    if request['grantor']!=g['grantor'] or revoked:raise ValueError('invalid revocation')
                    db.execute('UPDATE delegation SET revoked=1 WHERE id=?',(gid,));result={'revoked':gid}
                elif kind=='use' and set(request)=={'kind','grant','input','payload'}:
                    if revoked or not remaining or now>=g['expires'] or g['grantor']+[g['operation']]+g['object'] not in state['grants']:raise ValueError('inactive grant')
                    e=op.derive(request['input']);r=e['roles']
                    if e['predicate']!=g['operation'] or r['actor']!=[g['delegate']] or r['object']!=[g['object']]:raise ValueError('outside delegated scope')
                    # send includes a recipient not scoped by this grant: disallow it.
                    if e['predicate']=='send':raise ValueError('recipient-scoped delegation not supported')
                    tmp=deepcopy(state);tmp['grants'].append(g['delegate']+[g['operation']]+g['object'])
                    after,result=op.transition(request['input'],request['payload'],tmp,n);after['grants']=state['grants']
                    db.execute('UPDATE sim_state SET state=? WHERE singleton=1',(w.canonical(after),));db.execute('UPDATE delegation SET remaining=remaining-1 WHERE id=?',(gid,))
                else:raise ValueError('request contract')
            else:raise ValueError('request contract')
            after=self.snapshot(db);body=dict(binding=b,permit_digest=w.digest(permit),after=w.digest(after),result=result,external_effects=False)
            receipt=dict(body=body,signature=w.sign(key,body));db.execute('INSERT INTO delegation_log VALUES (?,?,?,?,?)',(n,w.canonical(receipt),w.canonical(before),w.canonical(after),w.canonical(request)))
            db.execute("UPDATE permits SET state='computed',receipt=? WHERE nonce=?",(w.canonical(receipt),n));return receipt
    def reconcile(self,nonce,pub,result_pub):
        """Authenticate committed ledger receipt and state binding; not full transition replay."""
        with self.sim.tx() as db:
            row=db.execute('SELECT receipt,before,after,request FROM delegation_log WHERE nonce=?',(nonce,)).fetchone();p=db.execute('SELECT permit,state,receipt FROM permits WHERE nonce=?',(nonce,)).fetchone()
            if row is None:return None
            if p is None or p[1:]!=('computed',row[0]):raise ValueError('ledger mismatch')
            r=json.loads(row[0]);a=json.loads(p[0]);b=self._binding(json.loads(row[3]),r['body']['binding']['time'],json.loads(row[1]))
            if not op.valid(a,b,self.sim.identity,pub) or not w._check(r,dict(binding=b,permit_digest=w.digest(a),after=w.digest(json.loads(row[2])),result=r['body']['result'],external_effects=False),result_pub):raise ValueError('invalid receipt')
            return r
