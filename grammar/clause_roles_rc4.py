"""Finite RC4 clause-to-role binding, not an authorization or a Sanskrit parser.

Input is one NFC-normalized whitespace-separated clause with unsandhied
citation-style word forms. Exactly one supported third-person active present
verb and an overt, number-agreeing nominative are required. Predicate and noun
order are free. Each licensed role may occur at most once. There is no modifier,
compound, zero subject, passive, coordination, or discourse interpretation.
Aṣṭādhyāyī references witness role definitions, not the SCL-local valency table.
"""
from __future__ import annotations

from itertools import product
from types import MappingProxyType

from grammar.panini import SOURCE, SUTRAS
from morphology import MorphologyEngine
from morphology.engine import LEXICON, nfc


class ClauseRoleError(ValueError):
    """An input is outside this controlled fragment or has no complete parse."""


# Finite inflection data; use the existing nominal slot and trace engine.
NOUNS = MappingProxyType({**LEXICON, 'grāma': 'a_m', 'pustaka': 'a_n',
                          'ghaṭa': 'a_m', 'daṇḍa': 'a_m', 'cakra': 'a_n',
                          'dīpa': 'a_m', 'gṛha': 'a_n', 'vṛkṣa': 'a_m'})
_MORPHOLOGY = MorphologyEngine(NOUNS)
_VERBS = MappingProxyType({
    'paṭhati': ('paṭhati', 'paṭh', 'ekavacana'),
    'paṭhataḥ': ('paṭhati', 'paṭh', 'dvivacana'),
    'paṭhanti': ('paṭhati', 'paṭh', 'bahuvacana'),
    'gacchati': ('gacchati', 'gam', 'ekavacana'),
    'gacchataḥ': ('gacchati', 'gam', 'dvivacana'),
    'gacchanti': ('gacchati', 'gam', 'bahuvacana'),
    'dadāti': ('dadāti', 'dā', 'ekavacana'),
    'karoti': ('karoti', 'kṛ', 'ekavacana'),
    'ānayati': ('ānayati', 'nī', 'ekavacana'),
    'chinatti': ('chinatti', 'chid', 'ekavacana'),
})
# (role, vibhakti, required). Uses the legacy context frames and explicitly
# bounds the accusative motion-goal extension in grammar.panini.EXCEPTIONS.
# Reading instrument/locus and cutting source are explicit RC4 frame extensions.
_FRAMES = MappingProxyType({
    'paṭhati': (('kartā','prathamā',True), ('karma','dvitīyā',True),
                ('karaṇa','tṛtīyā',False), ('adhikaraṇa','saptamī',False)),
    # The dative recipient of bringing is an explicit local choice, not a
    # blanket assignment of every Sanskrit benefactive dative to sampradāna.
    'ānayati': (('kartā','prathamā',True), ('karma','dvitīyā',True),
                ('apādāna','pañcamī',False), ('sampradāna','caturthī',False)),
    'chinatti': (('kartā','prathamā',True), ('karma','dvitīyā',True),
                 ('apādāna','pañcamī',False), ('karaṇa','tṛtīyā',False)),
    'dadāti': (('kartā','prathamā',True), ('karma','dvitīyā',True),
               ('sampradāna','caturthī',True)),
    'karoti': (('kartā','prathamā',True), ('karma','dvitīyā',True),
               ('karaṇa','tṛtīyā',False)),
    'gacchati': (('kartā','prathamā',True), ('apādāna','pañcamī',False),
                 ('adhikaraṇa','saptamī',False), ('karma','dvitīyā',False)),
})
_ROLE_DEF = {role: (number, iast) for number, (iast, role) in SUTRAS.items()}
_MAX_CHARS = 512


def analyze_clause(source: str) -> dict:
    """Return all complete candidates and replayable local syntax witnesses.

    In a gacchati frame, karma denotes an expressed accusative motion goal,
    not an object being changed. Bindings are grammatical evidence only; the
    caller must independently resolve referents, action profile and authority.
    """
    if not isinstance(source, str) or len(source) > _MAX_CHARS:
        raise ClauseRoleError('Expected bounded clause text (at most 512 characters)')
    words = nfc(source).split()
    verbs = [(i, w) for i, w in enumerate(words) if w in _VERBS]
    if len(verbs) != 1:
        raise ClauseRoleError('Expected exactly one supported finite verb')
    verb_position, verb = verbs[0]
    predicate, root, number = _VERBS[verb]
    frame = _FRAMES[predicate]
    required = {r for r, _, must in frame if must}
    if not len(required) <= len(words) - 1 <= len(frame):
        raise ClauseRoleError('Nominal count outside the supported predicate frame')

    selections = []
    for pos, surface in enumerate(words):
        if pos == verb_position:
            continue
        licensed = []
        for nominal in _MORPHOLOGY.analyze(surface):
            for role, case, _ in frame:
                if nominal.vibhakti != case or (role == 'kartā' and nominal.vacana != number):
                    continue
                sutra, iast = _ROLE_DEF[role]
                licensed.append({
                    'position': pos, 'surface': surface, 'lemma': nominal.lemma,
                    'liṅga': nominal.liṅga, 'vibhakti': case, 'vacana': nominal.vacana,
                    'morphology_trace': [dict(step) for step in nominal.derivation],
                    'role_definition_sutra': sutra,
                    'role_definition_iast': iast,
                    'role_definition_source': SOURCE,
                    'licensing': 'SCL-RC4-local-predicate-frame',
                    'sense': 'motion-goal' if predicate == 'gacchati' and role == 'karma' else role,
                    'role': role,
                })
        if not licensed:
            raise ClauseRoleError(f'No licensed reading for token {pos}: {surface}')
        selections.append(licensed)

    analyses = []
    for combination in product(*selections):
        roles = {entry['role'] for entry in combination}
        if len(roles) != len(combination) or not required <= roles:
            continue
        bindings = {entry['role']: entry for entry in combination}
        analyses.append({'bindings': {role: bindings[role] for role in sorted(bindings)}})
    if not analyses:
        raise ClauseRoleError('No complete role assignment satisfies this predicate frame')
    return {
        'schema': 'scl.clause-roles.rc4/1', 'input': ' '.join(words),
        'status': 'single' if len(analyses) == 1 else 'ambiguous',
        'finite_verb': {'position': verb_position, 'surface': verb, 'predicate': predicate,
                        'dhātu': root, 'puruṣa': 'prathama', 'vacana': number,
                        **({'upasarga': 'ā'} if predicate == 'ānayati' else {}),
                        'lakāra': 'laṭ', 'pada': 'parasmaipada',
                        'form_status': 'attested surface lookup, not a derivation'},
        'predicate_frame': {'id': f'SCL-RC4-FRAME-{predicate}',
                            'status': 'local controlled valency',
                            'licenses': [{'role': r, 'vibhakti': c, 'required': must}
                                         for r, c, must in frame]},
        'analyses': analyses,
    }


def verify_clause_analysis(result: dict) -> bool:
    """Recompute every candidate from the reported input rather than trust it."""
    try:
        return type(result) is dict and result == analyze_clause(result['input'])
    except (ClauseRoleError, KeyError, TypeError):
        return False
