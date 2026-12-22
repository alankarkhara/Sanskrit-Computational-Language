"""Bounded clarification-to-plan compiler and atomic read-only fixture executor.

Recompute authoritative analysis, never trust externally supplied report/plan.
Receipts choose occurrences; separate host permit binds complete plan + facts.
No network, real email, document mutation or external tool invocation.
"""
from datetime import datetime,timezone
from rc6.analyzer31 import resume
from rc6.review import fingerprint
from copy import deepcopy
from hashlib import sha256

SCHEMA='scl.rc6.plan32/1'
def compile_plan(packet,documents=(),people=(),*,session,snapshot,receipts=(),trusted_lookup):
    documents=tuple(documents);people=tuple(people)
    review=resume(packet,documents,people,session=session,snapshot=snapshot,receipts=receipts,trusted_lookup=trusted_lookup)
    result=dict(schema=SCHEMA,source=packet['source'],source_binding=review['binding'],session=session,snapshot=snapshot,
                status='hold',questions=review['questions'],plan=None,authorized=False,executed=False)
    if review['questions'] or review['status'] not in ('confirmed_bounded_interpretation','bounded_review_ready'):
        return dict(result,reason='unresolved_or_unsupported_source')
    wr=review['workflow'].get('report',{})
    if not wr.get('steps'):return dict(result,reason='no_whole_workflow')
    overlay={(x['step'],x['field']):x['selected'] for x in review.get('confirmed',[])}
    steps=[];restrictions=[];used=set()
    def choose(slot,i,field):
        if slot is None:return None
        if 'inherits_from' in slot:
            prior=slot['inherits_from']
            if field!='object' or type(prior) is not int or not 1<=prior<i or prior>len(steps):raise ValueError('invalid antecedent')
            return deepcopy(steps[prior-1]['object'])
        opts=slot.get('choices',[])
        if len(opts)==1:return deepcopy(opts[0])
        key=(i,field);sel=overlay.get(key)
        if sel not in opts:raise ValueError('unconfirmed identity')
        used.add(key);return deepcopy(sel)
    try:
        for s in wr['steps']:
            i=s['id'];guard=s['guard'];after=s['after_step'];action=s['action']
            if i!=len(steps)+1 or after not in (None,i-1):raise ValueError('invalid dependency')
            g=None
            if guard:
                scope=guard.get('steps')
                if guard.get('scope')=='both_steps' and scope==[1,2]:owner=1
                elif guard.get('scope')=='step_only' and scope==[i]:owner=i
                else:raise ValueError('unresolved guard scope')
                g=dict(kind='approval',by=choose(guard['by'],owner,'approver'),scope=scope,state='requires_host_evidence')
            t=deepcopy(s['time'])
            steps.append(dict(id=i,action=action,actor=choose(s['actor'],i,'actor'),object=choose(s['object'],i,'object'),
                              recipient=choose(s['recipient'],i,'recipient'),after_step=after,guard=g,time=t,source_span=deepcopy(s['span'])))
        for j,s in enumerate(wr.get('restrictions',[]),len(steps)+1):
            restrictions.append(dict(action=s['action'],object=choose(s['object'],j,'object'),source_span=deepcopy(s['span'])))
        if set(overlay)!=used:raise ValueError('unused confirmation')
        for s in steps:
            if s['actor'] is None or s['object'] is None:raise ValueError('incomplete role')
            if s['action'] in ('email','share') and s['recipient'] is None:raise ValueError('incomplete recipient')
            for r in restrictions:
                affected={'email','share'} if r['action']=='send' else {r['action']}
                if s['action'] in affected and s['object']['id']==r['object']['id']:raise ValueError('prohibition conflict')
    except (ValueError,KeyError,TypeError,IndexError):
        return dict(result,reason='plan_equivalence_failed')
    gaps=[]
    for s in steps:
        if s['action']!='read':gaps.append(dict(step=s['id'],reason='effect_contract_not_implemented',action=s['action']))
        if s['time'] is None:gaps.append(dict(step=s['id'],reason='time_unspecified'))
    plan=dict(schema=SCHEMA,source_binding=review['binding'],session=session,snapshot=snapshot,steps=steps,restrictions=restrictions,
              compilation_scope='bounded_workflow_grammar',execution_contract='read_only_fixture')
    digest=fingerprint(plan)
    return dict(result,status='compiled_with_gaps' if gaps else 'compiled',plan=plan,plan_digest=digest,gaps=gaps)

def execute_read_fixture(packet,documents=(),people=(),*,session,snapshot,receipts=(),trusted_lookup,permit,permit_lookup,approval_lookup,clock,contents,run_id,ledger):
    """Atomic read-only execution over host-owned in-memory fixture snapshot.
    Permit and approval lookup authenticate and scope tokens independently.
    Ledger is trusted host state (single-threaded reference implementation).
    """
    def hold(reason,plan=None):return dict(status='hold',reason=reason,plan_digest=plan,authorized=False,executed=False,results=[])
    if not all(callable(f) for f in (trusted_lookup,permit_lookup,approval_lookup,clock)) or not isinstance(run_id,str) or not run_id or type(ledger) is not dict:return hold('invalid_host_contract')
    compiled=compile_plan(packet,documents,people,session=session,snapshot=snapshot,receipts=receipts,trusted_lookup=trusted_lookup)
    if compiled['status']!='compiled':return hold('not_execution_complete',compiled.get('plan_digest'))
    plan=compiled['plan'];pid=compiled['plan_digest'];runkey=fingerprint([session,snapshot,run_id])
    if runkey in ledger:return hold('run_id_already_used',pid)
    now=clock()
    if not isinstance(now,datetime) or now.tzinfo is None or now.utcoffset() is None:return hold('invalid_trusted_time',pid)
    now=now.astimezone(timezone.utc)
    if type(contents) is not dict:return hold('invalid_fixture_snapshot',pid)
    # Authenticate the plan before accessing contents; bind contents by trusted
    # snapshot identity, never accept a clarification token as a permit.
    if permit_lookup(permit,session,snapshot,pid,run_id,now.isoformat()) is not True:return hold('no_current_plan_permit',pid)
    for s in plan['steps']:
        t=s['time']
        if t['kind'] in ('at','before'):
            bound=datetime.fromisoformat(t['value'].upper().replace('Z','+00:00')).astimezone(timezone.utc)
            if (t['kind']=='at' and now!=bound) or (t['kind']=='before' and now>=bound):return hold('time_constraint',pid)
        elif t['kind']!='immediate':return hold('unsupported_time',pid)
        if s['guard']:
            g=s['guard']
            if approval_lookup(session,snapshot,pid,g['by']['id'],tuple(g['scope'])) is not True:return hold('approval_missing',pid)
        if s['object']['id'] not in contents or type(contents[s['object']['id']]) is not str:return hold('object_content_missing',pid)
    # All preconditions checked. No side effects beyond the in-memory receipt.
    results=[]
    for s in plan['steps']:
        obj=s['object']['id'];data=contents[obj]
        results.append(dict(step=s['id'],action='read',actor=s['actor']['id'],object=obj,content_sha256=sha256(data.encode("utf-8")).hexdigest(),character_count=len(data),after_step=s['after_step']))
    receipt=dict(status='executed_read_fixture',session=session,snapshot=snapshot,run_id=run_id,plan_digest=pid,authorized=True,executed=True,external_effects=False,results=results,clock=now.isoformat())
    receipt['receipt_digest']=fingerprint(receipt);ledger[runkey]=deepcopy(receipt)
    return receipt
