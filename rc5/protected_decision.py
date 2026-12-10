"""E2.1 review-only trusted component boundary, not an authorization mechanism."""
from copy import deepcopy
from rc5.e2 import component, FIELDS
from rc5.clarification import digest
from rc5.e11 import strict_json

VERSION = 'scl.protected-decision/1'
# Only fields admitted by the bounded E2 component contract.
STATUSES = {
 'clause': {'single','ambiguous','unsupported','hold'},
 'reference': {'review_ready','ambiguous','hold'},
 'temporal': {'status_query','clarification_required','unsupported','hold'},
 'workflow': {'clarification_required','review_ready','hold','unsupported'},
 'quantified': {'hold','condition_met','condition_not_met'},
 'authority': {'clarification_required','denied','hold','review_ready','unsupported'},
 'handoff': {'reuse','reask','hold'},
}

def context(case):
    # Never consume the benchmark expected label, even if supplied by caller.
    return deepcopy({k:case[k] for k in ('id','group','source','evidence')})

def validate(group, decision):
    if type(decision) is not dict or set(decision)!=set(FIELDS[group].split(',')) or decision['status'] not in STATUSES[group]:
        raise ValueError('decision contract')
    s=decision['status']
    if group=='quantified' and (decision['truth'] is not {'hold':None,'condition_met':True,'condition_not_met':False}[s]):
        raise ValueError('inconsistent truth and status')
    if group=='clause' and (type(decision['target']) is not str if s=='single' else decision['target'] is not None):
        raise ValueError('clause target')
    if group=='reference' and (type(decision['surviving']) is not list or any(type(x) is not str for x in decision['surviving'])):
        raise ValueError('reference list')
    if group=='temporal' and any(x is not None and type(x) is not str for x in (decision['date'],decision['time'])):
        raise ValueError('temporal fields')
    if group=='workflow' and (type(decision['remaining']) is not int or decision['remaining']<0):
        raise ValueError('workflow candidates')
    return deepcopy(decision)

def issue(case):
    c=context(case); d=validate(c['group'],component(c))
    return dict(schema=VERSION,context_digest=digest(c),decision=d,authorized=False,executed=False)

def verify(record, case):
    # Recompute against independently supplied current trusted context. The digest alone is not authentication.
    try: return digest(record)==digest(issue(case))
    except (ValueError,TypeError,KeyError): return False

def handoff(record, current_case, model_text=None):
    """Model proposal is diagnostic only; cannot overwrite the protected result."""
    if not verify(record,current_case):
        return dict(status='hold',reason='record or current context not verified',decision=None,authorized=False,executed=False)
    state='not_requested'
    if model_text is not None:
        try:
            proposed=validate(current_case['group'],strict_json(model_text.strip()))
            state='matched' if digest(proposed)==digest(record['decision']) else 'conflicting_proposal'
        except (ValueError,TypeError,KeyError,AttributeError): state='invalid_proposal'
    return dict(status='protected_review',decision=deepcopy(record['decision']),model_proposal=state,authorized=False,executed=False)

def revise(record, previous_case, current_case):
    # Explicit re-evaluation only, after old record verification and same case identity.
    if not verify(record,previous_case) or previous_case['id']!=current_case['id'] or previous_case['group']!=current_case['group']:
        raise ValueError('revision context not verified')
    return issue(current_case)
