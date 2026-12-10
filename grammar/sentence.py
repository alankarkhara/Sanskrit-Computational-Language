"""Finite, explicit sentence grammar; NOT a general Aṣṭādhyāyī implementation.

Nominative kartā plus accusative karma (where licensed); active present indicative,
third-person parasmaipada forms only. Distinct morphology and semantic-role evidence.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from itertools import product
from morphology import MorphologyEngine
from morphology.engine import nfc
from grammar.panini import digest

class SentenceError(ValueError): pass

# Attested surface forms; do not infer that a bare concatenation of root+ending works.
VERBS = {
    'paṭhati': ('paṭh', 'paṭhati', 'ekavacana', ('kartā','karma')),
    'paṭhataḥ': ('paṭh', 'paṭhati', 'dvivacana', ('kartā','karma')),
    'paṭhanti': ('paṭh', 'paṭhati', 'bahuvacana', ('kartā','karma')),
    'gacchati': ('gam', 'gacchati', 'ekavacana', ('kartā',)),
    'gacchataḥ': ('gam', 'gacchati', 'dvivacana', ('kartā',)),
    'gacchanti': ('gam', 'gacchati', 'bahuvacana', ('kartā',)),
    'dadāti': ('dā', 'dadāti', 'ekavacana', ('kartā','karma','sampradāna')),
    'dadātaḥ': ('dā', 'dadāti', 'dvivacana', ('kartā','karma','sampradāna')),
    'dadati': ('dā', 'dadāti', 'bahuvacana', ('kartā','karma','sampradāna')),
}
# Restricted licensing is a local SCL policy; sūtra citations supply conceptual provenance.
CASE_ROLE = {'prathamā':'kartā','dvitīyā':'karma','caturthī':'sampradāna'}
ROLE_SUTRA = {'kartā':'1.4.54','karma':'1.4.49','sampradāna':'1.4.32'}
SOURCES = {
    '3.4.78':'https://ashtadhyayi.com/sutraani/3/4/78',
    '1.4.108':'https://www.sanskritlibrary.org/grammatical/data/A.1.4.108.html',
    '1.4.54':'https://learnsanskrit.org/vyakarana/subanta/karaka/',
    '1.4.49':'https://learnsanskrit.org/vyakarana/subanta/karaka/',
    '1.4.32':'https://www.bodharesearch.in/library/sections/ashtadhyayi/1.4.32',
}

def parse_sentence(text: str, *, max_analyses=128, morphology=None):
    """Return every licensed role assignment; never select one by token order.

    Syntax: space-separated inflected nominal tokens followed by exactly one verb.
    Accepted sentences must contain an overt nominative kartā matching verb number.
    No sandhi segmentation, pronouns, compound verbs, passive, or omitted subjects.
    """
    if type(max_analyses) is not int or max_analyses < 1: raise SentenceError('Invalid analysis limit')
    words = nfc(text).strip().split()
    if len(words) < 2: raise SentenceError('Expected nominal(s) and final finite verb')
    verb = words[-1]
    if verb not in VERBS: raise SentenceError(f'Unsupported finite verb: {verb}')
    if any(w in VERBS for w in words[:-1]):raise SentenceError('Multiple finite verbs unsupported')
    dhatu, predicate, number, frame = VERBS[verb]
    morph = MorphologyEngine() if morphology is None else morphology
    selections=[]
    for position, word in enumerate(words[:-1]):
        choices=[]
        for a in morph.analyze(word):
            role=CASE_ROLE.get(a.vibhakti)
            if role not in frame:continue
            if role=='kartā' and a.vacana!=number:continue
            choices.append({'position':position,'surface':word,'lemma':a.lemma,
                'liṅga':a.liṅga,'vibhakti':a.vibhakti,'vacana':a.vacana,
                'role':role,'morphology_trace':[d['rule_id'] for d in a.derivation],
                'role_definition_sutra':ROLE_SUTRA[role],
                'licensing':'SCL-local-active-present-policy'})
        if not choices:raise SentenceError(f'No licensed reading for token {position}: {word}')
        selections.append(choices)
    results=[]
    for combination in product(*selections):
        roles=[a['role'] for a in combination]
        if roles.count('kartā')!=1 or len(roles)!=len(set(roles)):continue
        results.append({'dependencies':[{'head':len(words)-1,'dependent':a['position'],'role':a['role']} for a in combination],
                        'nominals':list(combination)})
        if len(results)>max_analyses:raise SentenceError('Analysis budget exceeded; no partial result returned')
    if not results:raise SentenceError('No complete assignment satisfies agreement and valency')
    results.sort(key=lambda item:repr(item['nominals']))
    payload={'schema':'scl.sentence/1','input':' '.join(words),'finite_verb':{
        'surface':verb,'dhātu':dhatu,'predicate':predicate,'puruṣa':'prathama',
        'vacana':number,'lakāra':'laṭ','pada':'parasmaipada',
        'source_sutras':['3.4.78','1.4.108'],
        'form_status':'attested_surface_table; not complete Pāṇinian derivation'},
        'analyses':results,'status':'ambiguous' if len(results)>1 else 'single',
        'limitations':['overt agent required','strict active voice','whitespace tokens','finite lexicon','no sandhi parsing']}
    return {'payload':payload,'sha256':digest(payload)}

def verify_sentence_certificate(cert):
    try:
        return cert == parse_sentence(cert['payload']['input'])
    except (SentenceError,KeyError,TypeError,ValueError):return False
