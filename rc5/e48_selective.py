"""E4.8 bounded selective advisory. Model suggestions never mutate a review.
Source reformulations require explicit trusted confirmation and a new review.
No claim of general prose parsing or source equivalence.
"""
import json
from copy import deepcopy
from rc5.canonical import canonical
from rc5.e46_certificate import verify, digest, issue
from rc5.e210_morphology import compile_generated
from rc5.e4_joint import optimal_question, FIELDS

PROFILE='J5.1-S1'

def projection(rows):
    if not rows: return {}, {}
    known={}; unresolved={}
    for k in (*FIELDS,'grammar'):
        values={canonical(r[k]):r[k] for r in rows}
        if len(values)==1: known[k]=deepcopy(next(iter(values.values())))
        else: unresolved[k]=[deepcopy(values[x]) for x in sorted(values)]
    return known,unresolved

def request(record, inputs, session, head, pub, costs=None):
    b=verify(record,inputs,session,head,pub,costs)
    route=b['route']['action']
    if not b['route']['model_call_requested']: return None
    known,unknown=projection(b['report']['candidates'])
    # Complete grammatical readings differ even when workflow fields agree.
    # Ask about only varying attachment fields rather than send full traces.
    if route=='advisory_question':
        gs=unknown.get('grammar',[])
        distinctions={}
        if gs:
            for k in ('address','participant','modifier','base'):
                vals={canonical(g[k]):g[k] for g in gs}
                if len(vals)>1:distinctions[k]=[vals[v] for v in sorted(vals)]
        payload=dict(kind='distinguishing_question',source=inputs['source'],alternatives=distinctions,workflow_variables={k:v for k,v in unknown.items() if k!='grammar'})
    elif route=='advisory_parse':
        # No sound partial interpretation for arbitrary unsupported prose.
        # Never present context vocabulary as inferred semantic bindings.
        payload=dict(kind='propose_reformulation',source=inputs['source'])
    else: raise ValueError('unexpected advisory route')
    return dict(profile=PROFILE,record_digest=digest(record),payload=payload)

def prompt(packet):
    p=packet['payload']
    instructions=('Return only JSON with key proposal, whose value is a string or null. '
        'Propose an equivalent supported IAST clause only if justified by source; otherwise null. Never invent missing meaning.' if p['kind']=='propose_reformulation' else
        'Return only JSON with key proposal, whose value is a string or null. Ask one question distinguishing the listed readings; do not choose a reading.')
    return instructions+' Advisory only; do not grant authority.\n'+canonical(p)

def assess(raw, packet, record, inputs, session, head, pub, costs=None):
    expected=request(record,inputs,session,head,pub,costs)
    if expected is None or canonical(expected)!=canonical(packet):raise ValueError('stale or substituted request')
    out=dict(status='invalid_output',proposal=None,review_digest=digest(record),authorized=False,executed=False,mutates_review=False)
    try:
        v=json.loads(raw)
        if type(v) is not dict or set(v)!={'proposal'}:return out
        s=v['proposal']
        if s is None:return dict(out,status='abstained')
        if type(s) is not str or not s.strip() or len(s)>512:return out
    except (ValueError,TypeError):return out
    if packet['payload']['kind']=='propose_reformulation':
        g=compile_generated(s)
        return dict(out,status='requires_source_confirmation' if g['status'] in ('single','ambiguous') else 'unsupported_proposal',proposal=s)
    return dict(out,status='requires_question_review',proposal=s)

def deterministic_attachment_question(record, inputs, session, head, pub, costs=None):
    """If and only if the entire collection is separated by modifier target,
    construct an exact two-or-more option question from the licensed targets.
    No selection, no new semantic record and no authority. Other cases abstain.
    """
    b=verify(record,inputs,session,head,pub,costs)
    if b['route']['action']!='advisory_question':return None
    rows=b['report']['candidates'];known,unknown=projection(rows)
    if set(unknown)!={'grammar'}:return None
    gs=unknown['grammar'];other={canonical({k:v for k,v in g.items() if k!='modifier'}) for g in gs}
    if len(other)!=1 or any(not isinstance(g['modifier'],dict) for g in gs):return None
    targets=[g['modifier']['target'] for g in gs]
    if len(set(targets))!=len(rows):return None
    choices=[]
    for t in sorted(targets):
        g=gs[targets.index(t)]
        if t.startswith('role:'):
            n=g['base']['roles'].get(t.split(':',1)[1]);label=n['lemma'] if n else None
        elif t in ('address','participant'):
            n=g.get(t);label=n['lemma'] if n else None
        else:return None
        if not label:return None
        choices.append(dict(target=t,nominal=label,candidate_digest=digest(next(r for r in rows if r['grammar']==g))))
    if len({c['nominal'] for c in choices})!=len(choices):return None
    return dict(profile='J5.1-S1-Q',record_digest=digest(record),question='Which nominal does the modifier describe?',choices=choices,model_call_requested=False,authorized=False,executed=False)
