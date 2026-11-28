"""SCL 0.6.9: finite, evidence-based ambiguity gate.

Certifies concrete finite-domain decisions, not general Sanskrit or complete Paninian derivations.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import hashlib, json, unicodedata
from morphology.engine import MorphologyEngine
from grammar.assurance067 import nominal, AdmissionError
from grammar.verbal_059 import derive as verbal_derive, verify as verbal_verify
from grammar.evidence066 import BoundaryState, apply_boundary
from grammar.native068 import certificate as native_certificate

_NOMINAL_ENGINE = MorphologyEngine()

SCHEMA = 'SCL-AmbiguityGate/0.6.9'

def canonical(x): return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def digest(x): return hashlib.sha256(canonical(x).encode('utf-8')).hexdigest()
def nfc(x):
    if type(x) is not str or unicodedata.normalize('NFC',x)!=x: raise AdmissionError('NFC text required')
    return x

def nominal_candidates(surface):
    nfc(surface)
    engine=_NOMINAL_ENGINE
    candidates=[]
    for a in engine.analyze(surface):
        ev=nominal(surface,a.lemma,a.vibhakti,a.vacana)
        candidates.append(asdict(ev))
    return sorted(candidates,key=lambda c:(c['lemma'],c['vibhakti'],c['vacana'],c['liṅga']))

def resolve_nominal(surface, constraints=None, require_unique=True):
    """Predicate constraints are evidence about features, NOT an inferred karaka.
    Unknown keys rejected. Report ambiguity rather than choosing first analysis.
    """
    constraints={} if constraints is None else constraints
    if type(constraints) is not dict or not set(constraints).issubset({'lemma','vibhakti','vacana','liṅga'}):
        raise AdmissionError('unsupported grammatical constraints')
    for k,v in constraints.items(): nfc(v)
    all_candidates=nominal_candidates(surface)
    compatible=[a for a in all_candidates if all(a[k]==v for k,v in constraints.items())]
    if not compatible: status='NO_ANALYSIS'
    elif len(compatible)==1: status='UNIQUE'
    else: status='AMBIGUOUS'
    if require_unique and status!='UNIQUE': raise AdmissionError('unresolved nominal analysis: '+status)
    return {'surface':surface,'constraints':constraints,'candidate_count':len(all_candidates),
      'remaining_count':len(compatible),'status':status,'candidates':compatible,
      'semantic_karaka':'NOT_INFERRED_FROM_VIBHAKTI'}

def resolve_verbal(root,person,number,expected_surface=None):
    nfc(root); nfc(number)
    if type(person) is not int: raise AdmissionError('integer grammatical person required')
    cert=verbal_derive(root,person,number)
    if not verbal_verify(cert): raise AdmissionError('invalid verbal derivation trace')
    result=cert['payload']['result']
    if expected_surface is not None and nfc(expected_surface)!=result: raise AdmissionError('surface differs from generated state')
    steps=cert['payload']['steps']
    if any(s['rule']=='BOUNDARY_A' or (s['rule']!='LINEARIZE' and not s.get('source')) for s in steps):
        raise AdmissionError('unexplained verbal operation')
    return {'surface':result,'root':root,'person':person,'number':number,'derivation_digest':cert['sha256'],
      'rules':[s['rule'] for s in steps], 'classical_assurance':'RESTRICTED; LEXICAL AND INHERITED PREMISES NOT DISCHARGED'}

def verify_sandhi(left,right):
    nfc(left);nfc(right)
    result=apply_boundary(BoundaryState.parse(left,right))
    return {'rule':result['rule'],'output':result['output'],'suppressed':result['suppressed'],
            'input':result['input'],'domain':'supported vowel boundary only'}

def record(source, requests):
    nfc(source)
    if type(requests) is not list: raise AdmissionError('requests must be list')
    base=native_certificate(source)
    claims=[]
    for req in requests:
        if type(req) is not dict or 'kind' not in req: raise AdmissionError('invalid request')
        kind=req['kind']
        if kind=='nominal':
            if not set(req).issubset({'kind','surface','constraints','require_unique'}) or 'surface' not in req: raise AdmissionError('invalid nominal request')
            output=resolve_nominal(req['surface'],req.get('constraints'),req.get('require_unique',True))
        elif kind=='verbal':
            if not {'kind','root','person','number'}<=set(req) or not set(req)<= {'kind','root','person','number','surface'}:raise AdmissionError('invalid verbal request')
            output=resolve_verbal(req['root'],req['person'],req['number'],req.get('surface'))
        elif kind=='sandhi':
            if set(req)!={'kind','left','right'}:raise AdmissionError('invalid sandhi request')
            output=verify_sandhi(req['left'],req['right'])
        else: raise AdmissionError('unsupported request kind')
        claims.append({'request':req,'result':output,'digest':digest(output)})
    payload={'schema':SCHEMA,'source_digest':hashlib.sha256(source.encode()).hexdigest(),
      'native_ir_digest':digest(base),'claims':claims,
      'soundness_boundary':'finite supported states; no full Paninian proof or external expert review'}
    return {'payload':payload,'sha256':digest(payload)}

def verify(source, requests, certificate):
    try: return type(certificate) is dict and certificate==record(source,requests)
    except (ValueError,TypeError,KeyError,AttributeError):return False
