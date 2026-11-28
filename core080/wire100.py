"""Experimental v1 wire boundary, stdlib only. No claim of agent identity/authentication.

Wire frames carry untrusted model output. They do NOT confer task authority.
"""
import json, hashlib

VERSION='1.0-rc1'
KINDS={'request','clarify','answer','propose','approve','reject','result','error'}
MAX_FRAME_BYTES=65536
class WireError(ValueError): pass

def encode(frame):
    validate(frame)
    return json.dumps(frame,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')

def validate(frame):
    if type(frame) is not dict or set(frame)!={'version','session','sequence','sender','kind','payload'}:
        raise WireError('frame shape')
    if frame['version']!=VERSION: raise WireError('unsupported version')
    if type(frame['sequence']) is not int or not (0<=frame['sequence']<=2**63-1):raise WireError('invalid sequence')
    for key in ('session','sender'):
        val=frame[key]
        if type(val) is not str or not (1<=len(val)<=128) or not all(c.isascii() and (c.isalnum() or c in '_-') for c in val):raise WireError('invalid '+key)
    if frame['kind'] not in KINDS:raise WireError('unknown kind')
    if type(frame['payload']) is not dict:raise WireError('payload must be object')
    try: serialized=json.dumps(frame,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')
    except (ValueError,TypeError,OverflowError) as e:raise WireError('invalid JSON payload') from e
    if len(serialized)>MAX_FRAME_BYTES:raise WireError('frame too large')
    return frame

def decode(raw):
    if type(raw) not in (str,bytes):raise WireError('expected text or bytes')
    if len(raw)>MAX_FRAME_BYTES:raise WireError('frame too large')
    try:
        def unique(pairs):
            d={}
            for k,v in pairs:
                if k in d:raise WireError('duplicate key')
                d[k]=v
            return d
        frame=json.loads(raw,object_pairs_hook=unique,parse_constant=lambda v: (_ for _ in ()).throw(WireError('non-finite value')))
        return validate(frame)
    except (ValueError,UnicodeError,TypeError,RecursionError) as e:raise WireError('invalid frame') from e

class ReceiveSequence:
    def __init__(self):self.last={}
    def accept(self,frame):
        validate(frame)
        key=(frame['session'],frame['sender'])
        if frame['sequence']!=self.last.get(key,-1)+1:raise WireError('out-of-order or replayed frame')
        self.last[key]=frame['sequence']
        return True
