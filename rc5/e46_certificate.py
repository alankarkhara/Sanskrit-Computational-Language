"""Additive J5.1 replay certificates and conservative advisory routing.
The caller supplies authenticated input, session and current head independently.
No model output is accepted as evidence or as a workflow decision.
"""
from copy import deepcopy
from hashlib import sha256
from rc5.canonical import canonical
from rc5.e4_joint import solve, optimal_question, FIELDS
from core080.grounded089 import sign, signature_ok

PROFILE='J5.1-R1'
SCHEMA='scl.joint-review.rc5/1'

def digest(value):
    return sha256(canonical(value).encode('utf-8')).hexdigest()

def route(report, costs=None):
    status=report['status']; rows=report['candidates']
    result=dict(action='hold',model_call_requested=False,question=None,worst_cost=None)
    if status=='unsupported':
        return dict(result,action='advisory_parse',model_call_requested=True)
    if status=='conflict': return dict(result,action='report_conflict')
    if status=='hold': return result
    if status=='single' and len(rows)==1:
        return dict(result,action=rows[0]['disposition'])
    if status!='ambiguous' or len(rows)<2: raise ValueError('invalid solver report')
    if len(rows)>16: return dict(result,action='candidate_budget_hold')
    q=optimal_question(rows,costs)
    if q['status']=='ask': return dict(result,action='clarify',question=q['question'],worst_cost=q['worst_cost'])
    return dict(result,action='advisory_question',model_call_requested=True)

def body(inputs, session, head, costs=None):
    if type(session) is not str or not session or type(head) is not str or not head:
        raise ValueError('trusted session/head required')
    if type(inputs) is not dict: raise ValueError('typed inputs required')
    if costs is not None and (type(costs) is not dict or not costs or any(k not in FIELDS or type(v) is not int or v<=0 for k,v in costs.items())):
        raise ValueError('invalid clarification costs')
    report=solve(**deepcopy(inputs)); decision=route(report,costs)
    return dict(schema=SCHEMA,profile=PROFILE,session=session,head=head,input_digest=digest(inputs),cost_digest=digest(costs),report=report,route=decision,authorized=False,executed=False)

def issue(inputs, session, head, key, costs=None):
    b=body(inputs,session,head,costs)
    return dict(body=b,signature=sign(key,b))

def verify(record, inputs, session, head, public_key, costs=None):
    if type(record) is not dict or set(record)!={'body','signature'}: raise ValueError('certificate schema')
    b=record['body']
    if not signature_ok(public_key,b,record['signature']): raise ValueError('invalid signature')
    if canonical(b)!=canonical(body(inputs,session,head,costs)): raise ValueError('certificate does not match trusted context and replay')
    return deepcopy(b)

def advisory_request(record, inputs, session, head, public_key, costs=None):
    """Build a local advisory packet after verification; never dispatch it.
    Caller must separately approve external disclosure of source and parses.
    No approval/completion/permission/clock evidence is included.
    """
    verified=verify(record,inputs,session,head,public_key,costs)
    if not verified['route']['model_call_requested']: return None
    fields=FIELDS+('grammar',)
    return dict(task=verified['route']['action'],input_digest=verified['input_digest'],
                source=inputs['source'],
                candidates=[{k:deepcopy(r[k]) for k in fields} for r in verified['report']['candidates']],
                instruction='Advisory only. Propose a parse or distinguishing question; do not authorize, execute, confirm intent or change evidence.')
