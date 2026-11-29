"""SCL 0.9.2: deterministic clarification for CLOSED task ontology.
No external actions, arbitrary-language understanding, or implicit authority grants.
"""
from dataclasses import dataclass, field
from core080.agents084 import sha
from core080.policy091 import OPERATIONS, CONSTRAINTS

class ClarificationError(ValueError): pass
MANDATORY=('requester','executor','operation','object_id','object_type','result_type','effect','constraints','permission')
PERMISSIONS={'internal','proposal_only','external_requires_approval'}
PROTECTED={'requester','executor','permission'}

@dataclass
class Session:
    participants: dict
    objects: dict
    task_id: str
    contract: dict=field(default_factory=dict)
    owner: str=''
    events: list=field(default_factory=list)
    state: str='draft'
    def __post_init__(self):
        if not isinstance(self.task_id,str) or not self.task_id.isidentifier(): raise ClarificationError('invalid task identifier')
        if not self.owner or self.owner not in self.participants:raise ClarificationError('unrecognized task owner')
        if not isinstance(self.objects,dict):raise ClarificationError('invalid object registry')
        if not isinstance(self.contract,dict) or set(self.contract)-set(MANDATORY):raise ClarificationError('unsupported contract fields')
    def _record(self,kind,**payload):
        event={'sequence':len(self.events)+1,'kind':kind,**payload,'previous':self.events[-1]['hash'] if self.events else 'GENESIS'}
        event['hash']=sha(event);self.events.append(event)
    def requirements(self):
        if self.state=='rejected':return [{'field':'task','reason':'rejected'}]
        problems=[];c=self.contract
        for key in MANDATORY:
            if key not in c or c[key] in ('',None,'anirdiṣṭa'):
                problems.append({'field':key,'reason':'missing'} )
        for key in ('requester','executor'):
            if key in c and c[key] not in self.participants:problems.append({'field':key,'reason':'unknown_participant'})
        if c.get('requester')==c.get('executor') and c.get('requester') is not None:problems.append({'field':'executor','reason':'same_as_requester'})
        op=c.get('operation')
        if op is not None and op not in OPERATIONS:problems.append({'field':'operation','reason':'unsupported_operation'})
        if op in OPERATIONS:
            inp,out,effect=OPERATIONS[op]
            for key,expected in (('object_type',inp),('result_type',out),('effect',effect)):
                if key in c and c[key]!=expected:problems.append({'field':key,'reason':'type_or_effect_conflict'})
        obj=c.get('object_id')
        if obj is not None and obj not in self.objects:problems.append({'field':'object_id','reason':'unknown_object'})
        if obj in self.objects and 'object_type' in c and c['object_type']!=self.objects[obj]:problems.append({'field':'object_type','reason':'object_registry_mismatch'})
        if 'constraints' in c:
            constraints=c['constraints']
            if not isinstance(constraints,list) or len(constraints)!=len(set(map(str,constraints))) or any(x not in CONSTRAINTS for x in constraints):problems.append({'field':'constraints','reason':'invalid_constraints'})
            elif 'no_external' in constraints and c.get('effect')=='bāhya': problems.append({'field':'effect','reason':'prohibited_external_effect'})
        if 'permission' in c and c['permission'] not in PERMISSIONS:problems.append({'field':'permission','reason':'invalid_permission'})
        if c.get('effect')=='bāhya' and c.get('permission')!='external_requires_approval':problems.append({'field':'permission','reason':'external_approval_required'})
        # all errors are stable and deduplicated, no guesswork
        seen=set();out=[]
        for p in problems:
            marker=(p['field'],p['reason'])
            if marker not in seen:out.append(p);seen.add(marker)
        return out
    def ask(self,by):
        if self.state not in ('draft','clarifying'):raise ClarificationError('not negotiable')
        if by not in self.participants:raise ClarificationError('unrecognized questioner')
        issues=self.requirements()
        if issues:
            self.state='clarifying';self._record('clarification_request',by=by,to=self.owner,issues=issues)
        return issues
    def answer(self,by,updates):
        if self.state!='clarifying' or by!=self.owner:raise ClarificationError('only task owner may resolve clarification')
        if not isinstance(updates,dict) or not updates:raise ClarificationError('empty response')
        requested={p['field'] for p in self.requirements()}
        if set(updates)-requested:raise ClarificationError('answer includes fields not requested')
        if any(k in PROTECTED and not isinstance(v,str) for k,v in updates.items()):raise ClarificationError('invalid protected field')
        # Retain preexisting constraints by default; they cannot be dropped via clarification.
        if 'constraints' in updates and 'constraints' in self.contract:
            if not isinstance(updates['constraints'],list) or not set(self.contract['constraints']).issubset(set(updates['constraints'])):
                raise ClarificationError('cannot remove established constraints')
        self.contract.update(updates);self._record('answer',by=by,fields=sorted(updates),values=updates)
        self.state='draft' if not self.requirements() else 'clarifying'
        return self.requirements()
    def propose(self):
        if self.state!='draft' or self.requirements():raise ClarificationError('unresolved requirements')
        self.state='pending_approval';self._record('proposed',by=self.owner,digest=sha(self.contract))
        return {'task':self.task_id,'contract':dict(self.contract),'contract_hash':sha(self.contract),'state':self.state}
    def approve(self,by):
        if self.state!='pending_approval' or by!=self.owner:raise ClarificationError('explicit owner approval required')
        if self.requirements() or not self.events or self.events[-1].get('kind')!='proposed' or self.events[-1].get('digest')!=sha(self.contract):raise ClarificationError('proposal changed or incomplete')
        self.state='approved';self._record('approved',by=by,contract_hash=sha(self.contract));return self.certificate()
    def reject(self,by,reason):
        if by not in self.participants or self.state not in ('draft','clarifying','pending_approval'):raise ClarificationError('invalid rejection')
        self.state='rejected';self._record('rejected',by=by,reason=reason)
    def certificate(self):
        return {'schema':'scl-clarification-092','task_id':self.task_id,'state':self.state,'contract':self.contract.copy(),'events':list(self.events),'digest':sha({'contract':self.contract,'events':self.events,'state':self.state})}

def verify_certificate(cert):
    if type(cert)!=dict or cert.get('schema')!='scl-clarification-092':return False
    events=cert.get('events');c=cert.get('contract')
    if type(events)!=list or type(c)!=dict:return False
    prev='GENESIS'
    for i,e in enumerate(events):
        if type(e)!=dict or e.get('sequence')!=i+1 or e.get('previous')!=prev:return False
        unsigned={k:v for k,v in e.items() if k!='hash'}
        if sha(unsigned)!=e.get('hash'):return False
        prev=e['hash']
    return cert.get('digest')==sha({'contract':c,'events':events,'state':cert.get('state')})
