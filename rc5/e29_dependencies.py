"""E2.9: structural dependency discovery for bounded guard clarification.
All syntactically referenced facts are bound, including dominated branches.
No inference of unstated human premises, no authorization or execution.
"""
from core080.paragraph_guards_rc4 import normalize_guard, evaluate_guard
from rc5.clarification import confirm, revalidate
from copy import deepcopy

PROFILE='guard-premises/1'

def project(tree, evidence):
    if type(evidence) is not dict: raise ValueError('verified evidence mapping required')
    names=set()
    def leaf(x):
        if type(x) is not str or not x.strip(): raise ValueError('unsupported guard leaf')
        names.add(x); return x
    normalized=normalize_guard(tree,leaf)
    facts={'guard':{'profile':PROFILE,'tree':normalized}}
    required=['guard']+['fact:'+x for x in sorted(names)]
    for x in names:
        if x not in evidence: continue
        v=evidence[x]
        # Explicit unknown and absent evidence both require hold; no invented facts.
        if v is None: continue
        if type(v) is not bool: raise ValueError('Boolean evidence required')
        facts['fact:'+x]=v
    return facts,required,normalized

def establish(question,answer,run,version,tree,evidence):
    facts,required,_=project(tree,evidence)
    return confirm(question,deepcopy(answer),run,version,facts,required)

def handoff(record,question,run,version,tree,evidence):
    try:
        facts,required,normalized=project(tree,evidence)
        result=revalidate(record,question=question,run_id=run,plan_version=version,facts=facts,required=required)
        result['discovered']=required
        result['guard_truth']=evaluate_guard(normalized,lambda x:evidence.get(x))
        return result
    except (ValueError,TypeError,KeyError,AttributeError) as e:
        return dict(decision='hold',reason=str(e),authorized=False,executed=False,review_required=True)

# Native RC4 guard leaf subset: Boolean facts and recorded prior-step outcomes.
# A step result is a separate verified namespace, not a factual assertion by AI.
def native_project(tree,snapshot):
    if type(snapshot) is not dict:raise ValueError('trusted snapshot required')
    evidence={}; refs=set()
    def leaf(x):
        if type(x) is not dict or type(x.get('is')) is not bool:raise ValueError('unsupported native predicate')
        if set(x)=={'fact','is'}: kind='facts'; name=x['fact']
        elif set(x)=={'completed_step','is'}: kind='outcomes'; name=x['completed_step']
        else:raise ValueError('unsupported native predicate')
        if type(name) is not str or not name.strip():raise ValueError('invalid identity')
        ns=snapshot.get(kind,{})
        if type(ns) is not dict:raise ValueError('invalid evidence namespace')
        k=kind+':'+name;refs.add(k)
        if name in ns and ns[name] is not None:
            if type(ns[name]) is not bool:raise ValueError('invalid Boolean evidence')
            evidence[k]=ns[name]
        return dict(ref=k,is_value=x['is'])
    normalized=normalize_guard(tree,leaf)
    facts={'guard':{'profile':'native-guard-premises/1','tree':normalized},**evidence}
    required=['guard']+sorted(refs)
    truth=evaluate_guard(normalized,lambda x: None if x['ref'] not in evidence else evidence[x['ref']]==x['is_value'])
    return facts,required,truth

def signed_confirm(question,answer,run,version,tree,snapshot,key):
    from core080.grounded089 import sign
    facts,required,_=native_project(tree,snapshot)
    rec=confirm(question,deepcopy(answer),run,version,facts,required)
    body=dict(schema='scl.guard-clarification.rc5/1',record=rec,authorized=False,executed=False)
    return dict(body=body,signature=sign(key,body))

def signed_handoff(envelope,pub,anchor,question,run,version,tree,snapshot):
    from core080.grounded089 import signature_ok
    from rc5.clarification import digest
    try:
        b=envelope['body']
        if set(envelope)!= {'body','signature'} or b['schema']!='scl.guard-clarification.rc5/1' or b['authorized'] is not False or b['executed'] is not False or digest(envelope)!=anchor or not signature_ok(pub,b,envelope['signature']):raise ValueError('invalid anchored signed record')
        facts,required,truth=native_project(tree,snapshot)
        result=revalidate(b['record'],question=question,run_id=run,plan_version=version,facts=facts,required=required)
        result.update(discovered=required,guard_truth=truth)
        return result
    except (ValueError,TypeError,KeyError,AttributeError) as e:return dict(decision='hold',reason=str(e),authorized=False,executed=False,review_required=True)
