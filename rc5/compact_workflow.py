"""Versioned compact workflow transport. Structural codec, not approval or execution.
Both codecs use the same fixed key codebook and canonical object ordering.
The native codec omits quotes around known keys and identifier-valued strings;
JSON uses the same key codes and may use the same identifier dictionary in future.
"""
import json,re
from rc5.canonical import canonical
from core080.paragraph_rc4 import SCHEMA, review

KEYS=tuple('schema task steps scopes id targets set parent carry actor verb object recipient at schedule window deadline guard after needs override retry compensate except clause command_clause expected_effect exclusive_focus choose local zone calendar_days clock offset_s anchor event step start end fact is completed_step all any not type quantifier count ids policy same_as group group_from subset completed_from kind value unit op threshold tolerance recurrence every_s every_days pick options max_attempts delay_seconds if_failed undo scope fields'.split())
ALPHABET='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
CODES={k:ALPHABET[i] if i<len(ALPHABET) else 'x'+str(i) for i,k in enumerate(KEYS)}
REVERSE={v:k for k,v in CODES.items()}
PREFIX='W5.1|'
# Native bare strings only when not confused with JSON primitives or numbers.
BARE=re.compile(r'[A-Za-z_][A-Za-z_0-9]*\Z')
RESERVED={'true','false','null'}
MAX_WIRE=200000

def _map(value, reverse=False, depth=0):
    if depth>32: raise ValueError('nesting limit')
    mapping=REVERSE if reverse else CODES
    if type(value) is dict:
        if any(k not in mapping for k in value): raise ValueError('unknown workflow field')
        return {mapping[k]:_map(v,reverse,depth+1) for k,v in value.items()}
    if type(value) is list: return [_map(v,reverse,depth+1) for v in value]
    if type(value) in (str,int,bool) or value is None: return value
    raise ValueError('unsupported scalar')

def _validate(ir):
    if type(ir) is not dict or set(ir)!={'schema','task','steps','scopes'} or ir['schema']!=SCHEMA or type(ir['task']) is not str or type(ir['steps']) is not list or not ir['steps'] or type(ir['scopes']) is not list:
        raise ValueError('unsupported workflow envelope')
    # Field shape and semantic admissibility remain the inherited reviewer's job.
    return ir

def _unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate field')
        d[k]=v
    return d

def _native(x):
    if type(x) is dict:return '{'+','.join(k+':'+_native(v) for k,v in sorted(x.items()))+'}'
    if type(x) is list:return '['+','.join(map(_native,x))+']'
    if type(x) is str and BARE.fullmatch(x) and x not in RESERVED:return x
    return canonical(x)

def encode(ir, fmt='native'):
    compact=_map(_validate(ir))
    if fmt=='native': wire=PREFIX+_native(compact)
    elif fmt=='json':wire=canonical(['W5.1',compact])
    else:raise ValueError('unknown transport')
    if len(wire)>MAX_WIRE:raise ValueError('wire limit')
    return wire

# Lexically transcode bare identifiers without touching quoted JSON strings.
TOKEN=re.compile(r'"(?:[^"\\]|\\.)*"|[A-Za-z_][A-Za-z_0-9]*|-?(?:0|[1-9][0-9]*)|[{}\[\]:,]')
def decode(wire,fmt='native'):
    if type(wire) is not str or len(wire)>MAX_WIRE:raise ValueError('wire limit')
    if fmt=='native':
        if not wire.startswith(PREFIX):raise ValueError('unknown version')
        s=wire[len(PREFIX):];pos=0;tokens=[];depth=0
        for m in TOKEN.finditer(s):
            if m.start()!=pos:raise ValueError('invalid native token')
            pos=m.end();t=m.group();depth+=(t in ('{','['))-(t in ('}',']'))
            if not 0<=depth<=34:raise ValueError('nesting limit')
            if BARE.fullmatch(t) and t not in RESERVED:t=json.dumps(t)
            tokens.append(t)
        if pos!=len(s) or depth:raise ValueError('invalid native syntax')
        compact=json.loads(''.join(tokens),object_pairs_hook=_unique)
    elif fmt=='json':
        try:data=json.loads(wire,object_pairs_hook=_unique)
        except RecursionError as e:raise ValueError('nesting limit') from e
        if type(data) is not list or len(data)!=2 or data[0]!='W5.1':raise ValueError('unknown version')
        compact=data[1]
    else:raise ValueError('unknown transport')
    ir=_validate(_map(compact,True))
    if encode(ir,fmt)!=wire:raise ValueError('noncanonical wire')
    return ir

def review_wire(wire,snapshot,fmt='native',answers=None):
    """Same semantic validator for both encodings, no effects."""
    try:return {'status':'review','report':review(decode(wire,fmt),snapshot,answers),'authorized':False,'executed':False}
    except (ValueError,TypeError,KeyError,IndexError) as e:return {'status':'hold','reason':str(e),'authorized':False,'executed':False}
