"""SCL v0.5-beta: bounded predicate/role analysis with ambiguity preservation.

The predicate frames and case-licensing rules are *SCL teaching-model rules*,
NOT attributed Aṣṭādhyāyī sūtras. No automatic semantic assignment from case alone.
"""
from dataclasses import dataclass, asdict
from morphology import MorphologyEngine
from morphology.engine import CASES, nfc

class ContextError(ValueError): pass

# A verb frame declares an available semantic role and its admissible vibhaktis.
# This limited set is context-conditioned, not a universal case->karaka mapping.
FRAMES = {
    'paṭhati': {'kartā': ('prathamā',), 'karma': ('dvitīyā',)},
    'gacchati': {'kartā': ('prathamā',), 'apādāna': ('pañcamī',), 'adhikaraṇa': ('saptamī',)},
    'dadāti': {'kartā': ('prathamā',), 'karma': ('dvitīyā',), 'sampradāna': ('caturthī',)},
    'karoti': {'kartā': ('prathamā',), 'karma': ('dvitīyā',), 'karaṇa': ('tṛtīyā',)},
}
GRAMMAR_RULES = {
    'CTX-FRAME-01': {'type':'predicate-frame', 'scope':tuple(FRAMES), 'provenance':'SCL v0.5-beta internal teaching frames', 'sutra_reference': None, 'status':'model_assumption'},
    'CTX-LICENSE-01': {'type':'role-case-licensing','scope':'predicate-specific pairings','provenance':'SCL v0.5-beta explicit license tables', 'sutra_reference':None, 'status':'model_assumption'},
    'CTX-AMBIG-01': {'type':'ambiguity-preservation','scope':'all candidate analyses','provenance':'SCL v0.5-beta interpretation policy', 'sutra_reference':None, 'status':'compiler_policy'},
}

@dataclass(frozen=True)
class Candidate:
    surface: str
    lemma: str
    vibhakti: str
    vacana: str
    predicate: str
    karaka: str
    provenance: tuple
    def as_dict(self):
        d=asdict(self);d['provenance']=list(self.provenance);return d

class ContextEngine:
    def __init__(self, morphology=None): self.morphology=morphology or MorphologyEngine()
    def candidates(self, surface, predicate, role=None):
        surface=nfc(surface);predicate=nfc(predicate)
        if role is not None: role=nfc(role)
        if predicate not in FRAMES: raise ContextError(f'Unknown predicate: {predicate}')
        frame=FRAMES[predicate]
        if role is not None and role not in frame: raise ContextError(f'Role {role} unavailable for {predicate}')
        result=[]
        for analysis in self.morphology.analyze(surface):
            for candidate_role, cases in frame.items():
                if (role is None or role==candidate_role) and analysis.vibhakti in cases:
                    trace=tuple(x['rule_id'] for x in analysis.derivation)+('CTX-FRAME-01','CTX-LICENSE-01','CTX-AMBIG-01')
                    result.append(Candidate(analysis.surface,analysis.lemma,analysis.vibhakti,analysis.vacana,predicate,candidate_role,trace))
        return tuple(result)
    def analyze(self,surface,predicate,role=None):
        return tuple(c.as_dict() for c in self.candidates(surface,predicate,role))
    def registry(self):return {k:dict(v) for k,v in GRAMMAR_RULES.items()}
    def frame(self,predicate):
        predicate=nfc(predicate)
        if predicate not in FRAMES: raise ContextError(f'Unknown predicate: {predicate}')
        return {r:tuple(cases) for r,cases in FRAMES[predicate].items()}
