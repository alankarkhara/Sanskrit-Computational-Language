"""Additive bounded review profiles; no live effects, no authorization grants."""
from copy import deepcopy
from grammar.clause_roles_rc4 import analyze_clause, ClauseRoleError
from morphology import MorphologyEngine
from core080 import math_ops_rc4
from rc5.clarification import digest
import unicodedata

HUMANS = MorphologyEngine({'rāma':'a_m','deva':'a_m','sītā':'ā_f'})
CASES = {'dvitīyā','tṛtīyā','pañcamī'}

def exclusion_clause(source):
    """A 2.3.32, bounded postposed vinā; retain competing attachment positions."""
    words=unicodedata.normalize('NFC',source).split()
    out=dict(source=source,status='unsupported',initial=[],surviving=[],excluded=[],authorized=False,executed=False)
    if len(words)>12 or words.count('vinā')!=1 or words.index('vinā')==0: return out
    i=words.index('vinā')-1
    readings=[x for x in HUMANS.analyze(words[i]) if x.vibhakti in CASES]
    if not readings: return out
    try: base=analyze_clause(' '.join(w for j,w in enumerate(words) if j not in (i,i+1)))
    except ClauseRoleError: return out
    if base['finite_verb']['predicate'] not in ('paṭhati','gacchati'): return out
    for a in base['analyses']:
        for r in readings:
            roles={k:v['lemma'] for k,v in a['bindings'].items()}
            for kind in ('excluded_participant',{'dvitīyā':'karma','tṛtīyā':'karaṇa','pañcamī':'apādāna'}[r.vibhakti]):
                c=dict(roles=roles,attachment=kind,participant=r.lemma,case=r.vibhakti,number=r.vacana)
                out['initial'].append(c)
                if kind=='excluded_participant': out['surviving'].append(c)
                else: out['excluded'].append(dict(candidate=c,rule='RC5-G-VINA'))
    out['status']='single' if len(out['surviving'])==1 else 'ambiguous'
    out['rules']=['2.3.32','RC5-G-VINA']; return out

OPS={'add':math_ops_rc4.add,'subtract':math_ops_rc4.subtract,'multiply':math_ops_rc4.multiply,'divide':math_ops_rc4.divide}

def calculation_review(request, verified_permission):
    """Fictional review of exact integer arithmetic, never an execution receipt."""
    r=dict(schema='scl.calculation-review.rc5/1',request=deepcopy(request),permission=verified_permission,authorized=False,executed=False)
    if type(request) is not dict or set(request)-{'actor','object','version','operation','a','b'} or any(type(request.get(k)) is not str or not request[k] for k in ('actor','object','version','operation')) or request['operation'] not in OPS:
        return dict(r,status='unsupported',rule='RC5-W-CALC-SCHEMA')
    if verified_permission is False: return dict(r,status='denied',rule='RC5-W-CALC-DENY')
    if verified_permission is not True: return dict(r,status='hold',rule='RC5-W-CALC-EVIDENCE')
    missing=[k for k in ('a','b') if request.get(k) is None]
    if missing: return dict(r,status='clarification_required',missing=missing,question='Provide '+', '.join(missing),rule='RC5-W-CALC-INPUT')
    if any(type(request[k]) is not int for k in ('a','b')): return dict(r,status='unsupported',rule='RC5-W-CALC-TYPE')
    try: value=OPS[request['operation']](request['a'],request['b'])
    except (ValueError,ArithmeticError): return dict(r,status='hold',rule='RC5-W-CALC-DOMAIN')
    return dict(r,status='review_ready',preview=str(value),rule='RC5-W-CALC-REVIEW')

def receipt(request, permission):
    report=calculation_review(request,permission)
    return dict(report=report,digest=digest(report))

def replay(record, request, permission):
    """Verify against independently supplied fictional context; not proof of external events."""
    try: return record==receipt(request,permission)
    except (TypeError,ValueError,KeyError): return False
