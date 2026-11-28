"""Typed, bounded derivation states and trusted-by-replay transition checker.

This is not a full Sanskrit verb derivation. The supplied tiP affix is an
input assumption, not selected by a Pāṇinian rule. Supports only paṭh + tiP.
"""
from __future__ import annotations
from dataclasses import dataclass, replace, asdict
from typing import Literal
import hashlib, json, unicodedata
from .foundations import it_marker, GrammarScopeError

SCHEMA = 'scl.panini.typed_derivation/1'
Rule = Literal['input','1.3.3','1.3.9','SCL.AFFIX_ATTACH']

class StateError(ValueError): pass

@dataclass(frozen=True)
class DerivationState:
    dhatu: str
    pratyaya: str
    features: tuple[str, ...]
    phase: Literal['upadesha','marked','cleared','surface']
    it_markers: tuple[str,...] = ()
    ending: str = ''
    surface: str = ''
    visibility: Literal['normal'] = 'normal'

    def __post_init__(self):
        if self.dhatu != unicodedata.normalize('NFC',self.dhatu) or self.pratyaya != unicodedata.normalize('NFC',self.pratyaya):
            raise StateError('Inputs must be Unicode NFC')
        if self.dhatu != 'paṭh' or self.pratyaya != 'tip':
            raise StateError('Only paṭh + tiP supported; no invented general derivation')
        if self.features != ('laṭ','parasmaipada','prathama','ekavacana'):
            raise StateError('Only explicit present-active-third-singular feature set supported')
        if self.visibility != 'normal': raise StateError('Unsupported rule visibility')
        expected = {
            'upadesha':((),'', ''),
            'marked':(('p',),'',''),
            'cleared':(('p',),'ti',''),
            'surface':(('p',),'ti','paṭhati'),
        }[self.phase]
        if (self.it_markers,self.ending,self.surface)!=expected:
            raise StateError('State invariants violated')

def initial(dhatu='paṭh',pratyaya='tip',features=('laṭ','parasmaipada','prathama','ekavacana')):
    return DerivationState(unicodedata.normalize('NFC',dhatu),unicodedata.normalize('NFC',pratyaya),tuple(features),'upadesha')

def transition(state: DerivationState, rule: str) -> DerivationState:
    if state.phase=='upadesha' and rule=='1.3.3':
        marker=it_marker(state.pratyaya,'affix')['it']
        return replace(state,phase='marked',it_markers=(marker,))
    if state.phase=='marked' and rule=='1.3.9':
        residual=it_marker(state.pratyaya,'affix')['residual']
        return replace(state,phase='cleared',ending=residual)
    if state.phase=='cleared' and rule=='SCL.AFFIX_ATTACH':
        # Engine-local concatenation; not an assertion of complete Pāṇinian derivation.
        return replace(state,phase='surface',surface=state.dhatu+'a'+state.ending)
    raise StateError('Rule is not applicable in this state: '+rule)

def canonical(obj):return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(obj):return hashlib.sha256(canonical(obj).encode('utf8')).hexdigest()
def state_dict(state):return asdict(state)

def derive(dhatu='paṭh',pratyaya='tip'):
    state=initial(dhatu,pratyaya); first=state_dict(state); steps=[]
    for rule in ('1.3.3','1.3.9','SCL.AFFIX_ATTACH'):
        nxt=transition(state,rule)
        steps.append({'rule':rule,'before':state_dict(state),'after':state_dict(nxt)})
        state=nxt
    payload={'schema':SCHEMA,'initial':first,'steps':steps,'result':state.surface,
      'disclaimer':'tiP is supplied by caller; an a segment is locally supplied; no full laṭ derivation certified'}
    return {'payload':payload,'sha256':digest(payload)}

def verify(cert):
    try:
        if not isinstance(cert,dict) or set(cert)!={'payload','sha256'}:return False
        p=cert['payload']
        if p['schema']!=SCHEMA or digest(p)!=cert['sha256']:return False
        start=p['initial']
        regenerated=derive(start['dhatu'],start['pratyaya'])
        return regenerated==cert
    except (TypeError,ValueError,KeyError,AttributeError,GrammarScopeError,StateError):return False
