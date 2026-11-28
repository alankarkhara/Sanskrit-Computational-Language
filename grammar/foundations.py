"""Bounded Paninian metagrammar; explicit phoneme tokens and marker identity.

Not a general Aṣṭādhyāyī inference engine. Phonemic long-vowel class expansion
is explicitly separate from the short-vowel Māheśvara inventory.
"""
from __future__ import annotations
from dataclasses import dataclass
import hashlib, json, unicodedata

class GrammarScopeError(ValueError): pass

# Phoneme tokens, then distinctive markers. The repeated Ṇ is disambiguated
# by row number; Roman display alone is insufficient to specify a marker.
SHIVA = [
 (('a','i','u'),'ṇ'), (('ṛ','ḷ'),'k'), (('e','o'),'ṅ'),
 (('ai','au'),'c'), (('h','y','v','r'),'ṭ'), (('l',),'ṇ'),
 (('ñ','m','ṅ','ṇ','n'),'m'), (('jh','bh'),'ñ'),
 (('gh','ḍh','dh'),'ṣ'), (('j','b','g','ḍ','d'),'ś'),
 (('kh','ph','ch','ṭh','th','c','ṭ','t'),'v'),
 (('k','p'),'y'), (('ś','ṣ','s'),'r'), (('h',),'l')
]

# Known pratyāhāra endpoint, including which repeated marker is intended.
ENDPOINT = {'ac':('a',4,'c'),'ik':('i',2,'k'), 'yaṇ':('y',6,'ṇ'),
            'hal':('h',14,'l'),'aṇ':('a',1,'ṇ')}

def pratyahara(name: str) -> tuple[str,...]:
    if name not in ENDPOINT: raise GrammarScopeError('Unsupported pratyāhāra: '+name)
    start,end_row,end_marker=ENDPOINT[name]
    if SHIVA[end_row-1][1]!=end_marker: raise GrammarScopeError('Inconsistent marker')
    flattened=[]; started=False
    for row,(letters,marker) in enumerate(SHIVA,1):
        for letter in letters:
            if not started and letter==start: started=True
            if started: flattened.append(letter)
        if started and row==end_row: return tuple(flattened)
    raise GrammarScopeError('Unreachable class end')

def it_marker(upadesha: str, category: str) -> dict:
    """Only explicitly supplied upadeśa, final consonant 1.3.3/1.3.9.
    A known exception (nominal/verbal ending dental/s/m) is rejected, not guessed.
    """
    upadesha=unicodedata.normalize('NFC',upadesha)
    if category not in ('root','affix','augment') or not upadesha:
        raise GrammarScopeError('Upadeśa and category required')
    if (upadesha,category) != ('tip','affix'):
        raise GrammarScopeError('Only attested tiP upadeśa supported in this release')
    # This is an IAST orthographic implementation; aspiration is a digraph.
    consonants=('kh','gh','ch','jh','ṭh','ḍh','th','dh','ph','bh','k','g','ṅ','c','j','ñ','ṭ','ḍ','ṇ','t','d','n','p','b','m','y','r','l','v','ś','ṣ','s','h')
    matches=[c for c in consonants if upadesha.endswith(c)]
    if not matches: raise GrammarScopeError('Final hal not present: unsupported upadeśa')
    final=max(matches,key=len)
    if category=='affix' and final in ('t','n','s','m'):
        raise GrammarScopeError('1.3.4 exception requires explicit affix context')
    residual=upadesha[:-len(final)]
    if not residual: raise GrammarScopeError('Empty residual unsupported')
    return {'upadesha':upadesha,'category':category,'it':final,'residual':residual,
            'steps':[{'sutra':'1.3.3','operation':'assign_it','segment':final},
                     {'sutra':'1.3.9','operation':'lopa','segment':final}],
            'status':'bounded_final_hal_only'}

@dataclass(frozen=True)
class Rule:
    id: str
    scope: str
    condition: str
    replacement: str
    precedence: int
    exception_of: str|None = None
    invisible_to: tuple[str,...] = ()

def select_rule(rules: list[Rule], applicable: set[str], scope: str, visible_to: str='default') -> Rule:
    """Fail-closed local rule policy, not universal vipratiṣedha/asiddhatva."""
    available=[r for r in rules if r.id in applicable and r.scope==scope and visible_to not in r.invisible_to]
    if not available: raise GrammarScopeError('No licensed rule')
    keys={r.id for r in available}
    for r in available:
        if r.exception_of is not None and r.exception_of not in {x.id for x in rules}:
            raise GrammarScopeError('Exception target missing')
    superseded={r.exception_of for r in available if r.exception_of in keys}
    viable=[r for r in available if r.id not in superseded]
    maximum=max(r.precedence for r in viable)
    best=[r for r in viable if r.precedence==maximum]
    if len({r.replacement for r in best})>1: raise GrammarScopeError('Equal priority incompatible outputs')
    return sorted(best,key=lambda r:r.id)[0]

def local_chain(operations: list[tuple[str,str]], initial: str) -> dict:
    """Replayable deterministic string-transformation chain with explicit inputs."""
    if not isinstance(initial,str) or not initial: raise GrammarScopeError('Missing input')
    state=unicodedata.normalize('NFC',initial); trace=[]
    for i,(rule,result) in enumerate(operations):
        if not rule or not isinstance(result,str) or not result:
            raise GrammarScopeError('Invalid transition')
        result=unicodedata.normalize('NFC',result)
        trace.append({'index':i,'rule':rule,'before':state,'after':result})
        state=result
    return {'initial':initial,'final':state,'trace':trace,
            'validation':'structural continuity only; linguistic validity requires rule-specific checker'}

# Selected operations from 6.1.87 and 6.1.88. Limited to external
# sandhi, and explicit exclusions apply; not a general sūtra interpreter.
GUNA = {'i':'e','ī':'e','u':'o','ū':'o','ṛ':'ar','ṝ':'ar'}
VRDDHI = {'e':'ai','o':'au','ai':'ai','au':'au'}

def sandhi_extended(left: str, right: str) -> dict:
    """Preserves old engine semantics, adding *disjoint* 6.1.87/88 subcases."""
    from .derivation import derive, DerivationError, _last_vowel, _first_vowel
    try: return derive(left,right)['payload']
    except DerivationError as exc:
        if 'No supported rule applicable' not in str(exc) and 'Unsupported boundary' not in str(exc): raise
    left=unicodedata.normalize('NFC',left);right=unicodedata.normalize('NFC',right)
    if not left or not right or not left.isalpha() or not right.isalpha():
        raise GrammarScopeError('Unsupported input')
    a=_last_vowel(left);b=_first_vowel(right)
    if a not in ('a','ā') or b is None: raise GrammarScopeError('No licensed extended rule')
    if b in VRDDHI:
        rid='6.1.88'; sub=VRDDHI[b]; selection='bounded_specific_override_of_6.1.87'
    elif b in GUNA:
        rid='6.1.87'; sub=GUNA[b]; selection='bounded_guṇa'
    else: raise GrammarScopeError('No licensed extended rule')
    out=left[:-len(a)]+sub+right[len(b):]
    return {'input':{'left':left,'right':right},'output':out,
            'trace':[{'index':0,'before':left+' + '+right,'after':out,'sutra':rid,
                      'substitution':sub,'selection':selection,
                      'status':'bounded_sandhi_subcase'}],
            'warning':'Not a complete Pāṇinian derivation or unrestricted sandhi engine'}
