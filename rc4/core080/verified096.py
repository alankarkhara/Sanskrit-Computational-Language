"""SCL 0.9.6: deliberately bounded verified pure-execution perimeter.
Two typed operations: word-token count UTF8Document, Int64 add.
No arbitrary tools or external effects. Approval is pinned to a canonical contract hash.
Ed25519 trust anchor is passed in explicitly; caller must securely configure it.
"""
import base64, hashlib
from core080.grounded088 import canonical, digest
from core080.grounded089 import pubkey, sign, signature_ok
from core080.language import INT_MIN, INT_MAX

class ExecutionDenied(ValueError): pass

def require(ok, why):
    if not ok: raise ExecutionDenied(why)

def specification(contract, blobs):
    require(type(contract)==dict and type(blobs)==dict, 'invalid task or object registry')
    require(set(contract)=={'task_id','owner','executor','operation','object_id','object_type','result_type','effect','permission','constraints'}, 'unknown or missing task field')
    require(type(contract['constraints'])==list and len(contract['constraints'])==len(set(contract['constraints'])), 'invalid constraint list')
    require(contract['effect']=='pure' and contract['permission']=='internal', 'external effects not supported')
    require(set(contract['constraints']).issuperset({'no_modify'}), 'no_modify invariant required')
    require(contract['owner']!=contract['executor'] and all(type(contract[x])==str and contract[x] for x in ('task_id','owner','executor','object_id')), 'invalid principal or object')
    obj=blobs.get(contract['object_id'])
    require(type(obj)==dict and set(obj)=={'type','value','sha256'}, 'missing exact object')
    require(obj['type']==contract['object_type'], 'object type mismatch')
    value=obj['value']
    if contract['operation']=='count_tokens':
        require(contract['object_type']=='UTF8Document' and contract['result_type']=='Int64' and type(value)==str,'wrong count type')
        require(len(value.encode('utf-8'))<=65536,'oversized document')
    elif contract['operation']=='add_int64':
        require(contract['object_type']=='Int64Pair' and contract['result_type']=='Int64' and type(value)==list and len(value)==2 and all(type(v)==int and INT_MIN<=v<=INT_MAX for v in value),'wrong arithmetic type')
    else: raise ExecutionDenied('unsupported action')
    require(obj['sha256']==hashlib.sha256(canonical({'type':obj['type'],'value':value})).hexdigest(), 'object digest mismatch')
    return obj

def evaluate(contract,obj):
    value=obj['value']
    if contract['operation']=='count_tokens':
        return {'status':'success','value':len(value.split()),'type':'Int64','steps':1}
    total=value[0]+value[1]
    return {'status':'success','value':total,'type':'Int64','steps':1} if INT_MIN<=total<=INT_MAX else {'status':'overflow','value':None,'type':'Int64','steps':1}

def issue_authority(authority_private, executor_public, contract, expires, nonce):
    require(type(expires)==int and expires>=0 and type(nonce)==str and len(nonce)>=12, 'invalid grant metadata')
    grant={'schema':'scl-authority-096','executor_key':executor_public,'executor':contract['executor'],'owner':contract['owner'],'task_id':contract['task_id'],'contract_digest':digest(contract),'operation':contract['operation'],'effect':'pure','expiry':expires,'nonce':nonce}
    return {'grant':grant,'signature':sign(authority_private,grant)}

def approval(owner_private, contract):
    payload={'schema':'scl-approval-096','task_id':contract['task_id'],'contract_digest':digest(contract),'owner':contract['owner'],'approved':True}
    return {'payload':payload,'owner_key':pubkey(owner_private),'signature':sign(owner_private,payload)}

def validate_authority(contract, grant, approved, authority_pub, owner_pub, executor_pub, now, used):
    require(type(now)==int and now>=0, 'invalid time')
    require(type(grant)==dict and set(grant)=={'grant','signature'}, 'invalid grant')
    g=grant['grant'];require(type(g)==dict and set(g)=={'schema','executor_key','executor','owner','task_id','contract_digest','operation','effect','expiry','nonce'}, 'invalid grant structure')
    require(signature_ok(authority_pub,g,grant['signature']), 'bad authority signature')
    require(g=={'schema':'scl-authority-096','executor_key':executor_pub,'executor':contract['executor'],'owner':contract['owner'],'task_id':contract['task_id'],'contract_digest':digest(contract),'operation':contract['operation'],'effect':'pure','expiry':g['expiry'],'nonce':g['nonce']},'grant scope mismatch')
    require(type(g['expiry'])==int and now<=g['expiry'],'grant expired')
    require(type(g['nonce'])==str and len(g['nonce'])>=12 and (authority_pub,g['nonce']) not in used,'replayed grant')
    require(type(approved)==dict and set(approved)=={'payload','owner_key','signature'} and approved['owner_key']==owner_pub,'invalid owner approval')
    a=approved['payload'];require(a=={'schema':'scl-approval-096','task_id':contract['task_id'],'contract_digest':digest(contract),'owner':contract['owner'],'approved':True} and signature_ok(owner_pub,a,approved['signature']),'approval mismatch')
    return g

def execute(contract, objects, grant, approved, authority_pub, owner_pub, executor_private, now, used):
    obj=specification(contract,objects)
    executor_pub=pubkey(executor_private)
    g=validate_authority(contract,grant,approved,authority_pub,owner_pub,executor_pub,now,used)
    result=evaluate(contract,obj)
    body={'schema':'scl-evidence-096','contract_digest':digest(contract),'object_sha256':obj['sha256'],'grant_digest':digest(grant),'approval_digest':digest(approved),'executor_key':executor_pub,'result':result,'observations':['status','value','type','steps'],'effect':'pure'}
    evidence={'body':body,'signature':sign(executor_private,body)}
    used.add((authority_pub,g['nonce']))
    return evidence
