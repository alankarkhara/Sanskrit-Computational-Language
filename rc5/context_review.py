"""Bounded contextual review; inherited grammar plus explicit SCL evidence filters."""
from grammar.compound_rc4 import analyze
from grammar.sandhi_rc4 import SandhiError
from core080.paragraph_guards_rc4 import normalize_guard, evaluate_guard
from core080.grounded089 import sign, signature_ok
from rc5.clarification import digest
from copy import deepcopy


def compound_review(source, scope=None):
    try:
        initial=analyze(source)['readings']
        surviving=analyze(source,referent_scope=scope)['readings']
    except SandhiError:
        initial=surviving=[]
    return dict(status='unsupported' if not initial else 'hold' if not surviving else 'ambiguous' if len(surviving)>1 else 'review_ready',initial=initial,surviving=surviving,scope=scope,authorized=False,executed=False)


def reference_review(candidates, required_type, verified_objects, confirmed_id=None):
    """Explicit candidate IDs from prior discourse; no recency heuristic."""
    if not candidates or len(set(candidates))!=len(candidates): raise ValueError('invalid candidates')
    missing=[i for i in candidates if i not in verified_objects or not all(k in verified_objects[i] for k in ('type','version'))]
    surviving=[i for i in candidates if i not in missing and verified_objects[i]['type']==required_type]
    if missing: status='hold'
    elif confirmed_id is not None and confirmed_id not in surviving: status='hold'
    elif confirmed_id is not None: surviving=[confirmed_id];status='review_ready'
    else: status='review_ready' if len(surviving)==1 else 'ambiguous' if surviving else 'hold'
    return dict(status=status,candidates=candidates,surviving=surviving,missing=missing,authorized=False,executed=False)


def quantity_review(mode, members, facts, count=None):
    """Evaluate a quantified success condition over an explicit finite domain."""
    if not members or len(set(members))!=len(members) or mode not in ('all','any','exactly','at_least','at_most'): raise ValueError('invalid quantifier domain')
    if mode in ('exactly','at_least','at_most') and (type(count) is not int or not 0<=count<=len(members)): raise ValueError('invalid count')
    values=[facts.get(i) for i in members]
    if any(v is not None and type(v) is not bool for v in values): raise ValueError('invalid truth evidence')
    lo=sum(v is True for v in values); hi=lo+sum(v is None for v in values)
    predicate={'all':lambda n:n==len(members),'any':lambda n:n>0,'exactly':lambda n:n==count,'at_least':lambda n:n>=count,'at_most':lambda n:n<=count}[mode]
    possibilities={predicate(n) for n in range(lo,hi+1)}
    truth=next(iter(possibilities)) if len(possibilities)==1 else None
    return dict(truth=truth,lower=lo,upper=hi,status='hold' if truth is None else 'condition_met' if truth else 'condition_not_met',authorized=False,executed=False)


def guard_review(tree, facts):
    def leaf(x):
        if type(x) is not str or not x: raise ValueError('invalid event identity')
        return x
    normalized=normalize_guard(tree,leaf)
    truth=evaluate_guard(normalized,lambda x:facts.get(x))
    return dict(truth=truth,status='hold' if truth is None else 'condition_met' if truth else 'condition_not_met',authorized=False,executed=False)


def signed_review(key, context, report):
    """Signed review, not execution evidence or permission. Bind exact context."""
    if report.get('authorized') is not False or report.get('executed') is not False: raise ValueError('review only')
    body=dict(schema='scl.review.rc5/1',context_digest=digest(context),report=deepcopy(report))
    return dict(body=body,signature=sign(key,body))


def verify_review(record, trusted_pub, context, expected_report):
    try:
        body=record['body']
        return (set(record)=={'body','signature'} and body==dict(schema='scl.review.rc5/1',context_digest=digest(context),report=expected_report) and expected_report.get('authorized') is False and expected_report.get('executed') is False and signature_ok(trusted_pub,body,record['signature']))
    except (KeyError,TypeError,ValueError): return False
