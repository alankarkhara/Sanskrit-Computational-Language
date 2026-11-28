"""v0.6.7: checked finite nominal/verbal evidence and interaction certificates.

Confidence: machine replay over finite supported models, NOT external scholarly review.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict
import hashlib,json,unicodedata
from morphology.engine import MorphologyEngine,CASES,NUMBERS
from .verbal_058 import derive as verbal_derive, verify as verbal_verify, ROOTS, CELLS
from .evidence066 import BoundaryState,apply_boundary,EvidenceError
from .native064 import evidence as native_evidence
from scl import compile_source

class AdmissionError(ValueError): pass

def canonical(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(obj):return hashlib.sha256(canonical(obj).encode()).hexdigest()
def nfc(x):
    if not isinstance(x,str) or unicodedata.normalize('NFC',x)!=x:raise AdmissionError('NFC text required')
    return x

@dataclass(frozen=True)
class NominalEvidence:
    surface:str;lemma:str;vibhakti:str;vacana:str;liṅga:str;rule_id:str
    assurance:str='finite paradigm reconstruction; not independently reviewed'

@dataclass(frozen=True)
class VerbalEvidence:
    surface:str;root:str;person:int;number:str;lakara:str;voice:str;pada:str
    derivation_sha256:str;assurance:str='finite replay; not independently reviewed'

def nominal(surface,lemma,case,number):
    for arg in (surface,lemma,case,number):nfc(arg)
    engine=MorphologyEngine()
    matches=[a for a in engine.analyze(surface) if (a.lemma,a.vibhakti,a.vacana)==(lemma,case,number)]
    if len(matches)!=1:raise AdmissionError('nominal analysis unsupported or not established by lexicon')
    match=matches[0]
    reconstructed=engine.generate(lemma,case,number)
    if reconstructed!=match:raise AdmissionError('nominal round-trip mismatch')
    return NominalEvidence(surface,lemma,case,number,match.liṅga,match.derivation[0]['rule_id'])

def verbal(root,person,number,surface):
    nfc(root);nfc(number);nfc(surface)
    if type(person) is not int:raise AdmissionError('person must be integer')
    try:cert=verbal_derive(root,person,number)
    except ValueError as exc:raise AdmissionError(str(exc)) from exc
    if not verbal_verify(cert) or cert['payload']['result']!=surface:raise AdmissionError('verbal evidence mismatch')
    return VerbalEvidence(surface,root,person,number,'laṭ','kartari','parasmaipada',cert['sha256'])

def check_interactions():
    # Independent finite enumeration of both supported sandhi decisions and
    # the exception's suppression of an otherwise applicable yaṇ candidate.
    from .native064 import SAVARNA,YAN
    from .evidence066 import VOWELS
    records=[];count={'6.1.77':0,'6.1.101':0,'unsupported':0}; suppressed=0
    for left in VOWELS:
      for right in VOWELS:
        try:
          rec=apply_boundary(BoundaryState.parse(left,right));rid=rec['rule'];count[rid]+=1
          if rid=='6.1.101' and left in YAN and SAVARNA.get(left)==SAVARNA.get(right):
            if '6.1.77' not in rec['suppressed']:raise AdmissionError('exception failure')
            suppressed+=1
          records.append({'left':left,'right':right,'outcome':'applied','rule':rid,'output':rec['output'],'suppressed':rec['suppressed']})
        except EvidenceError:
          count['unsupported']+=1
          records.append({'left':left,'right':right,'outcome':'unsupported'})
    return {'domain':'13x13 finite vowel boundaries','counts':count,'exception_overlap_count':suppressed,
      'table_sha256':sha(records),'status':'bounded exhaustive interaction check; not a universal confluence proof'}

def certificate(source,requests):
    nfc(source)
    if not isinstance(requests,list):raise AdmissionError('request list required')
    ir=compile_source(source,rewrite_policy='certified')
    native=native_evidence(source)
    nodes=[]
    for req in requests:
      if not isinstance(req,dict):raise AdmissionError('invalid request')
      kind=req.get('kind')
      if kind=='nominal' and set(req)=={'kind','surface','lemma','case','number'}:
        ev=asdict(nominal(req['surface'],req['lemma'],req['case'],req['number']))
      elif kind=='verbal' and set(req)=={'kind','root','person','number','surface'}:
        ev=asdict(verbal(req['root'],req['person'],req['number'],req['surface']))
      elif kind=='sandhi' and set(req)=={'kind','left','right'}:
        ev=apply_boundary(BoundaryState.parse(req['left'],req['right']))
        # Sandhi requests MUST be explicitly present in native AST.
        found=[n for n in native['nodes'] if n['analysis']['input']==ev['input'] and n['analysis']['output']==ev['output']]
        if len(found)!=1:raise AdmissionError('no unique source AST sandhi site')
        ev={'analysis':ev,'ast_path':found[0]['path'],'ast_sha256':found[0]['ast_sha256']}
      else:raise AdmissionError('unsupported request schema')
      # Nominal and verbal are auxiliary claims, not auto-linked to AST nodes.
      nodes.append({'kind':kind,'request':req,'evidence':ev,'binding':'native-ast' if kind=='sandhi' else 'auxiliary-only'})
    payload={'schema':'SCL-Assurance/0.6.7','source_sha256':hashlib.sha256(source.encode()).hexdigest(),
      'compiler_ir_sha256':sha(ir),'native_ir_sha256':sha(native),
      'interactions':check_interactions(),'claims':nodes,'verified_scope':'finite replay only; auxiliary morphology not AST-bound'}
    return {'payload':payload,'sha256':sha(payload)}

def verify(source,requests,cert):
    try:return cert==certificate(source,requests)
    except (ValueError,TypeError,KeyError,AttributeError):return False
