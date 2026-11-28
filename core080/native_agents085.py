"""Native SCL agent source interpreter; closed arithmetic messages only.
Source language, not Python agent API, is public surface.
No agent identity authentication or arbitrary propositions are claimed.
"""
import hashlib
import json
from core080.language import parse, SclError, identifier, checked_int
from core080.agents084 import Channel, ProtocolError, verify_transcript, canonical, sha

class NativeAgentError(SclError): pass

def need(p, reason):
    if not p: raise NativeAgentError(reason)

def tagged(x, tag, arity=None):
    return isinstance(x, tuple) and len(x)>0 and x[0]==tag and (arity is None or len(x)==arity)

def field(x, tag):
    need(tagged(x,tag,2), 'expected ('+tag+' value)')
    need(isinstance(x[1],str) and x[1] != '', 'empty '+tag)
    return x[1]

def numeric(x):
    need(isinstance(x,str) and (x.isascii() and (x.isdecimal() or (x.startswith('-') and x[1:].isdecimal()))), 'expected integer literal')
    return checked_int(int(x))

def proposition(node):
    need(tagged(node,'pratijñā',2),'expected claim proposition')
    p=node[1]
    need(tagged(p,'samāna',3),'expected (samāna operation expected)')
    op=p[1]
    need(isinstance(op,tuple) and len(op)==3, 'expected arithmetic operation')
    ops={'yoga':'add','vyavakalana':'subtract','guṇana':'multiply','sama':'equal'}
    need(op[0] in ops, 'unsupported operator')
    lhs,rhs=numeric(op[1]),numeric(op[2])
    if op[0]=='sama':
        need(p[2] in ('satya','asatya'),'expected boolean')
        expected=p[2]=='satya'
    else: expected=numeric(p[2])
    return {'operator':ops[op[0]],'lhs':lhs,'rhs':rhs,'expected':expected}

def decode_events(source):
    tree=parse(source)
    need(tagged(tree,'saṃvāda'),'expected (saṃvāda ...)')
    need(len(tree)>=3,'declare two agents')
    agents=[]; events=[]; in_events=False
    for node in tree[1:]:
        if tagged(node,'abhikartṛ',2):
            need(not in_events,'agent declaration after message')
            name=field(node,'abhikartṛ');need(identifier(name),'invalid agent identifier')
            need(name not in agents,'duplicate agent')
            agents.append(name)
        else:
            in_events=True
            need(isinstance(node,tuple) and len(node)>0,'invalid message')
            kind=node[0]
            if kind=='prastāva':
                need(len(node)==5,'proposal arity')
                sender=field(node[1],'kartṛ');recipient=field(node[2],'pratigrahītṛ');cid=field(node[3],'viṣaya')
                claim=proposition(node[4]); events.append((sender,recipient,'propose',cid,claim))
            elif kind in ('pratipraśna','svīkāra','asvīkāra'):
                need(len(node)==4,'response arity')
                sender=field(node[1],'kartṛ');recipient=field(node[2],'pratigrahītṛ');cid=field(node[3],'viṣaya')
                events.append((sender,recipient,{'pratipraśna':'challenge','svīkāra':'accept','asvīkāra':'reject'}[kind],cid,None))
            else: raise NativeAgentError('unknown agent operation '+str(kind))
    need(len(agents)==2,'exactly two unique agents required')
    return tuple(agents), events

def compile_dialogue(source):
    agents, events=decode_events(source)
    ch=Channel(*agents)
    for sender,recipient,kind,cid,claim in events:
        need(sender in agents and recipient in agents and sender!=recipient,'invalid routing')
        need(cid.isascii() and cid.isalnum(),'invalid claim identifier')
        try:
            packet=ch.make(sender,kind,cid,claim)
            need(packet['recipient']==recipient,'incorrect recipient')
            ch.append(packet)
        except ProtocolError as ex: raise NativeAgentError(str(ex)) from ex
    return {'schema':'scl-native-agents-085','agents':list(agents),'messages':ch.log,
            'decisions':dict(ch.decisions),'transcript_sha256':sha(ch.log)}

def verify_dialogue(source,certificate):
    try:
        expected=compile_dialogue(source)
        return type(certificate)==dict and expected==certificate and verify_transcript(certificate['messages'],tuple(expected['agents']))
    except (NativeAgentError,ProtocolError,SclError,KeyError,ValueError,TypeError): return False
