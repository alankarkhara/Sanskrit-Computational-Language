"""E003 revised RC2 bounded semantic ingress. No arbitrary-English understanding or implicit grants.
Original owner request is retained exactly; LLMs choose from a finite menu only.
Controlled-language recognition, native SCL validation and signed approval are separate.
"""
import re
from copy import deepcopy
from .grounded088 import digest
from .agents084 import sha
from .grounded089 import signature_ok
from .language import identifier
from .native093 import _compile, compile_dialogue, verify_dialogue
from .unified094 import Kernel
from .bridge097 import translate, run_verified
from .verify096 import verify
from .wire100 import VERSION, encode, decode, ReceiveSequence

SCHEMA='scl-semantic-review-102'
PARTICIPANTS={'User':'manuṣya','AgentA':'abhikartṛ','AgentB':'abhikartṛ'}
class SemanticError(ValueError): pass

def require(ok, message):
    if not ok: raise SemanticError(message)

def registry(objects):
    require(type(objects) is dict and 1<=len(objects)<=20,'one to twenty document objects required')
    for name,obj in objects.items():
        require(type(name) is str and identifier(name),'invalid document id')
        require(type(obj) is dict and set(obj)=={'type','value','sha256'},'invalid document')
        require(obj['type']=='UTF8Document' and type(obj['value']) is str,'document type')
        require(len(obj['value'].encode('utf-8'))<=65536,'document too large')
        require(obj['sha256']==digest({'type':obj['type'],'value':obj['value']}),'object digest mismatch')
    return {k:'UTF8Document' for k in sorted(objects)}

def menu(objects):
    return ['CLARIFY','REJECT']+['COUNT '+k for k in registry(objects)]

def interpret(source,objects):
    """Complete enumeration only for the declared controlled request grammar.
    Unknown phrasing fails closed rather than being guessed. Exact source is retained.
    In this grammar 'tokens' denotes whitespace-separated tokens.
    """
    ids=registry(objects)
    require(type(source) is str and 0<len(source)<=4096,'invalid request length/type')
    noun=r'(?:whitespace-separated tokens|the tokens|tokens)'
    name=r'([^\s.,;()]+)'
    prefix=r'Count '+noun+r' in '
    if re.fullmatch(prefix+r'my document\.?',source):
        return {'decision':'clarify','candidates':sorted(ids),'reason':'missing_object_id'}
    m=re.fullmatch(prefix+r'either '+name+r' or '+name+r'\.?',source)
    if m:
        a,b=m.groups()
        if a not in ids or b not in ids:return {'decision':'reject','candidates':[],'reason':'unknown_object'}
        if a!=b:return {'decision':'clarify','candidates':sorted({a,b}),'reason':'multiple_object_ids'}
        return {'decision':'propose','candidates':[a],'reason':'unique_object'}
    m=re.fullmatch(prefix+r'(?:document )?'+name+r'(?: without modifying it)?\.?',source)
    if m:
        obj=m.group(1)
        if obj not in ids:return {'decision':'reject','candidates':[],'reason':'unknown_object'}
        return {'decision':'propose','candidates':[obj],'reason':'unique_object'}
    return {'decision':'reject','candidates':[],'reason':'outside_controlled_grammar_or_conflict'}

def _native(task_id,objects,initial_id=None,answer=None,propose=False):
    require(type(task_id) is str and identifier(task_id),'invalid task id')
    ids=registry(objects)
    require(initial_id is None or initial_id in ids,'unknown initial object')
    require(answer is None or answer in ids,'unknown answer object')
    c={'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān',
       'object_type':'UTF8Document','result_type':'Int64','effect':'śuddha',
       'permission':'internal','constraints':'no_modify,source_only'}
    if initial_id is not None:c['object_id']=initial_id
    parts=['(spaṣṭa_saṃvāda']+['(bhāgī '+k+' '+v+')' for k,v in PARTICIPANTS.items()]
    parts+=['(vastu (id '+k+') (prakāra UTF8Document))' for k in ids]
    parts+=['(ādeśa (id '+task_id+') (owner User) '+' '.join('('+k+' '+v+')' for k,v in c.items())+')']
    if initial_id is None:
        parts+=['(spaṣṭīkaraṇa (kartṛ AgentB))']
        if answer is not None:parts+=['(uttara (kartṛ User) (kṣetra object_id) (mūlya '+answer+'))']
    if propose:parts+=['(prastāva)']
    return '\n '.join(parts)+')'

def make_frame(source,objects,sender,choice,session,answer=None):
    """Encode a canonical frame produced by one model selection (no authority)."""
    require(sender in ('AgentA','AgentB') and choice in menu(objects),'invalid sender/choice')
    kind='request' if sender=='AgentA' else ('propose' if choice.startswith('COUNT ') else choice.lower())
    f={'version':VERSION,'session':session,'sequence':0,'sender':sender,'kind':kind,
       'payload':{'original':source,'source_sha256':digest(source),'choice':choice,'owner_answer':answer}}
    return decode(encode(f))

def exchange(source,objects,a,b,session,answer=None):
    """Canonical two-agent request/response frames; no authentication or authority."""
    r=ReceiveSequence();frames=[]
    for sender,choice in [('AgentA',a),('AgentB',b)]:
        f=make_frame(source,objects,sender,choice,session,answer)
        r.accept(f);frames.append(f)
    return frames

