"""RC4 thematic finite forms from explicitly declared lexical stems.

This is a local, bounded Classical Sanskrit model: second and third person active only,
citation-style IAST, no sandhi, accent, Vedic variants, or general dhātu-to-stem
derivation. A declaration asserts lexical stems; it does not prove their
attestation or predicate semantics. No grammatical mood authorizes execution.
"""
from __future__ import annotations

import re
from types import MappingProxyType

from morphology.engine import nfc


class VerbTAMError(ValueError):
    """An invalid or unsupported lexical declaration or analyzer input."""


_CH_IX = 'https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_IX'
_CH_XII = 'https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XII'
_WORD = re.compile(r'[aāiīuūṛṝḷḹeoṃḥkgṅcjñṭḍṇtdnpbmyrlvśṣsh]+\Z')
_NUMBERS = ('ekavacana', 'dvivacana', 'bahuvacana')
_MAX_DECLARATIONS = 64
_MAX_WORD = 64
_REQUIRED = {'predicate', 'dhātu', 'present_stem'}
_OPTIONAL = {'future_stem', 'imperfect_stem', 'upasarga'}
# (stem field, replacements for final a, tense, mood, grammatical force, source, sections)
_PATTERNS = MappingProxyType({
    'laṭ': ('present_stem', ('ati', 'ataḥ', 'anti'),
             'present', 'indicative', 'statement', _CH_IX, '§§733–734'),
    'laṅ': ('imperfect_stem', ('at', 'atām', 'an'),
             'past', 'indicative', 'statement', _CH_IX, '§742'),
    'lṛṭ': ('future_stem', ('ati', 'ataḥ', 'anti'),
             'future', 'indicative', 'statement', _CH_XII, '§§932–935'),
    'loṭ': ('present_stem', ('atu', 'atām', 'antu'),
             'unspecified', 'imperative', 'directive', _CH_IX, '§739'),
    'vidhiliṅ': ('present_stem', ('et', 'etām', 'eyuḥ'),
                  'unspecified', 'optative', 'potential', _CH_IX, '§738'),
})
# Replacements for thematic stem-final a, in singular/dual/plural order.
_SECOND_ENDINGS = MappingProxyType({
    'laṭ': ('asi', 'athaḥ', 'atha'),
    'laṅ': ('aḥ', 'atam', 'ata'),
    'lṛṭ': ('asi', 'athaḥ', 'atha'),
    'loṭ': ('a', 'atam', 'ata'),
    'vidhiliṅ': ('eḥ', 'etam', 'eta'),
})
_DEFAULTS = tuple(MappingProxyType(record) for record in (
    {'predicate': 'paṭhati', 'dhātu': 'paṭh', 'present_stem': 'paṭha',
     'imperfect_stem': 'apaṭha', 'future_stem': 'paṭhiṣya'},
    {'predicate': 'gacchati', 'dhātu': 'gam', 'present_stem': 'gaccha',
     'imperfect_stem': 'agaccha', 'future_stem': 'gamiṣya'},
    {'predicate': 'ānayati', 'dhātu': 'nī', 'upasarga': 'ā', 'present_stem': 'ānaya',
     'imperfect_stem': 'ānaya'},
))
_HINTS = MappingProxyType({
    'indicative': 'grammatical assertion, not independent evidence of truth',
    'imperative': 'grammatical directive, not execution permission',
    'optative': 'possibility or recommendation depending on context, not hard obligation',
})


def _word(value, field):
    if not isinstance(value, str) or len(value) > _MAX_WORD:
        raise VerbTAMError(f'Expected a bounded IAST word for {field}')
    value = nfc(value)
    if _WORD.fullmatch(value) is None:
        raise VerbTAMError(f'Expected a citation-style IAST word for {field}')
    return value


def _declarations(supplied):
    out = [(record, 'bundled-lexical-input') for record in _DEFAULTS]
    names = {r['predicate'] for r in _DEFAULTS}
    if supplied is None:
        return out
    if not isinstance(supplied, (list, tuple)) or len(supplied) > _MAX_DECLARATIONS:
        raise VerbTAMError('Declarations must be a sequence of at most 64 stem records')
    for record in supplied:
        if type(record) is not dict or not _REQUIRED <= record.keys() <= _REQUIRED | _OPTIONAL:
            raise VerbTAMError('Malformed stem record')
        parsed = {k: _word(v, k) for k, v in record.items()}
        for field in ('present_stem', 'future_stem', 'imperfect_stem'):
            if field in parsed and (len(parsed[field]) < 2 or not parsed[field].endswith('a')):
                raise VerbTAMError(f'{field} must be a declared thematic a-stem')
        if 'future_stem' in parsed and not parsed['future_stem'].endswith(('sya', 'ṣya')):
            raise VerbTAMError('future_stem must be an explicit sya/ṣya stem')
        if parsed['predicate'] in names:
            raise VerbTAMError(f"Duplicate or reserved predicate: {parsed['predicate']}")
        names.add(parsed['predicate'])
        out.append((parsed, 'user-declared-lexical-input'))
    return out


def verb_analyses(surface, declarations=None):
    """Return all matching lexical analyses, in stable predicate/lakāra/number/person order.

    Additional declarations extend the bundled lexical seeds and use the
    required fields predicate, dhātu, present_stem and optional upasarga,
    imperfect_stem, future_stem. Predicate is a caller's canonical frame key.
    A supplied imperfect stem must already include any augment/fusion.
    Missing stems suppress that tense entirely. No arbitrary string is
    segmented to guess a root or context. Unsupported valid words return [].
    """
    surface = _word(surface, 'surface')
    results = []
    for record, provenance in _declarations(declarations):
        for lakara, (field, endings, tense, mood, force, source, sections) in _PATTERNS.items():
            stem = record.get(field)
            if stem is None:
                continue
            for person, slots in (('prathama', endings), ('madhyama', _SECOND_ENDINGS[lakara])):
                for number, ending in zip(_NUMBERS, slots):
                    if surface != stem[:-1] + ending:
                        continue
                    results.append({
                        'surface': surface, 'predicate': record['predicate'], 'dhātu': record['dhātu'],
                        **({'upasarga': record['upasarga']} if 'upasarga' in record else {}),
                        'vacana': number, 'puruṣa': person, 'lakāra': lakara,
                        'pada': 'parasmaipada', 'tense': tense, 'mood': mood, 'force': force,
                        'witnesses': [
                            {'rule_id': 'SCL-RC4-VERB-STEM', 'field': field, 'stem': stem,
                             'provenance': provenance},
                            {'rule_id': 'SCL-RC4-THEMATIC-' + lakara, 'input': stem,
                             'removed_suffix': 'a', 'replacement': ending, 'output': surface,
                             'paradigm_source': source,
                             'sections': '§735' if person == 'madhyama' and lakara == 'laṭ' else sections,
                             **({'puruṣa': person, 'vacana': number} if person == 'madhyama' else {}),
                             'note': 'local realization of a documented paradigm; not a Pāṇinian derivation'},
                            {'rule_id': 'SCL-RC4-VERB-FORCE', 'note': _HINTS[mood]},
                        ],
                    })
    return sorted(results, key=lambda v: (v['predicate'], v['lakāra'], v['vacana'], v['puruṣa']))
