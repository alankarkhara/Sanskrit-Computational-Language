"""Evidence-bound clarification; review only, never authorizes execution."""
import hashlib
import json


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
        separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def confirm(question, answer, run_id, plan_version, facts, required):
    if not question or not run_id or not plan_version or not required or len(set(required)) != len(required):
        raise ValueError('missing record identity or dependencies')
    if any(k not in facts for k in required):
        raise ValueError('missing verified evidence')
    return dict(schema='scl.clarification.rc5/1', question=question, answer=answer,
                run_id=run_id, plan_version=plan_version,
                dependencies={k:digest(facts[k]) for k in sorted(required)},
                state='confirmed_clarification')


def revalidate(record, *, question, run_id, plan_version, facts, required):
    """facts must originate in a trusted verifier, not an unverified agent claim."""
    deps=record['dependencies']
    missing=sorted(set(required)-facts.keys())
    changed=sorted(k for k in deps.keys() & facts.keys() if deps[k]!=digest(facts[k]))
    if record['schema']!='scl.clarification.rc5/1' or record['run_id']!=run_id:
        decision,reason='hold','record schema or run mismatch'
    elif missing or set(deps)-facts.keys():
        decision,reason='hold','required evidence missing'
    elif changed or set(required)!=set(deps) or question!=record['question']:
        decision,reason='reask','question or relevant facts changed'
    else:
        decision,reason='reuse','all required dependencies unchanged'
    return dict(decision=decision,reason=reason,changed=changed,
                missing=sorted(set(missing)|(set(deps)-facts.keys())),
                original_plan_version=record['plan_version'],current_plan_version=plan_version,
                answer=record['answer'] if decision=='reuse' else None,
                review_required=True,authorized=False,executed=False)
