"""SCL v0.9.5 model gateway, restricted task ontology.

Model output is UNTRUSTED. Only a schema-validated owner can supply clarification;
model output cannot approve, forge an identity, grant authority, or trigger execution.
Live adapters can be used with real models; offline actors exist only for testing.
"""
import json
import urllib.request
from copy import deepcopy
from dataclasses import dataclass
from .unified094 import Kernel
from .clarify092 import MANDATORY, ClarificationError
from .agents084 import sha

class GatewayError(ValueError): pass

QUESTION_LABELS = {
 'requester':'Who is requesting the task?', 'executor':'Which agent should execute it?',
 'operation':'Which exactly defined operation is requested?', 'object_id':'Which registered object?',
 'object_type':'What is its declared type?', 'result_type':'What type of result?',
 'effect':'Which effects are permitted?', 'constraints':'Which restrictions apply?',
 'permission':'What permission mode has the owner authorized?'
}

@dataclass
class OpenAICompatibleAdapter:
    """Provider-neutral chat-completion adapter; never sends secrets in transcripts.
    Endpoint and bearer token are supplied explicitly by the operator.
    """
    endpoint: str
    model: str
    token: str
    def respond(self, messages):
        if not self.endpoint.startswith('https://') and not self.endpoint.startswith('http://127.0.0.1:'):
            raise GatewayError('remote model endpoint must use HTTPS')
        body=json.dumps({'model':self.model,'messages':messages,'temperature':0}).encode()
        req=urllib.request.Request(self.endpoint,body,headers={'Content-Type':'application/json','Authorization':'Bearer '+self.token})
        with urllib.request.urlopen(req,timeout=25) as response:
            if response.status!=200:raise GatewayError('model endpoint rejected request')
            data=json.loads(response.read(524288))
        result=data['choices'][0]['message']['content']
        if not isinstance(result,str):raise GatewayError('non-text model response')
        return result

class Gateway:
    """Task discussion controller. End state is approval; execution is external.
    Exactly one task owner is authoritative; the model is advisory.
    """
    def __init__(self,kernel,requester_model=None,executor_model=None):
        if not isinstance(kernel,Kernel):raise GatewayError('expected canonical SCL Kernel')
        self.kernel=kernel
        self.models={'requester':requester_model,'executor':executor_model}
        self.exchange=[]
    def _record(self,kind,participant,payload):
        data={'seq':len(self.exchange)+1,'kind':kind,'participant':participant,'payload':deepcopy(payload),
              'prev':self.exchange[-1]['hash'] if self.exchange else 'GENESIS'}
        data['hash']=sha(data);self.exchange.append(data)
    def query_model(self,role,prompt):
        model=self.models.get(role)
        if model is None:raise GatewayError('model not connected: '+role)
        raw=model.respond([{'role':'system','content':'Propose task-field values only. Never claim permission or approval. Return JSON object with exactly one key, updates, containing requested fields only.'},
                           {'role':'user','content':prompt}])
        try:
            data=json.loads(raw)
        except (ValueError,TypeError):raise GatewayError('model response is not JSON')
        if type(data)!=dict or set(data)!={'updates'} or type(data['updates'])!=dict:raise GatewayError('invalid response schema')
        self._record('model_proposal',role,data)
        return data['updates']
    def request_clarification(self):
        c=self.kernel.session.contract
        actor=c.get('executor')
        if actor not in self.kernel.participants:actor=self.kernel.owner
        issues=self.kernel.ask(actor)
        self._record('clarification',actor,issues)
        return [{'field':e['field'],'reason':e['reason'],'question':QUESTION_LABELS.get(e['field'],'Resolve '+e['field'])} for e in issues]
    def answer_by_owner(self,updates):
        if type(updates)!=dict:raise GatewayError('invalid answer')
        # Session enforces all fields requested, owner and non-weakening constraints.
        outstanding=self.kernel.answer(self.kernel.owner,updates)
        self._record('owner_answer',self.kernel.owner,updates)
        return outstanding
    def owner_review_and_approve(self,approval):
        if approval is not True:raise GatewayError('explicit owner confirmation required')
        if self.kernel.state!='draft' or self.kernel.session.requirements():raise GatewayError('unresolved contract')
        proposed=self.kernel.propose()
        self._record('contract_preview',self.kernel.owner,proposed)
        self.kernel.approve(self.kernel.owner)
        self._record('owner_approved',self.kernel.owner,{'contract_hash':sha(self.kernel.session.contract)})
        return self.kernel.certificate()
    def transcript(self):
        return {'schema':'scl-gateway-095','task_id':self.kernel.task_id,'state':self.kernel.state,
                'events':deepcopy(self.exchange),'contract_digest':sha(self.kernel.session.contract)}

def verify_transcript(log):
    if type(log)!=dict or log.get('schema')!='scl-gateway-095' or type(log.get('events'))!=list:return False
    prev='GENESIS'
    for n,event in enumerate(log['events'],1):
        if type(event)!=dict or event.get('seq')!=n or event.get('prev')!=prev:return False
        if sha({k:v for k,v in event.items() if k!='hash'})!=event.get('hash'):return False
        prev=event['hash']
    return True  # Integrity only, not identity, authorization, or semantic replay.
