"""SCL 0.9.4 unified, restricted semantic contract kernel.
Canonical contracts and transitions share v0.9.2 validation but never grant
execution authority on the basis of a transcript or contract alone.
"""
from dataclasses import dataclass, field
from copy import deepcopy
from core080.agents084 import sha
from core080.clarify092 import Session, ClarificationError, MANDATORY
from core080.policy091 import OPERATIONS
from core080.language import parse, identifier, SclError

SCHEMA='scl-unified-contract-094'
STATES=('draft','clarifying','pending_approval','approved','executing','completed','failed','rejected','cancelled')
class KernelError(ValueError): pass

def canonical_contract(task_id,owner,participants,objects,contract):
    if type(participants)!=dict or type(objects)!=dict or type(contract)!=dict:
        raise KernelError('registries and contract must be dictionaries')
    if type(task_id)!=str or not identifier(task_id) or owner not in participants:
        raise KernelError('invalid task identity/owner')
    s=Session(deepcopy(participants),deepcopy(objects),task_id,deepcopy(contract),owner)
    return {'schema':SCHEMA,'id':task_id,'owner':owner,'participants':dict(sorted(participants.items())),
            'objects':dict(sorted(objects.items())),'contract':deepcopy(s.contract),
            'requirements':s.requirements()}

@dataclass
class Kernel:
    task_id: str
    owner: str
    participants: dict
    objects: dict
    contract: dict
    session: Session=field(init=False)
    executions: list=field(default_factory=list)
    def __post_init__(self):
        canonical_contract(self.task_id,self.owner,self.participants,self.objects,self.contract)
        self.session=Session(deepcopy(self.participants),deepcopy(self.objects),self.task_id,deepcopy(self.contract),self.owner)
    @property
    def state(self):return self.session.state
    def ask(self,by):return self.session.ask(by)
    def answer(self,by,updates):return self.session.answer(by,deepcopy(updates))
    def propose(self):return self.session.propose()
    def approve(self,by):return self.session.approve(by)
    def reject(self,by,reason):return self.session.reject(by,reason)
    def cancel(self,by):
        if by!=self.owner or self.state in ('executing','completed','failed','cancelled','rejected'):
            raise KernelError('cancel prohibited')
        self.session.state='cancelled';self.session._record('cancelled',by=by)
    def approval_intact(self):
        approvals=[e for e in self.session.events if e.get('kind')=='approved']
        return bool(approvals and approvals[-1].get('contract_hash')==sha(self.session.contract))
    def begin(self,by,grant):
        if self.state!='approved' or self.session.requirements() or not self.approval_intact():raise KernelError('execution requires approved complete contract')
        c=self.session.contract
        if by!=c['executor']:raise KernelError('wrong executor')
        # Grant is an application-supplied authorization verdict, not authentication.
        # In the verified 0.8.9 transport, the *caller* MUST validate an Ed25519 grant.
        if type(grant)!=dict or grant.get('contract_hash')!=sha(c) or grant.get('executor')!=by or grant.get('allowed_effect')!=c['effect'] or grant.get('authorized') is not True:
            raise KernelError('missing external authorization verdict')
        self.session.state='executing';self.session._record('execution_started',by=by,contract_hash=sha(c))
    def finish(self,by,result,evidence):
        if self.state!='executing' or by!=self.session.contract['executor'] or not self.approval_intact():raise KernelError('not executing')
        if type(evidence)!=dict or evidence.get('contract_hash')!=sha(self.session.contract) or evidence.get('verified') is not True:
            raise KernelError('missing verified execution evidence')
        if type(result)!=dict or result.get('status') not in ('success','failure'):
            raise KernelError('invalid execution result')
        self.session.state='completed' if result['status']=='success' else 'failed'
        self.session._record('execution_finished',by=by,result_digest=sha(result),evidence_digest=sha(evidence),status=result['status'])
        self.executions.append({'result':deepcopy(result),'evidence':deepcopy(evidence)})
    def certificate(self):
        c={'schema':SCHEMA,'task':canonical_contract(self.task_id,self.owner,self.participants,self.objects,self.session.contract),
           'state':self.state,'events':deepcopy(self.session.events),'executions':deepcopy(self.executions)}
        c['digest']=sha(c);return c

def compile_native(source):
    """Compile native 0.9.3 syntax, then normalize it through the unified kernel.
    No execution is inferred from approval. Unsupported forms fail closed.
    """
    from core080.native093 import _compile
    s,_=_compile(source)
    k=Kernel(s.task_id,s.owner,s.participants,s.objects,{})
    # Replay the native source directly under the original restrictive parser;
    # normalize the resulting state and event history without changing meaning.
    k.session=s
    return k.certificate()

def verify_native(source,certificate):
    try:return type(certificate)==dict and compile_native(source)==certificate
    except (SclError,ClarificationError,KernelError,TypeError,KeyError,ValueError):return False

def execute_signed_document(k,source,document,envelope,executor_key,authority_pub,now,used_nonces):
    """Authorized bounded document operation using v0.8.9 signed grants/results.
    Only uses the exact v0.8.9 token-count operation; no general tool execution.
    """
    from core080.grounded089 import compile_source,execute_request,verify_result
    from core080.grounded088 import digest
    if k.state!='approved' or k.session.requirements() or not k.approval_intact():raise KernelError('task not approved')
    contract=compile_source(source)
    task=contract['task'];c=k.session.contract
    if (task['id']!=k.task_id or task['kartṛ']!=c['requester'] or
        task['pratigrahītṛ']!=c['executor'] or task['kriyā']!=c['operation'] or
        task['lakṣya']!=c['object_id'] or task['pariṇāma']!=c['result_type'] or
        task['prabhāva']!=c['effect'] or contract['object']['type']!=c['object_type']):
        raise KernelError('signed execution does not match approved task')
    result=execute_request(envelope,executor_key,authority_pub,now,used_nonces)
    if not verify_result(source,document,envelope,result,authority_pub,now):
        raise KernelError('signed result verification failed')
    # Signed execution already finished successfully. Record start and finish
    # atomically after verification to avoid treating an approval as execution.
    k.begin(c['executor'],{'authorized':True,'executor':c['executor'],'allowed_effect':c['effect'],'contract_hash':sha(c)})
    k.finish(c['executor'],result['body']['result'],{'verified':True,'contract_hash':sha(c),'signed_result_digest':digest(result)})
    return result
