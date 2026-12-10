"""Signed minimax dialogue over full productive candidate events, review only."""
from rc5.e440_review import review,static
from rc5.e436_semantics import canonical,digest
from rc5.e445_clarification import clarify
from core080.grounded089 import sign,signature_ok
from copy import deepcopy

def features(events):
    out={}
    for e in events:
        p=e['label']+'.';out[p+'predicate']=e['predicate'];out[p+'mode']=e['mode'];out[p+'deadline']=e['deadline'];out[p+'guard']=e['guard']
        for k,v in e['roles'].items():out[p+'role.'+k]=v
        for m in e['grammar']['modifiers']:out[p+'modifier.'+str(m['position'])]=m['target']
        for sub in e.get('subordinate_actions',[]):out[p+'subordinate.'+sub['label']]=sub
    return out

def plan(x,answers=()):
    r=review(x); rows={digest(c['events']):c for c in r['candidates']}; fs={k:dict(features(v['events']),candidate_id=k) for k,v in rows.items()}; ids=sorted(rows)
    def nextq():
        keys=sorted(set.intersection(*(set(fs[k]) for k in ids))-{'candidate_id'}) if ids else []
        q=clarify([fs[k] for k in ids],keys)
        mapping={digest(fs[k]):k for k in ids}
        if 'remaining' in q:q['remaining']=[mapping[k] for k in q['remaining']]
        for o in q.get('options',[]):o['candidates']=[mapping[k] for k in o['candidates']]
        return q
    for field,answer in answers:
        q=nextq()
        if q.get('field')!=field or q['status']!='question':raise ValueError('question order')
        opts=[o for o in q['options'] if o['answer']==answer]
        if len(opts)!=1:raise ValueError('answer')
        ids=opts[0]['candidates']
    q=nextq(); q.update(premise=digest(static(x)),authorized=False,executed=False)
    return q,rows

def resume(x,session,records,anchor,pub):
    if digest(records)!=anchor:raise ValueError('anchor')
    history=[]
    for rec in records:
        q,_=plan(x,history); b=rec['body']; a=b['answer']
        expected=dict(session=session,premise=q['premise'],previous=digest(history),question=digest(q),field=q.get('field'),answer=a)
        if q['status']!='question' or b!=expected or not signature_ok(pub,b,rec['signature']) or a not in [o['answer'] for o in q['options']]:raise ValueError('invalid confirmation')
        history.append((b['field'],a))
    q,rows=plan(x,history)
    if q['status']=='unique_candidate':q['candidate']=deepcopy(rows[q['remaining'][0]])
    return q

def confirm(x,session,records,anchor,pub,answer,key):
    q=resume(x,session,records,anchor,pub)
    if q['status']!='question' or answer not in [o['answer'] for o in q['options']]:raise ValueError('answer')
    history=[(r['body']['field'],r['body']['answer']) for r in records]
    b=dict(session=session,premise=q['premise'],previous=digest(history),question=digest(q),field=q['field'],answer=answer)
    return dict(body=b,signature=sign(key,b))
