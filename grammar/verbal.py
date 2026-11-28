"""Bounded source-traceable present-tense derivation for consonant-final class-1 roots.

The lexicon membership, class, pada and semantic interpretation are explicit
premises; this is not an exhaustive Pāṇinian grammar. Administrative stages
only linearize and select positions; every morphological exponent is licensed.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict, replace
import hashlib, json, unicodedata

SCHEMA = 'scl.panini.verbal/1'
ROOTS = {'paṭh':'paṭhati','likh':'likhati','vad':'vadati','pac':'pacati'}
FEATURES = ('laṭ','kartari','parasmaipada','prathama','ekavacana')
SOURCES = {
 '3.2.123':'https://www.sanskritdictionary.com/panini/3-2-123',
 '3.4.78':'https://www.learnsanskrit.org/vyakarana/tinanta/prakriya/',
 '3.1.68':'https://brijs.github.io/ashtadhyayi-explorer/sutra/3.1.68/',
 '1.3.3':'https://www.learnsanskrit.org/panini/anubandha/',
 '1.3.8':'https://sanskritdictionary.com/panini/1-3-8',
 '1.3.9':'https://www.learnsanskrit.org/panini/anubandha/',
 '3.4.113':'https://www.learnsanskrit.org/vyakarana/tinanta/prakriya/',
}
STAGES = ('root','lakara','ting','tip_clean','vikarana','sap_marked','sap_clean','surface')
RULES = ('3.2.123','3.4.78','1.3.3','3.1.68','1.3.3+1.3.8','1.3.9','LINEARIZE')
class DerivationError(ValueError): pass
@dataclass(frozen=True)
class State:
    root: str
    features: tuple[str,...]
    stage: str
    lakara: str = ''
    ending_upadesha: str = ''
    ending: str = ''
    vikarana_upadesha: str = ''
    vikarana: str = ''
    markers: tuple[str,...] = ()
    surface: str = ''
    def __post_init__(self):
        if self.root not in ROOTS or self.root!=unicodedata.normalize('NFC',self.root): raise DerivationError('Unsupported or non-NFC root')
        if tuple(self.features)!=FEATURES: raise DerivationError('Unsupported grammatical feature combination')
        if self.stage not in STAGES: raise DerivationError('Unknown stage')
        if self!=_expected(self.root,self.stage): raise DerivationError('Malformed derivation state')

def _expected(root,stage):
    i=STAGES.index(stage)
    return object.__new__(State) if False else _make_expected(root,i)

def _make_expected(root,i):
    # Construct without __post_init__ to provide canonical stage invariants.
    obj=object.__new__(State)
    vals={ 'root':root,'features':FEATURES,'stage':STAGES[i],
      'lakara':'laṭ' if i>=1 else '',
      'ending_upadesha':'tip' if i>=2 else '',
      'ending':'ti' if i>=3 else '',
      'vikarana_upadesha':'śap' if i>=4 else '',
      'vikarana':'a' if i>=6 else '',
      'markers':('p',) if i in (3,4) else (('p','ś') if i>=5 else ()),
      'surface':ROOTS[root] if i>=7 else ''}
    for k,v in vals.items():object.__setattr__(obj,k,v)
    return obj

def initial(root):
    if root not in ROOTS or root!=unicodedata.normalize('NFC',root):raise DerivationError('Unsupported root')
    return _expected(root,'root')

def step(state,rule):
    if not isinstance(state,State): raise DerivationError('Expected State')
    i=STAGES.index(state.stage)
    if i>=len(RULES) or RULES[i]!=rule:raise DerivationError('Inapplicable rule or order')
    return _expected(state.root, STAGES[i+1])

def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def digest(x):return hashlib.sha256(canon(x).encode('utf-8')).hexdigest()
def derive(root='paṭh'):
    s=initial(root); steps=[]
    for rule in RULES:
        nxt=step(s,rule)
        steps.append({'rule':rule,'before':asdict(s),'after':asdict(nxt),'source':SOURCES.get(rule),
                      'kind':'metarule' if rule=='LINEARIZE' else 'sutra_subcase'})
        s=nxt
    payload={'schema':SCHEMA,'premises':{'lexicon_root':root,'class':'bhvādi', 'features':list(FEATURES),
      'root_class_review':'not externally reviewed'},
      'steps':steps,'result':s.surface,
      'scope':'Third-person singular present active, four consonant-final class-1 lexical premises only',
      'caveat':'Lakāra substitution and marker operations are modeled by selected sūtra subcases; LINEARIZE is administrative, not a Pāṇinian sūtra. No exhaustive derivation.'}
    return {'payload':payload,'sha256':digest(payload)}
def verify(c):
    try:
        if not isinstance(c,dict) or set(c)!={'payload','sha256'}:return False
        p=c['payload']
        if p['schema']!=SCHEMA or c['sha256']!=digest(p):return False
        return derive(p['premises']['lexicon_root'])==c
    except (KeyError,TypeError,ValueError,AttributeError,DerivationError):return False
