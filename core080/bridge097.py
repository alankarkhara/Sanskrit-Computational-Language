"""v0.9.7 fail-closed bridge from approved SCL Kernel to v0.9.6 signed execution.
Only count-token operations have a proved-by-construction vocabulary mapping here.
Approval in Kernel is an internal state, NOT a cryptographic owner signature.
Caller supplies independently trusted key bindings and a SIGNED owner approval.
"""
from copy import deepcopy
from .agents084 import sha
from .grounded088 import digest
from .verified096 import specification, execute, ExecutionDenied
from .durable098 import DurableReplayStore
from .verify096 import verify
from .unified094 import Kernel,KernelError

class BridgeError(ValueError):pass

def translate(kernel, objects):
    if not isinstance(kernel,Kernel) or kernel.state!='approved' or kernel.session.requirements() or not kernel.approval_intact():
        raise BridgeError('task requires explicit completed approval')
    c=kernel.session.contract
    if (c.get('operation'),c.get('object_type'),c.get('result_type'),c.get('effect'),c.get('permission'))!=('gaṇaya_śabdān','UTF8Document','Int64','śuddha','internal'):
        raise BridgeError('operation not in proven translation domain')
    if c.get('requester')!=kernel.owner or c.get('executor')==kernel.owner:
        raise BridgeError('owner/executor mismatch')
    if not isinstance(c.get('constraints'),list) or 'no_modify' not in c['constraints']:
        raise BridgeError('no_modify is required')
    contract={'task_id':kernel.task_id,'owner':kernel.owner,'executor':c['executor'],'operation':'count_tokens',
              'object_id':c['object_id'],'object_type':'UTF8Document','result_type':'Int64',
              'effect':'pure','permission':'internal','constraints':sorted(c['constraints'])}
    obj=objects.get(c['object_id']) if type(objects)==dict else None
    if obj is None:raise BridgeError('missing grounded object')
    specification(contract,objects)
    return contract

def run_verified(kernel,objects,grant,signed_approval,authority_pub,owner_pub,executor_private,now,used):
    if type(used)!=set:raise BridgeError('persistent replay registry must be supplied as set (not restart durable)')
    contract=translate(kernel,objects)
    # verify exact v0.9.6 cryptographic evidence BEFORE mutating lifecycle state
    evidence=execute(contract,objects,grant,signed_approval,authority_pub,owner_pub,executor_private,now,used)
    if not verify(contract,objects,grant,signed_approval,evidence,authority_pub,owner_pub,now):
        raise BridgeError('independent verification failed')
    c=kernel.session.contract
    # No application-supplied grant can be accepted at this bridge: verdict derives from signed execution.
    kernel.begin(c['executor'],{'authorized':True,'executor':c['executor'],'allowed_effect':c['effect'],'contract_hash':sha(c)})
    r=evidence['body']['result']
    # Kernel has only completed/failed: overflow recorded explicitly as failed.
    kernel.finish(c['executor'],{'status':'success' if r['status']=='success' else 'failure','observation':deepcopy(r)},
                  {'verified':True,'contract_hash':sha(c),'signed_result_digest':digest(evidence)})
    return {'scl_contract':deepcopy(c),'execution_contract':contract,'evidence':evidence,'result':deepcopy(r),
            'kernel_state':kernel.state,'kernel_certificate':kernel.certificate()}


def run_verified_durable(kernel, objects, grant, signed_approval, authority_pub, owner_pub, executor_private, now, replay_db):
    """SCL v0.9.9: approved kernel -> durable signed pure execution -> independent verification.

    Nonce is durably reserved on successful execution. Caller must retain this
    Kernel instance; no crash-atomic coordination between SQLite and kernel state.
    """
    contract = translate(kernel, objects)
    c = kernel.session.contract
    # Precheck the state and principal before consuming the durable nonce.
    if c['executor'] != contract['executor'] or kernel.state != 'approved':
        raise BridgeError('kernel cannot execute')
    with DurableReplayStore(replay_db) as store:
        evidence = store.execute_once(contract, objects, grant, signed_approval,
                                      authority_pub, owner_pub, executor_private, now)
    if not verify(contract, objects, grant, signed_approval, evidence, authority_pub, owner_pub, now):
        raise BridgeError('independent verification failed; nonce already consumed')
    kernel.begin(c['executor'], {'authorized': True, 'executor': c['executor'],
                'allowed_effect': c['effect'], 'contract_hash': sha(c)})
    result = evidence['body']['result']
    kernel.finish(c['executor'], {'status': 'success' if result['status']=='success' else 'failure',
                  'observation': deepcopy(result)},
                  {'verified': True, 'contract_hash': sha(c), 'signed_result_digest': digest(evidence)})
    return {'scl_contract': deepcopy(c), 'execution_contract': contract,
            'evidence': evidence, 'result': deepcopy(result),
            'kernel_state': kernel.state, 'kernel_certificate': kernel.certificate()}
