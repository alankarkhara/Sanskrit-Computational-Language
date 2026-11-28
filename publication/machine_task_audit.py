"""Bounded executable verification of the SCL v0.8.9 *restricted* task runtime.
This is NOT a proof assistant or universal soundness proof.
"""
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.grounded089 import (compile_source, authenticated_request, issue_grant,
    execute_request, verify_result, pubkey)
from core080.grounded088 import ContractError

DOCS = [b'', b'a', b'a b', b'a\nb', 'é ñ'.encode(), b' x  y \n z ']


def source_for(d):
    h=hashlib.sha256(d).hexdigest()
    return f'''(kārya_pramāṇa (vastu (id doc42) (prakāra UTF8Document) (sha256 {h}))
    (ādeśa (id task42) (kartṛ AgentA) (pratigrahītṛ AgentB)
    (kriyā gaṇaya_śabdān) (lakṣya doc42) (pariṇāma Int64)
    (prabhāva śuddha) (anumati antarika)))'''

root = Ed25519PrivateKey.from_private_bytes(bytes([13])*32)
requester = Ed25519PrivateKey.from_private_bytes(bytes([17])*32)
worker = Ed25519PrivateKey.from_private_bytes(bytes([19])*32)
other = Ed25519PrivateKey.from_private_bytes(bytes([23])*32)
checks = {'valid_deterministic':0,'valid_result':0,'tampered_document_rejected':0,
          'tampered_request_rejected':0,'wrong_executor_rejected':0,
          'expired_grant_rejected':0,'replay_rejected':0,'invalid_contract_rejected':0}
fail=[]

def demand(ok, label):
    if not ok: fail.append(label)

def denied(fn):
    try: fn(); return False
    except (ContractError, ValueError, TypeError, KeyError): return True

for i,d in enumerate(DOCS):
    src=source_for(d)
    contract=compile_source(src)
    grant=issue_grant(root,pubkey(worker),contract,expires_at=100)
    req=authenticated_request(src,d,requester,grant,f'nonce-example-{i:05d}')
    a=execute_request(req,worker,pubkey(root),now=50,used_nonces=set())
    b=execute_request(req,worker,pubkey(root),now=50,used_nonces=set())
    demand(a==b,'determinism:'+str(i)); checks['valid_deterministic']+=1
    demand(a['body']['result']['value']==len(d.decode().split()),'value:'+str(i))
    demand(verify_result(src,d,req,a,pubkey(root),50),'result:'+str(i)); checks['valid_result']+=1
    demand(not verify_result(src,d+b'!',req,a,pubkey(root),50),'wrong object:'+str(i)); checks['tampered_document_rejected']+=1
    bad=json.loads(json.dumps(req));bad['payload']['nonce']='modified-nonce-0000'
    demand(denied(lambda:execute_request(bad,worker,pubkey(root),50,set())),'bad signature:'+str(i));checks['tampered_request_rejected']+=1
    demand(denied(lambda:execute_request(req,other,pubkey(root),50,set())),'wrong executor:'+str(i));checks['wrong_executor_rejected']+=1
    demand(denied(lambda:execute_request(req,worker,pubkey(root),101,set())),'expiry:'+str(i));checks['expired_grant_rejected']+=1
    used=set();execute_request(req,worker,pubkey(root),50,used)
    demand(denied(lambda:execute_request(req,worker,pubkey(root),50,used)),'replay:'+str(i));checks['replay_rejected']+=1
    badsrc=src.replace('(pariṇāma Int64)','(pariṇāma Int64) (pariṇāma Int64)')
    demand(denied(lambda:compile_source(badsrc)),'duplicate field:'+str(i));checks['invalid_contract_rejected']+=1

# Human task request benchmarks: explicit ambiguity classifications, NOT measured human usability.
requests=[
 {'utterance':'Count the words in document42','missing':['object_digest','requester_identity','executor_identity','authorization','tokenization_policy']},
 {'utterance':'Summarize this file','missing':['object_identity','summary_criteria','output_format','scope','authorization']},
 {'utterance':'Send the report to the client','missing':['report_identity','client_identity','destination','approval','effect']},
 {'utterance':'Review the code','missing':['code_version','review_criteria','deliverable','authorization']},
 {'utterance':'Add 19 and 23','missing':['requester_identity','executor_identity','authority']},
]
# No natural-language parser in current implementation: conversion is out of scope.
report={
 'version':'0.8.9','checker':'bounded executable enumeration, NOT Lean/Coq',
 'docs_enumerated':len(DOCS),'assertions_executed':sum(checks.values()),
 'assertion_counts':checks,'failures':fail,
 'task_ux_findings':{
   'requests_examined':requests,
   'free_text_compilation_supported':False,
   'clarification_workflow_integrated_with_signed_execution':False,
   'nonprogrammer_can_use_natural_language_directly':False,
   'interpretation':'SCL contracts can reject missing fields; the act of converting ordinary requests into SCL is not solved.'
 },'machine_checked_general_theorem':False,'success':not fail,
}
p=Path('publication/MACHINE_TASK_AUDIT_089.json')
p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'success':not fail,'docs':len(DOCS),'assertions':sum(checks.values()),'failures':fail},indent=2))
if fail:sys.exit(1)
