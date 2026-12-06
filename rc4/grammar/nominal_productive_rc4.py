"""Finite productive RC4 noun patterns for explicitly declared simple lexemes.

Terminology and source references do not turn the 8×3 surface suffix tables
into a full sup-derivation engine. Unsupported lexemes are not inferred.
"""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from copy import deepcopy
from functools import lru_cache
import re
from types import MappingProxyType
import unicodedata

from morphology.engine import CASES, ENDINGS, LEXICON, NUMBERS, PARADIGMS


_NFC = "NFC"
_MAX_TOKEN = 64
_MAX_DECLARATIONS = 128
_SUFFIX_TABLE = {p: tuple(tuple(row) for row in rows) for p, rows in ENDINGS.items()}
_PARADIGMS = dict(PARADIGMS)
DEFAULT_DECLARATIONS = MappingProxyType({
    **LEXICON, "grāma": "a_m", "pustaka": "a_n", "ghaṭa": "a_m",
    "daṇḍa": "a_m", "cakra": "a_n", "dīpa": "a_m", "gṛha": "a_n",
    "vṛkṣa": "a_m", "patra": "a_n",
})

# Whitney §§325–330, 363–364; use a consistent isolated citation convention
# (visarga for relevant final s and t in selected ablative singular cells).
_TABLE_REFERENCE = "https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_V"
_NASAL_REFERENCE = "https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_III"
_SUTRA_TEXT = "https://www.gretil.uni-goettingen.de/gretil/corpustei/transformations/html/sa_pANini-aSTAdhyAyI.htm"
_A84 = "https://www.sanskritdictionary.com/panini/8-4"
_SAME_WORD_NATVA = {"ids": ["8.4.1", "8.4.2"], "source": _A84}
# Vocalic triggers follow Whitney §189. Do not silently assume anusvāra
# reflects a classical num augment; such opaque provenance is unavailable.
_TRIGGERS = frozenset("rṣṛṝ")
_TRANSPARENT = frozenset(
    ("a", "ā", "i", "ī", "u", "ū", "ṛ", "ṝ", "ḷ", "e", "o", "ai", "au",
     "h", "y", "v", "r", "k", "kh", "g", "gh", "ṅ", "p", "ph", "b", "bh", "m")
)
_TOKEN_RE = re.compile(r"ai|au|kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|[aāiīuūṛṝḷeoṃḥkgṅcjñṭḍṇtdnpbmyrlvśṣsh]")
_LEMMA_RE = re.compile(r"[aāiīuūṛṝḷeoṃkgṅcjñṭḍṇtdnpbmyrlvśṣsh]{2,64}\Z")


class NominalProductiveError(ValueError):
    """The lexical declaration or requested grammatical features are unsupported."""


def _surface(text):
    if type(text) is not str or not 1 <= len(text) <= _MAX_TOKEN:
        raise NominalProductiveError("expected one bounded IAST token")
    result = unicodedata.normalize(_NFC, text)
    if "".join(_TOKEN_RE.findall(result)) != result:
        raise NominalProductiveError("expected one unpunctuated lowercase IAST token")
    return result


def _lemma(text):
    result = _surface(text)
    if not _LEMMA_RE.fullmatch(result):
        raise NominalProductiveError("expected a simple IAST lemma with a stem")
    return result


def _lexicon(declarations):
    result = dict(DEFAULT_DECLARATIONS)
    if declarations is None:
        return tuple(sorted(result.items()))
    if not isinstance(declarations, Mapping) or len(declarations) > _MAX_DECLARATIONS:
        raise NominalProductiveError("expected a mapping of at most 128 lemma declarations")
    seen = set()
    for key, paradigm in declarations.items():
        lemma = _lemma(key)
        if lemma in seen:
            raise NominalProductiveError("duplicate NFC-normalized lemma declaration")
        seen.add(lemma)
        if type(paradigm) is not str or paradigm not in _PARADIGMS:
            raise NominalProductiveError("unknown nominal paradigm: choose a_m, a_n, or ā_f")
        if not lemma.endswith(_PARADIGMS[paradigm][0]):
            raise NominalProductiveError(f"lemma ending incompatible with paradigm: {lemma}")
        if lemma in result and result[lemma] != paradigm:
            raise NominalProductiveError(f"declaration conflicts with known lexical class: {lemma}")
        result[lemma] = paradigm
    return tuple(sorted(result.items()))


