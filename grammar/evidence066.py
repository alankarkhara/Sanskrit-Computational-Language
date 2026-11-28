"""SCL 0.6.6: authenticated finite evidence and bounded rule application.

No caller may assert derived grammatical categories; unavailable context fails closed.
The classifies/rewrites in this file are *subcases*, not whole sutras.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import unicodedata, hashlib, json
from .coverage065 import coverage, UnsupportedPremise
from .native064 import derive as native_sandhi, evidence as native_evidence
from .foundations import pratyahara

VOWELS=('a','ā','i','ī','u','ū','ṛ','ṝ','ḷ','e','ai','o','au')
CONSONANTS=('kh','gh','ch','jh','ṭh','ḍh','th','dh','ph','bh','k','g','ṅ','c','j','ñ','ṭ','ḍ','ṇ','t','d','n','p','b','m','y','r','l','v','ś','ṣ','s','h')
TOKENS=tuple(sorted(set(VOWELS+CONSONANTS+('ḥ','ṃ')),key=lambda s:(-len(s),s)))
class EvidenceError(ValueError):pass

def tokenize(s):
    if not isinstance(s,str) or not s or unicodedata.normalize('NFC',s)!=s:raise EvidenceError('non-NFC or empty phoneme string')
    out=[]; i=0
    while i<len(s):
        token=next((v for v in TOKENS if s.startswith(v,i)),None)
        if token is None:raise EvidenceError('unrecognized phoneme at '+str(i))
        out.append(token);i+=len(token)
    return tuple(out)

@dataclass(frozen=True)
class PhonologicalState:
    sounds: tuple[str,...]
    @classmethod
    def parse(cls,s):return cls(tokenize(s))
    def __post_init__(self):
        if not self.sounds or any(v not in TOKENS for v in self.sounds):raise EvidenceError('invalid phonological state')
    @property
    def text(self):return ''.join(self.sounds)

@dataclass(frozen=True)
class BoundaryState:
    left: PhonologicalState
    right: PhonologicalState
    @classmethod
    def parse(cls,left,right):return cls(PhonologicalState.parse(left),PhonologicalState.parse(right))

@dataclass(frozen=True)
class AffixState:
    upadesha: str
    grammatical_category: str
    def __post_init__(self):
        if (self.upadesha,self.grammatical_category)!=('tip','tiṅ'):raise EvidenceError('only attested tiP affix is authenticated')

# 36 original entries are retained, but only these accept *derived* evidence.
DERIVED={'1.1.1','1.1.2','1.1.3','1.1.7','1.1.21'}

def infer(sutra,state):
    rule=next((r for r in coverage() if r['id']==sutra),None)
    if rule is None:raise EvidenceError('unknown rule')
    if sutra not in DERIVED:raise EvidenceError('requires syntactic, lexical or contextual proof not yet supported')
    if not isinstance(state,PhonologicalState):raise EvidenceError('phonological state required')
    seq=state.sounds
    if sutra=='1.1.1': ok=len(seq)==1 and seq[0] in ('ā','ai','au')
    elif sutra=='1.1.2':ok=len(seq)==1 and seq[0] in ('a','e','o')
    elif sutra=='1.1.3':ok=len(seq)==1 and seq[0] in pratyahara('ik')
    elif sutra=='1.1.7':ok=any(x in CONSONANTS and y in CONSONANTS for x,y in zip(seq,seq[1:]))
    elif sutra=='1.1.21':ok=len(seq)==1
    return {'sutra':sutra,'applicable':ok,'input':state.text,'state_sort':'PhonemeSequence',
            'derived_evidence':list(seq),'evidence_policy':'computed-from-validated-state',
            'source':rule['source'],'scope':'bounded subcase; not complete sutra'}

def apply_boundary(state):
    if not isinstance(state,BoundaryState):raise EvidenceError('BoundaryState required')
    left,right=state.left.text,state.right.text
    try: result=native_sandhi(left,right)
    except ValueError as exc:raise EvidenceError(str(exc)) from exc
    out=PhonologicalState.parse(result['output'])
    # Restricted rule selection: source-bound exception from native engine.
    return {'input':[left,right],'output':out.text,'rule':result['rule'],
            'suppressed':result['apavāda_suppresses'], 'rule_source':result['source'],
            'before_sort':'BoundaryState','after_sort':'PhonologicalState',
            'inherited_environment':result['inherited_environment'],
            'assurance':'replayed finite classical sandhi subcase'}

def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()

def certificate(source,requests):
    if not isinstance(requests,list):raise EvidenceError('requests must be a list')
    from scl import compile_source
    source=unicodedata.normalize('NFC',source)
    compiled=compile_source(source,rewrite_policy='certified')
    native=native_evidence(source)
    # Input-specific bridge; refuse records not present as literal native calls.
    available=[n['analysis'] for n in native['nodes']]
    results=[]
    for request in requests:
        if not isinstance(request,dict) or set(request)!={'left','right'}:raise EvidenceError('invalid request')
        state=BoundaryState.parse(request['left'],request['right'])
        analysis=apply_boundary(state)
        if not any(a['input']==analysis['input'] and a['output']==analysis['output'] and a['rule']==analysis['rule'] for a in available):
            raise EvidenceError('requested grammar evidence does not correspond to native source AST')
        matching=[n for n in native['nodes'] if n['analysis']['input']==analysis['input'] and n['analysis']['rule']==analysis['rule']]
        results.append({'ast_path':matching[0]['path'],'ast_sha256':matching[0]['ast_sha256'],'derivation':analysis})
    payload={'schema':'scl.grammar.evidence/0.6.6','source_sha256':hashlib.sha256(source.encode()).hexdigest(),
      'compiler_ir_sha256':digest(compiled),'native_ir_sha256':digest(native),
      'registry_sha256':digest(coverage()),'derivations':results,
      'status':'bounded and replay-checkable; external linguistic review pending'}
    return {'payload':payload,'sha256':digest(payload)}

def verify(source,requests,cert):
    try:return cert==certificate(source,requests)
    except (ValueError,TypeError,KeyError,AttributeError):return False

def audit_interactions():
    # Evaluate all supported boundary vowel pairs, including ambiguous/exceptional cases.
    classifications={'6.1.77':0,'6.1.101':0,'unsupported':0};overlap=[]
    for a in VOWELS:
        for b in VOWELS:
            try:
                result=apply_boundary(BoundaryState.parse(a,b))
                classifications[result['rule']]+=1
                if result['suppressed']:overlap.append([a,b,result['rule'],result['suppressed']])
            except EvidenceError:classifications['unsupported']+=1
    return {'pairs':len(VOWELS)**2,'selection_counts':classifications,
            'exception_overlap_examples':overlap,'claim':'finite boundary inventory only; not general confluence'}
