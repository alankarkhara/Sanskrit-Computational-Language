"""Deterministic, fail-closed nonprogrammer request interface for an SCL 0.8.9 document task.
It deliberately DOES NOT pretend to be a general natural-language interpreter or execute external actions.
"""
import hashlib,re
from core080.grounded089 import compile_source

class ClarificationRequired(ValueError): pass

def draft(request, objects):
    if not isinstance(request,str) or not isinstance(objects,dict):
        raise TypeError('request and object registry required')
    normalized=' '.join(request.lower().strip().split())
    # Narrow, published grammar: any other wording is NOT silently reinterpreted.
    match=re.fullmatch(r'(?:count (?:the )?(?:words|tokens) in|how many (?:words|tokens) (?:are )?in) ([a-zA-Z][a-zA-Z0-9_-]*)[?.]?',normalized)
    if not match: raise ClarificationRequired('Unsupported or ambiguous action. Choose: Count whitespace-separated tokens in <document-id>.')
    ident=match.group(1)
    if ident not in objects: raise ClarificationRequired('Document identifier is not registered: '+ident)
    blob=objects[ident]
    if not isinstance(blob,bytes): raise TypeError('Registered documents must contain bytes')
    if len(blob)>65536: raise ClarificationRequired('Document exceeds the 65536-byte limit')
    try: blob.decode('utf-8','strict')
    except UnicodeDecodeError: raise ClarificationRequired('Document is not valid UTF-8')
    # "words" is ambiguous and cannot be equated with lexical words automatically.
    if re.search(r'\bwords\b', normalized):
        raise ClarificationRequired('What does words mean? This version supports Unicode-whitespace-delimited tokens only. Please explicitly request tokens.')
    dig=hashlib.sha256(blob).hexdigest()
    source=f"""(kārya_pramāṇa
  (vastu (id {ident}) (prakāra UTF8Document) (sha256 {dig}))
  (ādeśa (id task1) (kartṛ User) (pratigrahītṛ AgentB)
    (kriyā gaṇaya_śabdān) (lakṣya {ident})
    (pariṇāma Int64) (prabhāva śuddha) (anumati antarika)))"""
    contract=compile_source(source)
    return {'status':'needs_approval','preview':{'action':'Count Unicode-whitespace-delimited tokens','document_id':ident,'sha256':dig,'read_only':True,'external_actions':False,'output':'Int64 count'},'scl_source':source,'contract':contract}

def confirm(draft_contract, approval):
    if approval is not True: raise ClarificationRequired('Explicit approval required; no action performed')
    if draft_contract.get('status')!='needs_approval':raise ValueError('Not a valid draft')
    # A local pure operation only. Do not present as an authorized network task.
    return {'status':'approved_contract','contract':compile_source(draft_contract['scl_source'])}