def _suffix_update(regular, stem_length):
    """Replace only an eligible suffix n; never edit the lexical stem."""
    position = regular.find("n", stem_length)
    if position < 0:
        return regular, None
    preceding = _TOKEN_RE.findall(regular[:position])
    trigger = next((i for i in range(len(preceding) - 1, -1, -1)
                    if preceding[i] in _TRIGGERS), None)
    if trigger is None or any(t not in _TRANSPARENT for t in preceding[trigger + 1:]):
        return regular, None
    interveners = preceding[trigger + 1:]
    if position == len(regular) - 1:
        return regular, {
            "rule_id": "SCL-RC4-NOM-PADANTA", "input": regular, "output": regular,
            "operation": "block dental-to-retroflex at this suffix-final position",
            "suffix_n_index": position, "trigger": preceding[trigger], "intervening": interveners,
            "classical_references": ["8.4.1", "8.4.2", "8.4.37"], "source": _A84,
            "note": "bounded citation-final nasal protection; not general tripādī evaluation",
        }
    # All modeled suffix-internal n positions are vowel-followed (ena, āni,
    # ānām). Keep this check if a later suffix table is extended.
    if regular[position + 1] not in "aāiīuūṛṝḷeo":
        return regular, None
    output = regular[:position] + "ṇ" + regular[position + 1:]
    return output, {
        "rule_id": "SCL-RC4-NOM-NATVA", "input": regular, "output": output,
        "operation": "replace this suffix-internal n with ṇ",
        "suffix_n_index": position, "trigger": preceding[trigger], "intervening": interveners,
        "classical_references": _SAME_WORD_NATVA["ids"][:], "source": _SAME_WORD_NATVA["source"],
        "descriptive_reference": _NASAL_REFERENCE,
        "note": "bounded same-token ṇatva; Whitney §189 witnesses the vocalic ṛ/ṝ triggers",
    }


def _generate(lemma, paradigm, case, number):
    row, column = CASES.index(case), NUMBERS.index(number)
    suffix = _SUFFIX_TABLE[paradigm][row][column]
    stem = lemma[:-1]
    regular = stem + suffix
    surface, nasal_trace = _suffix_update(regular, len(stem))
    traces = [{
        "rule_id": f"NOM-{paradigm.upper()}-{row + 1:02d}", "input": lemma,
        "stem": stem, "suffix": suffix, "output": regular,
        "operation": "select reusable surface ending and concatenate",
        "source": _TABLE_REFERENCE, "classical_context": {"ids": ["4.1.2"], "source": _SUTRA_TEXT},
        "note": "inherited local suffix table; 4.1.2 is context, not execution of sup derivation",
    }]
    if nasal_trace:
        traces.append(nasal_trace)
    return {
        "surface": surface, "lemma": lemma, "paradigm": paradigm,
        "liṅga": _PARADIGMS[paradigm][1], "vibhakti": case, "vacana": number,
        "derivation": traces, "semantic_karaka": None,
        "lexical_class_source": "default inventory" if lemma in DEFAULT_DECLARATIONS else "explicit declaration",
    }


def generate_nominal(lemma, case, number, declarations=None):
    """Generate exactly one case/number of an admitted or declared lemma."""
    lemma = _lemma(lemma)
    case, number = unicodedata.normalize(_NFC, case) if type(case) is str else None, (
        unicodedata.normalize(_NFC, number) if type(number) is str else None
    )
    if case not in CASES or number not in NUMBERS:
        raise NominalProductiveError("unsupported case or number")
    lexicon = dict(_lexicon(declarations))
    if lemma not in lexicon:
        raise NominalProductiveError(f"undeclared nominal lemma: {lemma}")
    return _generate(lemma, lexicon[lemma], case, number)


@lru_cache(maxsize=8)
def _index(lexicon):
    indices = defaultdict(list)
    for lemma, paradigm in lexicon:
        for case in CASES:
            for number in NUMBERS:
                cell = _generate(lemma, paradigm, case, number)
                indices[cell["surface"]].append(cell)
    return indices


def nominal_analyses(surface, declarations=None):
    """Enumerate all compatible analyses without guessing lexical class or role."""
    surface = _surface(surface)
    return deepcopy(_index(_lexicon(declarations)).get(surface, []))
