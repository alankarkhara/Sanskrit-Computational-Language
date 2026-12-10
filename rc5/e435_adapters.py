"""Four-arm review adapter boundary. Bounded projection, not a general JSON parser.
No gold labels, hidden answers, execution, or implicit model inference.
"""
import json
from copy import deepcopy
from rc5.e433_certification_intake import ARMS, canonical
from rc5.e430_ambiguity import native, typed_solver
from rc5.e431_source_control import parse
from rc5.e420_productive import ProductiveGraph


def validate_projection(rows):
    if type(rows) is not list or len(rows)>256: raise ValueError('candidate collection')
    normalized=[]
    for row in rows:
        if type(row) is str: row=json.loads(row)
        if type(row) is not list or len(row)!=7: raise ValueError('projection shape')
        for ref in row[:5]:
            if type(ref) is not list or len(ref)!=2 or any(type(v) is not str or not v for v in ref): raise ValueError('identity/version')
        if type(row[5]) is not bool or (row[6] is not None and type(row[6]) is not str): raise ValueError('temporal projection')
        normalized.append(canonical(row))
    if len(set(normalized))!=len(normalized): raise ValueError('duplicate candidates')
    return sorted(normalized)


def run(arm,packet,proposal=None):
    """All arms get the same public packet. Typed JSON requires an external proposal.
    The common projection is only comparable on E4.31's declared two-event domain.
    Native full reviews are retained, not scored as equivalent to a projection.
    """
    if arm not in ARMS or set(packet)!={'id','source','context','question_budget','token_budget'}: raise ValueError('public packet contract')
    x=deepcopy(packet['context'])
    if 'source' in x: raise ValueError('source must not be duplicated in context')
    x['source']=packet['source']
    out=dict(id=packet['id'],status='valid',authorized=False,executed=False,projection=None,review=None,reason=None)
    try:
        q=parse(x['source'])
    except ValueError:
        q=None
    try:
        if arm=='typed_json':
            if proposal is None: return dict(out,status='unavailable',reason='external model proposal required')
            if q is None: return dict(out,status='unavailable',reason='common projection unsupported')
            out['projection']=validate_projection(proposal)
        elif arm=='independent_json_solver':
            if q is None: return dict(out,status='unavailable',reason='independent source parser unsupported')
            out['projection']=validate_projection(typed_solver(x['entities'],q))
        else:
            if arm=='json_shared_scl': x=json.loads(canonical(x))
            out['review']=ProductiveGraph().evaluate(x)
            if q is not None and len(out['review']['candidates']) and all(len(c['events'])==2 for c in out['review']['candidates']):
                out['projection']=validate_projection(native(x))
            else: out['reason']='common projection unavailable; full native review retained'
        return out
    except (ValueError,TypeError,KeyError,IndexError,RecursionError) as exc:
        return dict(out,status='invalid',reason=str(exc))
