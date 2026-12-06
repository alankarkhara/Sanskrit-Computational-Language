"""Source-bound executable certificate chain; not a formal proof of compiler correctness."""
import hashlib
from .sorted_execution import sandhi_model, serialize, digest, Term
from .panini import REGISTRY

def _sha(t):return hashlib.sha256(t.encode('utf8')).hexdigest()

def produce(source,compiler,example=('i','i')):
    model=sandhi_model()
    src=Term('junction',(Term(example[0]),Term(example[1])))
    choices=model.transitions(src)
    if len(choices)!=1:raise ValueError('ambiguous/unsupported grammatical derivation')
    rule,path,out=choices[0]
    report=model.critical_pairs()
    if report['status']!='exhaustive-finite-domains' or any(p['status']!='joinable' for p in report['pairs']):
        raise ValueError('unresolved critical-pair obligations')
    ir=compiler(source)
    payload={'schema':'scl.grammar.compiler-chain/0.6.3', 'source_sha256':_sha(source),
             'ir_sha256':digest(ir),'grammar_registry_sha256':digest(REGISTRY),
             'example':list(example),'start':serialize(src),'end':serialize(out),
             'rule':rule,'position':list(path),
             'critical_pair_status':report['status'],'critical_pairs':len(report['pairs']),
             'assurance':'recompute full compiler and restricted finite-domain grammatical checker'}
    return {'payload':payload,'sha256':digest(payload)}

def verify(source,compiler,certificate):
    try:
        p=certificate['payload']
        if p['schema']!='scl.grammar.compiler-chain/0.6.3':return False
        if certificate['sha256']!=digest(p):return False
        fresh=produce(source,compiler,tuple(p['example']))
        return fresh==certificate
    except (ValueError,KeyError,TypeError,AttributeError,RecursionError):return False
