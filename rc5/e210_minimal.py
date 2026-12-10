"""Minimal sufficient *verified guard-truth* evidence, not human intent inference.
Explicitly confirmed truth-only policy. Generic clarification retains the older
conservative binding; no silent substitution of newly available proof premises.
"""
from copy import deepcopy
from itertools import combinations
from core080.paragraph_guards_rc4 import normalize_guard, evaluate_guard
from core080.grounded089 import sign, signature_ok
from rc5.e29_dependencies import native_project
from rc5.clarification import digest

SCHEMA='scl.guard-truth-clarification.rc5/1'
SCOPE='confirmed_verified_guard_truth_only'
MAX_REFS=10


def _refs(tree):
    refs=set()
    def leaf(x):
        if type(x) is not dict or set(x)!= {'ref','is_value'} or type(x['is_value']) is not bool:
            raise ValueError('invalid normalized guard predicate')
        ref=x['ref']
        if type(ref) is not str or not any(ref.startswith(p) and len(ref)>len(p) for p in ('facts:','outcomes:')):
            raise ValueError('invalid predicate identity')
        refs.add(ref)
        return x
    normalize_guard(tree,leaf)
    if not 1<=len(refs)<=MAX_REFS:raise ValueError('minimal-witness complexity limit')
    return sorted(refs)


def _truth(tree, observed):
    return evaluate_guard(tree,lambda x:None if x['ref'] not in observed else observed[x['ref']]==x['is_value'])


def minimal_witnesses(tree, observed):
    """All inclusion-minimal sets sufficient under the inherited Strong Kleene
    evaluator, bounded to 10 distinct references. Not globally minimal human
    reasons or a complete SAT/tautology prover.
    """
    refs=_refs(tree)
    if type(observed) is not dict or set(observed)-set(refs) or any(type(v) is not bool for v in observed.values()):
        raise ValueError('invalid observed evidence')
    truth=_truth(tree,observed)
    if truth is None:return None,[]
    keys=sorted(observed); witnesses=[]
    for n in range(len(keys)+1):
        for ks in combinations(keys,n):
            candidate=set(ks)
            if any(set(w)<=candidate for w in witnesses):continue
            values={k:observed[k] for k in ks}
            if _truth(tree,values) is truth:witnesses.append(values)
    if not witnesses:raise ValueError('definite truth without sufficient witness')
    return truth,witnesses


def discover(tree,snapshot):
    facts,required,truth=native_project(tree,snapshot)
    normalized=facts['guard']['tree']
    observed={k:facts[k] for k in required if k!='guard' and k in facts}
    computed,witnesses=minimal_witnesses(normalized,observed)
    if computed is not truth:raise ValueError('guard evaluation mismatch')
    return dict(tree=normalized,observed=observed,truth=truth,witnesses=witnesses,
                referenced=required[1:],minimum_cardinality=min(map(len,witnesses)) if witnesses else None,
                authorized=False,executed=False)


def _identity(*xs):
    if any(type(x) is not str or not x.strip() for x in xs):raise ValueError('missing identity')


def establish(question,answer,run,version,tree,snapshot,key,*,confirmation_scope):
    """The trusted controller must explicitly confirm the truth-only scope.
    Never use this policy for an answer about identity, intent or authorization.
    """
    _identity(question,run,version)
    if confirmation_scope!=SCOPE or type(answer) is not bool:
        raise ValueError('explicit Boolean truth-only confirmation required')
    d=discover(tree,snapshot)
    if d['truth'] is not answer:raise ValueError('confirmed truth not established by current evidence')
    body=dict(schema=SCHEMA,scope=SCOPE,question=question,answer=answer,run_id=run,
              plan_version=version,guard=d['tree'],observed=d['observed'],witnesses=d['witnesses'],
              authorized=False,executed=False)
    return dict(body=body,signature=sign(key,body))


def handoff(envelope,pub,anchor,question,run,version,tree,snapshot):
    out=dict(decision='hold',answer=None,guard_truth=None,reason='unverified',surviving_witnesses=[],
             witness_diagnostics=[],authorized=False,executed=False,review_required=True)
    def finish(decision,reason,answer=None):
        out.update(decision=decision,reason=reason,answer=answer);return out
    try:
        _identity(question,run,version)
        if type(envelope) is not dict or set(envelope)!= {'body','signature'} or digest(envelope)!=anchor:
            raise ValueError('invalid current anchor or envelope')
        b=envelope['body']
        if type(b) is not dict or set(b)!= {'schema','scope','question','answer','run_id','plan_version','guard','observed','witnesses','authorized','executed'}:
            raise ValueError('invalid signed body schema')
        if b['schema']!=SCHEMA or b['scope']!=SCOPE or b['authorized'] is not False or b['executed'] is not False or type(b['answer']) is not bool or not signature_ok(pub,b,envelope['signature']):
            raise ValueError('invalid signature or confirmation scope')
        _identity(b['question'],b['run_id'],b['plan_version'])
        truth,witnesses=minimal_witnesses(b['guard'],b['observed'])
        # Canonical digest equality also distinguishes Boolean from numeric values.
        if truth is not b['answer'] or digest(witnesses)!=digest(b['witnesses']):
            raise ValueError('invalid confirmation-time witness certificate')
        if run!=b['run_id']:return finish('hold','run identity mismatch')
        out.update(original_plan_version=b['plan_version'],current_plan_version=version)
        d=discover(tree,snapshot);out['guard_truth']=d['truth']
        if digest(d['tree'])!=digest(b['guard']) or question!=b['question']:
            return finish('reask','guard structure or confirmed question changed')
        obs=d['observed'];surviving=[];diagnostics=[]
        for w in witnesses:
            missing=sorted(set(w)-set(obs))
            changed=sorted(k for k in w.keys() & obs.keys() if w[k] is not obs[k])
            diagnostics.append(dict(witness=deepcopy(w),missing=missing,changed=changed))
            if not missing and not changed:surviving.append(deepcopy(w))
        out.update(surviving_witnesses=surviving,witness_diagnostics=diagnostics)
        if surviving:
            if d['truth'] is not b['answer']:raise ValueError('surviving witness inconsistent with current guard')
            return finish('reuse','an original sufficient verified witness remains unchanged',b['answer'])
        # No new witness may replace a confirmed one silently. Loss of evidence
        # needed to verify an otherwise unaltered original witness requires hold.
        if d['truth'] is None or any(x['missing'] and not x['changed'] for x in diagnostics):
            return finish('hold','no surviving original witness; required evidence unavailable')
        return finish('reask','all original sufficient witnesses invalidated; explicit reconfirmation required')
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,RecursionError) as exc:
        return finish('hold',str(exc))
