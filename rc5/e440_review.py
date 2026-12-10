"""P5.21 review-only temporal gateway; existing profiles remain unchanged."""
from copy import deepcopy
from rc5.e420_productive import Lexicon, derive_productive, lower, unpack
from rc5.e436_semantics import deadline_review
from rc5.e414_quantified import member_key
from rc5.e46_certificate import digest
from core080.paragraph_guards_rc4 import evaluate_guard
from core080.grounded089 import sign, signature_ok

def static(x):
    return {k:deepcopy(v) for k,v in x.items() if k not in ('facts','member_facts','receipts','now')}

def review(x):
    y=deepcopy(x); spec=y.pop('lexicon'); deadlines=y['deadlines']; y['deadlines']={}
    if type(deadlines) is not dict or len(deadlines)>32:raise ValueError('deadline registry')
    s,f,r,n=unpack(y); s['deadlines']=deadlines; s['lexicon']=spec
    # Validate structured declarations before derivation. Legacy instant values remain supported.
    for k,d in deadlines.items():
        if not isinstance(k,str) or not __import__('re').fullmatch('[a-z][a-z0-9_]*',k):raise ValueError('deadline name')
        if isinstance(d,dict):deadline_review(d,n)
        else:deadline_review(dict(precision='instant',value=d,zone=None,scope=['legacy']),n)
    try:
        z,p=lower(s); d=derive_productive(z,Lexicon(spec).compile)
    except (ValueError,TypeError,KeyError,RecursionError) as exc:
        return dict(profile='P5.21',status='unsupported',reason=str(exc),candidates=[],authorized=False,executed=False)
    def leaf(v):
        k,a=next(iter(v.items()))
        if k=='fact':return f['ordinary'].get(a)
        if k in ('forall','exists'):
            vals=[f['member'].get(member_key(a['fact'],m)) for m in a['members']]; dom=k=='exists'
            return dom if any(v is dom for v in vals) else None if None in vals else not dom
        return r.get(a,{}).get(k)
    out=[]
    for events in d['candidates']:
        scope_conflict=any(isinstance(decl,dict) and set(decl['scope'])!={e['label'] for e in events if e['deadline_name']==name} for name,decl in deadlines.items())
        rr=[]
        for e in events:
            ed=digest(e); perm=r.get(ed,{}).get('permission'); truth=evaluate_guard(e['guard'],leaf) if e['guard'] else True; blockers=[]
            if scope_conflict:blockers.append('deadline_scope_conflict')
            if perm is not True:blockers.append('permission_denied' if perm is False else 'permission_unknown')
            if truth is not True:blockers.append('condition_false' if truth is False else 'condition_unknown')
            groups=sum(len(v)>1 for v in e['roles'].values())
            if groups and e['mode'] is None:blockers.append('group_mode_unknown')
            if groups>1 and e['mode']=='distributive':blockers.append('distribution_pairing_unknown')
            temporal=None
            if e['deadline'] is not None:
                decl=e['deadline'] if isinstance(e['deadline'],dict) else dict(precision='instant',value=e['deadline'],zone=None,scope=[e['label']])
                temporal=deadline_review(decl,n)
                if temporal['status']!='within_deadline':blockers.append({'clock unavailable':'clock_unknown','expired':'deadline_expired','calendar zone required':'calendar_zone_unknown'}[temporal['reason']])
            subs=[]
            for sub in e.get('subordinate_actions',[]):
                sid=digest({'event':ed,'subordinate':sub}); c=r.get(sid,{}).get('completed');subs.append(dict(subordinate_digest=sid,relation=sub['relation'],completed=c,authorized=False,executed=False))
                if sub['relation']=='prior_action_in_text' and c is not True:blockers.append('subordinate_completion_unverified' if c is None else 'subordinate_not_completed')
                if sub['relation']=='relation_needs_clarification':blockers.append('subordinate_relation_unresolved')
            row=dict(event_digest=ed,guard_truth=truth,blockers=blockers,disposition='denied' if perm is False else 'hold' if blockers else 'review_ready',temporal=temporal)
            if subs:row['subordinate_reviews']=subs
            rr.append(row)
        out.append(dict(events=events,reviews=rr))
    return dict(profile='P5.21',status=d['status'],reason=d.get('reason'),source_derivation=p,candidates=out,authorized=False,executed=False)

def issue(x,session,head,key):
    if not session or not head:raise ValueError('session/head')
    b=dict(session=session,head=head,input_digest=digest(x),review=review(x));return dict(body=b,signature=sign(key,b))

def verify(rec,x,session,head,pub):
    return rec['body']==dict(session=session,head=head,input_digest=digest(x),review=review(x)) and signature_ok(pub,rec['body'],rec['signature'])
