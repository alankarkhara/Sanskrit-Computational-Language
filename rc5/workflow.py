"""Review-only RC5 adapter. Explicit RC4 compatibility; no live actions."""
import re
from datetime import date
from core080.workflow_clarification_rc4 import dialogue
from core080.english_prose_rc4 import translate
from rc5.clarification import confirm, revalidate

NAME=r'[A-Za-z][A-Za-z0-9_]*'

def review(source, *, operations=None, mode='rc5'):
    if mode not in ('rc4','rc5'): raise ValueError('unknown mode')
    if mode=='rc4': return dialogue(source,operations=operations)
    base=dict(source=source,authorized=False,executed=False,review_required=True)
    m=re.fullmatch(fr'Has ({NAME}) read ({NAME})\?',source,re.I)
    if m: return dict(base,status='status_query',actor=m[1],object=m[2],operation='read',question='Has recorded reading completed?',truth='unverified')
    m=re.fullmatch(fr'Have ({NAME}) read ({NAME})(?: on (\d{{4}}-\d{{2}}-\d{{2}}))?\.?',source,re.I)
    if m:
        if m[3]:
            try: date.fromisoformat(m[3])
            except ValueError: return dict(base,status='hold',reason='invalid calendar date')
        return dict(base,status='clarification_required',actor=m[1],object=m[2],operation='read',date=m[3],time=None,precision='date' if m[3] else 'unspecified',question='What execution time or scheduling policy should apply?')
    return dialogue(source,operations=operations)

def dependencies(source, verified_snapshot, *, operations=None, answers=None):
    """Automatically project candidate semantics and referenced object state.
    Snapshot authenticity is the caller/verifier's responsibility. No grants are inferred.
    Conservative: changes to any candidate workflow semantics invalidate the record.
    """
    r=dialogue(source,operations=operations,answers=answers)
    if r['status']!='clarification_required': raise ValueError('no active clarification')
    q=r['question']; t=translate(source,operations=operations)
    paragraphs=[entry['paragraph'] for entry in t['candidates'].values()]
    facts={'menu':{'field':q['field'],'options':[o['value'] for o in q['options']]},'candidate_semantics':paragraphs}
    required=list(facts)
    for p in paragraphs:
        for step in p['steps']:
            obj=step['object']
            if isinstance(obj,str):
                key='object:'+obj
                if key not in required: required.append(key)
                evidence=verified_snapshot.get('objects',{}).get(obj)
                if isinstance(evidence,dict) and 'state' in evidence and 'type' in evidence:
                    facts[key]={k:evidence[k] for k in ('type','state','version') if k in evidence}
            elif not (isinstance(obj,dict) and 'same_as' in obj):
                key='unresolved_object:'+step['id']
                if key not in required: required.append(key)
    return q,facts,required

def record_answer(source, option_id, run_id, plan_version, verified_snapshot, *, operations=None, answers=None):
    q,facts,required=dependencies(source,verified_snapshot,operations=operations,answers=answers)
    option=next((o for o in q['options'] if o['id']==option_id),None)
    if option is None: raise ValueError('answer not in current menu')
    return confirm(q['question'],option['value'],run_id,plan_version,facts,required)

def handoff(record, source, run_id, plan_version, verified_snapshot, *, operations=None, answers=None):
    try: q,facts,required=dependencies(source,verified_snapshot,operations=operations,answers=answers)
    except ValueError as e: return dict(decision='hold',reason=str(e),authorized=False,executed=False,review_required=True)
    return revalidate(record,question=q['question'],run_id=run_id,plan_version=plan_version,facts=facts,required=required)

def selection_review(reviewed_order, current_order, count):
    if type(count) is not int or count<1: raise ValueError('invalid count')
    if reviewed_order is None or current_order is None: return dict(decision='hold',reason='missing review-time or current order',authorized=False)
    if any(type(x) is not list or len(x)<count or any(not isinstance(v,str) for v in x) or len(set(x))!=len(x) for x in (reviewed_order,current_order)): return dict(decision='hold',reason='invalid ordered identities',authorized=False)
    return dict(decision='reuse' if reviewed_order[:count]==current_order[:count] else 'reask',reviewed=reviewed_order[:count],current=current_order[:count],authorized=False)
