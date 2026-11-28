"""SCL 0.8.9 bounded authenticated grounded document tasks.

A signed authority grant names exact executor public key, action, target, expiration
counter and allowed effect. Demonstration supplies a document blob explicitly.
The checker validates the blob digest, signed request, grant, and recomputes output.
Cryptographic authenticity depends on protected private keys and trusted grant signer.
"""
import base64, hashlib, json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
from core080.grounded088 import canonical,digest,ContractError,reject
from core080.language import parse

SCHEMA='scl-task-089'

def pubkey(key):
    return base64.b64encode(key.public_key().public_bytes(encoding=serialization.Encoding.Raw,format=serialization.PublicFormat.Raw)).decode()

def sign(key,data):return base64.b64encode(key.sign(canonical(data))).decode()

def signature_ok(b64_pub,data,b64_sig):
    try:
        p=base64.b64decode(b64_pub,validate=True);s=base64.b64decode(b64_sig,validate=True)
        if len(p)!=32 or len(s)!=64:return False
        Ed25519PublicKey.from_public_bytes(p).verify(s,canonical(data));return True
    except (ValueError,InvalidSignature,TypeError):return False

def fields(node, expected):
    reject(isinstance(node,tuple) and node and all(isinstance(x,tuple) and len(x)==2 and all(isinstance(k,str) for k in x) for x in node[1:]),'invalid form')
    d={}
    for k,v in node[1:]:
        reject(k in expected and k not in d,'unexpected/duplicate field');d[k]=v
    reject(set(d)==set(expected),'missing field');return d

def compile_source(source):
    """Canonical SCL document-task contract, no natural-language free-form task action."""
    root=parse(source);reject(isinstance(root,tuple) and root and root[0]=='kārya_pramāṇa','expected kārya_pramāṇa')
    reject(len(root)==3 and root[1][0]=='vastu' and root[2][0]=='ādeśa','document then task required')
    ob=fields(root[1],('id','prakāra','sha256'))
    reject(ob['prakāra']=='UTF8Document' and len(ob['sha256'])==64 and all(c in '0123456789abcdef' for c in ob['sha256']),'unsupported typed object/hash')
    job=fields(root[2],('id','kartṛ','pratigrahītṛ','kriyā','lakṣya','pariṇāma','prabhāva','anumati'))
    reject(job['kartṛ']!=job['pratigrahītṛ'] and job['kriyā']=='gaṇaya_śabdān' and job['lakṣya']==ob['id'],'invalid task routing or operation')
    reject(job['pariṇāma']=='Int64' and job['prabhāva']=='śuddha' and job['anumati']=='antarika','invalid output/effect/permission')
    return {'schema':SCHEMA,'object':{'id':ob['id'],'type':ob['prakāra'],'sha256':ob['sha256']},'task':job}

def issue_grant(root_key, executor_pub, contract, expires_at, authority='Operator'):
    reject(type(expires_at)==int and expires_at>=0,'invalid expiry')
    grant={'schema':'scl-grant-089','authority':authority,'executor_key':executor_pub,
           'requester':contract['task']['kartṛ'],'executor':contract['task']['pratigrahītṛ'],
           'contract_digest':digest(contract),'operation':'gaṇaya_śabdān','effect':'pure','expires_at':expires_at}
    return {'grant':grant,'signature':sign(root_key,grant)}

def authenticated_request(source,document,requester_key,grant,nonce):
    reject(type(document)==bytes,'document must be raw bytes')
    reject(type(nonce)==str and len(nonce)>=12,'invalid nonce')
    contract=compile_source(source)
    payload={'schema':'scl-request-089','contract':contract,'document_b64':base64.b64encode(document).decode(),
             'nonce':nonce,'grant':grant,'requester_key':pubkey(requester_key)}
    return {'payload':payload,'signature':sign(requester_key,payload)}

def execute_request(envelope,executor_key,authority_pub,now,used_nonces):
    reject(type(now)==int and now>=0,'invalid time')
    reject(type(envelope)==dict and set(envelope)=={'payload','signature'},'invalid envelope')
    p=envelope['payload']; reject(type(p)==dict and set(p)=={'schema','contract','document_b64','nonce','grant','requester_key'},'invalid request structure')
    reject(p['schema']=='scl-request-089' and signature_ok(p['requester_key'],p,envelope['signature']),'invalid requester signature')
    reject(p['nonce'] not in used_nonces,'replayed nonce')
    c=p['contract'];reject(c['schema']==SCHEMA,'invalid contract schema')
    g=p['grant'];reject(type(g)==dict and set(g)=={'grant','signature'},'invalid grant')
    grant=g['grant']; reject(type(grant)==dict and grant['schema']=='scl-grant-089' and signature_ok(authority_pub,grant,g['signature']),'invalid authority signature')
    reject(grant['contract_digest']==digest(c) and grant['requester']==c['task']['kartṛ'] and grant['executor']==c['task']['pratigrahītṛ'],'grant mismatch')
    reject(grant['executor_key']==pubkey(executor_key) and grant['operation']==c['task']['kriyā'] and grant['effect']=='pure','executor authority mismatch')
    reject(now<=grant['expires_at'],'expired authority')
    try:document=base64.b64decode(p['document_b64'],validate=True);content=document.decode('utf-8','strict')
    except (ValueError,UnicodeDecodeError):raise ContractError('invalid UTF8 document')
    reject(len(document)<=65536,'document too large')
    reject(hashlib.sha256(document).hexdigest()==c['object']['sha256'],'incorrect object identity')
    # Stable ASCII-space tokenization, explicitly excludes broader NLP semantics.
    value=len(content.split())
    reject(value<2**63,'output overflow')
    used_nonces.add(p['nonce'])
    result={'status':'success','value':value,'type':'Int64','observations':['status','value','type'],'algorithm':'unicode-whitespace-split-v1'}
    body={'schema':'scl-result-089','request_digest':digest(p),'contract_digest':digest(c),
          'document_sha256':c['object']['sha256'],'executor_key':pubkey(executor_key),'result':result}
    return {'body':body,'signature':sign(executor_key,body)}

def verify_result(source,document,envelope,result,authority_pub,now):
    try:
        c=compile_source(source)
        p=envelope['payload'];g=p['grant'];gr=g['grant'];body=result['body']
        reject(p['contract']==c and base64.b64decode(p['document_b64'],validate=True)==document,'source/object disagreement')
        reject(signature_ok(p['requester_key'],p,envelope['signature']),'bad requester')
        reject(signature_ok(authority_pub,gr,g['signature']) and now<=gr['expires_at'],'bad grant')
        reject(gr['contract_digest']==digest(c) and gr['executor_key']==body['executor_key'],'grant/recipient mismatch')
        reject(gr['requester']==c['task']['kartṛ'] and gr['executor']==c['task']['pratigrahītṛ'] and gr['operation']==c['task']['kriyā'] and gr['effect']=='pure','grant scope mismatch')
        reject(hashlib.sha256(document).hexdigest()==c['object']['sha256'],'document mismatch')
        reject(signature_ok(body['executor_key'],body,result['signature']),'invalid executor')
        reject(body['request_digest']==digest(p) and body['contract_digest']==digest(c) and body['document_sha256']==c['object']['sha256'],'binding mismatch')
        reject(body['result']=={'status':'success','value':len(document.decode('utf-8').split()),'type':'Int64','observations':['status','value','type'],'algorithm':'unicode-whitespace-split-v1'},'replay mismatch')
        return True
    except (KeyError,TypeError,ValueError,UnicodeDecodeError,OverflowError,ContractError):return False
