"""Attach scoped affixes to declared, already prepared nonfinite bases.

The declared basis handles lexical stem formation. This module does not
infer guṇa, iṭ, accent, or the full conditions for admitting a root.
"""
from __future__ import annotations

import re
from types import MappingProxyType

_ENDINGS = MappingProxyType({"tumun":"tum","ktvā":"tvā","lyap":"ya"})
_WORD = re.compile(r"[aāiīuūṛṝḷeoṃḥkgṅcjñṭḍṇtdnpbmyrlvśṣsh]{1,32}\Z")
_LIKH_SOURCE = "https://www.sanskritdictionary.in/shabdkosh?search=%E0%A4%B2%E0%A4%BF%E0%A4%96%E0%A5%8D"


def attach_affix(affix, prepared_base):
    """Return an explicitly declared-base form, not a root-to-form derivation."""
    if type(affix) is not str or affix not in _ENDINGS or type(prepared_base) is not str or not _WORD.fullmatch(prepared_base):
        raise ValueError("expected an admitted nonfinite affix and one prepared IAST base")
    ending=_ENDINGS[affix]
    return dict(affix=affix,prepared_base=prepared_base,suffix=ending,surface=prepared_base+ending,
                basis="suffix applied to supplied prepared base; base not derived")


def writing_forms(affix):
    return [{**attach_affix(affix,base),"dhātu":"likh","lexical_source":_LIKH_SOURCE}
            for base in ("likhi","lekhi")]

def eating_forms():
    return [{**attach_affix("tumun","bhok"),"dhātu":"bhuj",
             "lexical_source":"https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XIII"}]


def taking_forms():
    return [{**attach_affix("lyap","ādā"),"dhātu":"dā","prefix":"ā",
             "lexical_source":"https://www.sanskritlibrary.org/grammatical/data/A.7.1.37.html"}]
