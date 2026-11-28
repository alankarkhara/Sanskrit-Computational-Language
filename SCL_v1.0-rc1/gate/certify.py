"""Fail-closed opt-in release gate for the legacy-compatible interpreter."""
import hashlib
from .trusted import check
from .schemas import validate,hexdigest
from grammar.panini import analyse_sentence,REGISTRY
from scl import compile_source

class GateError(ValueError):pass

def make(source,policy='certified',requests=None):
    if policy!='certified':raise GateError('Gate supports only independent closed-F0-certified rewrites; no fallback')
    requests=[] if requests is None else requests
    if type(requests) is not list:raise GateError('Requests must be a list')
    analyses=[]
    for r in requests:
        if type(r) is not dict or set(r)!={'tokens','predicate'} or type(r['tokens']) is not list or type(r['predicate']) is not str:
            raise GateError('Malformed grammar request')
        try: analyses.append(analyse_sentence(r['tokens'],r['predicate']))
        except Exception as exc: raise GateError(f'Out-of-scope grammar request: {type(exc).__name__}') from exc
    ir=compile_source(source,rewrite_policy=policy)
    cs=ir.get('certificates',[])
    if len(cs)!=ir.get('rewrite_count') or not all(check(c) for c in cs):
        raise GateError('Rewrite lacks independent F0 evidence')
    return {'schema':'scl.gate/1','source_sha256':hashlib.sha256(source.encode()).hexdigest(),
        'ir_sha256':hexdigest(ir),'policy':policy,'certificates':cs,
        'grammar_requests':requests,'grammar_digest':hexdigest({'registry':REGISTRY,'analyses':analyses})}

def verify(source,record):
    if not validate(record):return False
    try:return make(source,record['policy'],record['grammar_requests'])==record
    except (GateError,ValueError,TypeError,KeyError,RecursionError):return False