def review_request(task_id,source,objects,frames,owner_answer=None):
    """Semantic review of actual received wire frames, not an LLM's acceptance verdict."""
    require(type(task_id) is str and identifier(task_id),'invalid task id')
    parsed=interpret(source,objects);options=menu(objects)
    require(type(frames) is list and len(frames)==2,'two frames required')
    recv=ReceiveSequence();choices=[]
    for i,f in enumerate(frames):
        f=decode(encode(f));recv.accept(f)
        sender=('AgentA','AgentB')[i]
        require(f['sender']==sender and f['session']==frames[0]['session'],'wrong participant/session')
        p=f['payload'];require(set(p)=={'original','source_sha256','choice','owner_answer'},'payload shape')
        require(p['original']==source and p['source_sha256']==digest(source) and p['owner_answer']==owner_answer,'original/clarification changed')
        require(p['choice'] in options,'choice outside finite menu')
        expected_kind='request' if i==0 else ('propose' if p['choice'].startswith('COUNT ') else p['choice'].lower())
        require(f['kind']==expected_kind,'choice/kind mismatch');choices.append(p['choice'])
    if owner_answer is not None:
        require(parsed['decision']=='clarify' and owner_answer in parsed['candidates'],'answer not licensed by original alternatives')
    resolved=owner_answer if owner_answer is not None else (parsed['candidates'][0] if parsed['decision']=='propose' else None)
    expected='COUNT '+resolved if resolved is not None else parsed['decision'].upper()
    agreement=choices[0]==choices[1]==expected
    decision='reject' if parsed['decision']=='reject' else ('pending_approval' if resolved is not None else 'clarify')
    native=None;certificate=None;issues=[];contract=None
    if parsed['decision']!='reject':
        initial=resolved if parsed['decision']=='propose' else None
        native=_native(task_id,objects,initial,owner_answer,decision=='pending_approval')
        s,_=_compile(native);issues=s.requirements();contract=deepcopy(s.contract)
        certificate=compile_dialogue(native)
        require(verify_dialogue(native,certificate),'native replay failed')
    if resolved is not None and not agreement:issues=issues+[{'field':'interpretation','reason':'model_choice_disagrees_with_source_advisory'}]
    return {'schema':SCHEMA,'task_id':task_id,'source':source,'source_sha256':digest(source),
            'owner_answer':owner_answer,'objects':{k:objects[k]['sha256'] for k in sorted(objects)},
            'frames':deepcopy(frames),'source_interpretation':parsed,'expected_choice':expected,
            'choices':choices,'model_agreement_with_source':agreement,'decision':decision,
            'issues':issues,'native_source':native,'native_certificate':certificate,'scl_contract':contract}

def _check_review(review,objects):
    require(type(review) is dict,'invalid review')
    require(review_request(review['task_id'],review['source'],objects,review['frames'],review['owner_answer'])==review,'review or object changed')
    require(review['decision']=='pending_approval','review not executable')

def execution_contract(review,objects):
    """Describe the exact bounded execution spec for a human to review; no grant issued."""
    _check_review(review,objects);c=review['scl_contract']
    return {'task_id':review['task_id'],'owner':c['requester'],'executor':c['executor'],
            'operation':'count_tokens','object_id':c['object_id'],'object_type':c['object_type'],
            'result_type':c['result_type'],'effect':'pure','permission':'internal','constraints':sorted(c['constraints'])}

def approval_payload(review,objects):
    spec=execution_contract(review,objects)
    return {'schema':'scl-owner-review-102','review_sha256':digest(review),'execution_contract_sha256':digest(spec),'approved':True}

def execute_review(review,objects,review_signature,grant,signed_approval,authority_pub,owner_pub,executor_private,now,used):
    """Require a signed owner review of exact source, selections, blob digests and contract.
    Separate RC1 cryptographic grant and approval are checked by the existing bridge.
    """
    spec=execution_contract(review,objects)
    require(signature_ok(owner_pub,approval_payload(review,objects),review_signature),'invalid signed owner review')
    s,_=_compile(review['native_source']);k=Kernel(s.task_id,s.owner,s.participants,s.objects,{})
    k.session=s;k.approve('User')
    require(translate(k,objects)==spec,'native/bridge disagreement')
    result=run_verified(k,objects,grant,signed_approval,authority_pub,owner_pub,executor_private,now,used)
    return {'review':deepcopy(review),'owner_review_signature':review_signature,'grant':deepcopy(grant),
            'signed_approval':deepcopy(signed_approval),'authority_public_key':authority_pub,'owner_public_key':owner_pub,
            'verification_time':now,'execution':result}

def verify_review_execution(package,objects,authority_pub,owner_pub):
    """Recompute the bounded result and reconstruct the expected lifecycle certificate.
    Does not independently authenticate the model identities or the supplied trust roots.
    """
    try:
        review=package['review'];spec=execution_contract(review,objects);r=package['execution']
        if not (package['authority_public_key']==authority_pub and package['owner_public_key']==owner_pub
                and signature_ok(owner_pub,approval_payload(review,objects),package['owner_review_signature'])
                and r['execution_contract']==spec and r['scl_contract']==review['scl_contract']
                and r['kernel_state']=='completed' and r['result']==r['evidence']['body']['result']
                and verify(spec,objects,package['grant'],package['signed_approval'],r['evidence'],authority_pub,owner_pub,package['verification_time'])):
            return False
        s,_=_compile(review['native_source']);k=Kernel(s.task_id,s.owner,s.participants,s.objects,{})
        k.session=s;k.approve('User');c=k.session.contract
        k.begin(c['executor'],{'authorized':True,'executor':c['executor'],'allowed_effect':c['effect'],'contract_hash':sha(c)})
        k.finish(c['executor'],{'status':'success','observation':deepcopy(r['result'])},
                 {'verified':True,'contract_hash':sha(c),'signed_result_digest':digest(r['evidence'])})
        return r['kernel_certificate']==k.certificate()
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError):return False
