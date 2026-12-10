"""P5.17 local transactional simulator. No external effects. Trusted DB and keys."""
import json, sqlite3
from copy import deepcopy
from rc5.e427_authority import Ledger, issue, valid, w
from rc5.e420_productive import ProductiveGraph
PROFILE='P5.17'
ROLES={'send':{'actor','object','recipient'},'receive':{'actor','object'},'read':{'actor','object'},'approve':{'actor','object'},'modify':{'actor','object'},'transform':{'actor','object'}}

def initial(objects, grants):
    # Object rows and ACL entries are trusted provisioning data.
    s={'objects':deepcopy(objects),'grants':deepcopy(grants),'deliveries':[],'approvals':[]}
    if len(objects)>128 or len(grants)>512:raise ValueError('state budget')
    for o in objects:
        if set(o)!={'id','version','text'} or any(type(v) is not str or not v or len(v)>8192 for v in o.values()):raise ValueError('object contract')
    if len({(o['id'],o['version']) for o in objects})!=len(objects):raise ValueError('duplicate object version')
    for g in grants:
        if type(g) is not list or len(g)!=5 or any(type(v) is not str or not v for v in g) or g[2] not in ROLES:raise ValueError('grant contract')
    return s

def derive(x):
    r=ProductiveGraph().evaluate(x)
    if r['status']!='single' or len(r['candidates'])!=1:raise ValueError('unique interpretation required')
    row=r['candidates'][0]
    if len(row['events'])!=1 or row['reviews'][0]['disposition']!='review_ready':raise ValueError('single review-ready event required')
    e=row['events'][0];p=e['predicate']
    if p not in ROLES or set(e['roles'])!=ROLES[p] or e.get('subordinate_actions') or any(len(g)!=1 for g in e['roles'].values()):raise ValueError('unsupported operation frame')
    return e

def binding(x,payload,state,session,ledger_id):
    if type(session) is not str or not session:raise ValueError('session')
    e=derive(x)
    return dict(profile=PROFILE,session=session,ledger=ledger_id,head=w.digest(state),source=w.digest(x),event=w.digest(e),payload=w.digest(payload))

def transition(x,payload,state,nonce):
    e=derive(x);p=e['predicate'];r={k:v[0] for k,v in e['roles'].items()};actor,av=r['actor'];oid,ov=r['object'];s=deepcopy(state)
    if [actor,av,p,oid,ov] not in s['grants']:raise ValueError('operation ACL denied')
    matches=[o for o in s['objects'] if (o['id'],o['version'])==(oid,ov)]
    if len(matches)!=1:raise ValueError('missing object version')
    o=matches[0];target=[oid,ov];principal=[actor,av]
    if type(payload) is not dict:raise ValueError('payload')
    if p=='send':
        if payload:raise ValueError('send payload')
        s['deliveries'].append(dict(id=nonce,sender=principal,recipient=r['recipient'],object=target,received=False));result={'delivery':nonce}
    elif p=='receive':
        if set(payload)!={'delivery'}:raise ValueError('receive payload')
        d=[d for d in s['deliveries'] if d['id']==payload['delivery'] and d['recipient']==principal and d['object']==target and not d['received']]
        if len(d)!=1:raise ValueError('no pending matching delivery')
        d[0]['received']=True;result={'delivery':d[0]['id'],'received':True}
    elif p=='read':
        if payload:raise ValueError('read payload')
        result={'object':target,'text':o['text']}
    elif p=='approve':
        if payload:raise ValueError('approve payload')
        entry={'actor':principal,'object':target}
        if entry in s['approvals']:raise ValueError('already approved')
        s['approvals'].append(entry);result=entry
    else:
        if p=='modify':
            if set(payload)!={'text'} or type(payload['text']) is not str or not 1<=len(payload['text'])<=8192:raise ValueError('modify payload')
            text=payload['text']
        else:
            if payload!={'operation':'uppercase'}:raise ValueError('unsupported transform')
            text=o['text'].upper()
        if len(text)>8192 or len(s['objects'])>=128:raise ValueError('object budget')
        new={'id':oid,'version':nonce,'text':text}
        if any((a['id'],a['version'])==(oid,nonce) for a in s['objects']):raise ValueError('version collision')
        s['objects'].append(new);result={'object':[oid,nonce],'parent':target}
    if len(s['deliveries'])>512 or len(s['approvals'])>512:raise ValueError('state budget')
    return s,result

class Simulator(Ledger):
    def __init__(self,path,ledger_id,genesis):
        super().__init__(path,ledger_id)
        genesis=initial(genesis['objects'],genesis['grants'])
        with self.tx() as db:
            db.execute('CREATE TABLE IF NOT EXISTS sim_state (singleton INTEGER PRIMARY KEY CHECK(singleton=1), genesis TEXT NOT NULL, state TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS sim_history (nonce TEXT PRIMARY KEY, before TEXT NOT NULL, after TEXT NOT NULL)')
            row=db.execute('SELECT genesis FROM sim_state').fetchone()
            if row is None:db.execute('INSERT INTO sim_state VALUES (1,?,?)',(w.canonical(genesis),w.canonical(genesis)))
            elif row[0]!=w.canonical(genesis):raise ValueError('genesis mismatch')
    def snapshot(self):
        with self.tx() as db:return json.loads(db.execute('SELECT state FROM sim_state').fetchone()[0])
    def execute(self,x,payload,session,permit,controller_pub,result_key):
        x,payload,permit=deepcopy((x,payload,permit))
        with self.tx() as db:
            before=json.loads(db.execute('SELECT state FROM sim_state').fetchone()[0]);b=binding(x,payload,before,session,self.identity)
            if not valid(permit,b,self.identity,controller_pub):raise ValueError('invalid or stale permit')
            n=permit['body']['nonce']
            try:db.execute("INSERT INTO permits VALUES (?,?,'reserved',NULL)",(n,w.canonical(permit)))
            except sqlite3.IntegrityError as exc:raise ValueError('permit consumed') from exc
            after,result=transition(x,payload,before,n)
            body=dict(binding=b,permit_digest=w.digest(permit),after=w.digest(after),result=result,simulated=True,external_effects=False)
            receipt=dict(body=body,signature=w.sign(result_key,body))
            db.execute('UPDATE sim_state SET state=? WHERE singleton=1',(w.canonical(after),))
            db.execute('INSERT INTO sim_history VALUES (?,?,?)',(n,w.canonical(before),w.canonical(after)))
            db.execute("UPDATE permits SET state='computed',receipt=? WHERE nonce=?",(w.canonical(receipt),n))
            return receipt
    def verify(self,x,payload,session,permit,receipt,controller_pub,result_pub):
        try:
            n=permit['body']['nonce']
            with self.tx() as db:
                h=db.execute('SELECT before,after FROM sim_history WHERE nonce=?',(n,)).fetchone()
                row=db.execute('SELECT permit,state,receipt FROM permits WHERE nonce=?',(n,)).fetchone()
                if h is None or row!=(w.canonical(permit),'computed',w.canonical(receipt)):return False
                before=json.loads(h[0]);b=binding(x,payload,before,session,self.identity)
                if not valid(permit,b,self.identity,controller_pub):return False
                after,result=transition(x,payload,before,n)
                body=dict(binding=b,permit_digest=w.digest(permit),after=w.digest(after),result=result,simulated=True,external_effects=False)
                return w.canonical(after)==h[1] and w._check(receipt,body,result_pub)
        except (ValueError,TypeError,KeyError,AttributeError,sqlite3.Error,OverflowError,RecursionError):return False
