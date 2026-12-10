"""Opt-in bounded caches and source-replay transport for inherited grammatical reports.
Not a new grammar or an execution certificate. Shared immutable grammar required.
"""
from functools import lru_cache
import json
from rc5.canonical import canonical
from rc5 import morph_transport as old
from grammar.clause_tam_rc4 import analyze_clause
from grammar.causal_roles_rc4 import analyze_cause
from grammar.compound_rc4 import analyze as compound
from grammar.reverse_sandhi_rc4 import analyze as sandhi

@lru_cache(maxsize=1024)
def _encode(key):
    return old.encode(json.loads(key))
@lru_cache(maxsize=1024)
def _decode(wire):
    return canonical(old.decode(wire))
def encode(ir):
    return _encode(canonical(ir))
def decode(wire):
    if type(wire) is not str or len(wire)>200000: raise ValueError('wire limit')
    return json.loads(_decode(wire))
def clear():
    _encode.cache_clear(); _decode.cache_clear()

def report(kind, source, context):
    if type(source) is not str or len(source)>4096 or type(context) is not dict: raise ValueError('source/context')
    if kind=='tam' and not context: return analyze_clause(source)
    if kind=='krt' and not context: return analyze_cause(source)
    if kind=='compound' and set(context)<= {'referent_scope'}: return compound(source,**context)
    if kind=='sandhi' and set(context)=={'vocabulary','keep_whole'}: return sandhi(source,**context)
    raise ValueError('unsupported profile/context')

def pack_report(kind,source,context):
    # Explicit profile and all context transmitted, not a hidden dictionary of examples.
    r=report(kind,source,context)
    return 'R5.2|'+canonical([kind,source,context]),r

def unpack_report(wire):
    if type(wire) is not str or len(wire)>200000 or not wire.startswith('R5.2|'): raise ValueError('wire')
    a=json.loads(wire[5:])
    if type(a) is not list or len(a)!=3 or canonical(a)!=wire[5:]: raise ValueError('noncanonical recipe')
    return report(*a)
