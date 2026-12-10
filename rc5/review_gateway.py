"""Opt-in additive review gateway for G5.1 and evidence-dependent guard policies.
Not the original CLI, an unrestricted prose parser, or a production trust root.
The caller supplies independently trusted current snapshot, anchor and key;
model-generated inputs are proposals, not authenticated context.
"""
from copy import deepcopy
from rc5.e210_morphology import compile_generated
from rc5.e210_minimal import discover, handoff as minimal_handoff, SCOPE, SCHEMA as MIN_SCHEMA
from rc5.e29_dependencies import signed_handoff as conservative_handoff, native_project

PROFILE='RC5-RG1'
GENERIC='confirmed_generic_guard_answer'

def review(request,*,trusted_context=None):
    def result(status,reason,report=None):return dict(profile=PROFILE,status=status,reason=reason,report=report,authorized=False,executed=False)
    try:
        if type(request) is not dict:raise ValueError('typed request required')
        mode=request.get('operation')
        if mode=='generated_clause':
            if set(request)!= {'operation','source'}:raise ValueError('unexpected clause request fields')
            report=compile_generated(request['source'])
            return result(report['status'],'complete bounded grammatical candidate set; not confirmed intent',report)
        if type(trusted_context) is not dict:raise ValueError('independently supplied trusted context required')
        if mode=='guard_review':
            if set(request)!= {'operation','guard'} or set(trusted_context)!= {'snapshot'}:raise ValueError('guard review contract')
            d=discover(request['guard'],trusted_context['snapshot'])
            return result('hold' if d['truth'] is None else 'condition_met' if d['truth'] else 'condition_not_met','review only; witness truth does not confirm human intent',d)
        if mode=='guard_clarification_handoff':
            if set(request)!= {'operation','envelope'} or set(trusted_context)!= {'public_key','anchor','question','run','version','guard','snapshot','confirmation_scope'}:raise ValueError('guard handoff contract')
            t=trusted_context;b=request['envelope']['body'];scope=t['confirmation_scope'];schema=b['schema']
            args=(request['envelope'],t['public_key'],t['anchor'],t['question'],t['run'],t['version'],t['guard'],t['snapshot'])
            if schema==MIN_SCHEMA and scope==SCOPE:r=minimal_handoff(*args)
            elif schema=='scl.guard-clarification.rc5/1' and scope==GENERIC:r=conservative_handoff(*args)
            else:return result('hold','confirmation scope and signed record schema do not match')
            return result(r['decision'],r.get('reason','record revalidated'),r)
        return result('unsupported','unsupported operation or profile')
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,RecursionError) as exc:
        return result('hold',str(exc))
