"""Replay-bounded inverse for one admitted RC4 boundary over declared forms.

Does not infer a lexicon, rank readings, assign a meaning, or segment prose.
"""
from __future__ import annotations

import argparse
import json

from .consonant_boundary_rc4 import derive_palatalization, derive_voicing
from .sandhi_rc4 import SandhiError, _token, derive, digest


def analyze(surface, vocabulary, *, keep_whole=True):
    """Enumerate every matching ordered pair in the admitted finite lexicon."""
    word = _token(surface)
    if not isinstance(vocabulary,(list,tuple)) or not 1 <= len(vocabulary) <= 64:
        raise SandhiError("provide between 1 and 64 declared IAST forms")
    if type(keep_whole) is not bool:
        raise SandhiError("keep_whole must be Boolean")
    tokens = sorted({_token(token) for token in vocabulary})
    readings = []
    if keep_whole and word in tokens:
        readings.append(dict(kind="declared_unsplit",parts=[word]))
    for left in tokens:
        for right in tokens:
            try:
                witness = derive(left,right)
                kind="vowel_boundary"
            except SandhiError:
                try:
                    witness=derive_voicing(left,right)
                    kind="consonant_boundary"
                except SandhiError:
                    try:
                        witness=derive_palatalization(left,right)
                        kind="consonant_boundary"
                    except SandhiError:
                        continue
            if witness["output"]==word:
                readings.append(dict(kind=kind,parts=[left,right],witness=witness))
    status = ("unresolved" if len(readings)>1 else "single" if readings else "no_licensed_split")
    report=dict(schema="scl.reverse-vowel-sandhi.rc4/1",state="review_only",input=surface,
                normalized_input=word,source_span=dict(start=0,end=len(surface),text=surface),
                vocabulary=tokens,keep_whole=keep_whole,readings=readings,status=status,
                question=("Which listed word split, or whole-token reading, was intended?" if status=="unresolved" else None),
                executable_candidates=[])
    return {**report,"report_digest":digest(report)}


def verify_report(report):
    try:
        return type(report) is dict and report==analyze(report["input"],report["vocabulary"],keep_whole=report["keep_whole"])
    except (KeyError,TypeError,ValueError):
        return False


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("surface")
    p.add_argument("vocabulary",nargs="+")
    a=p.parse_args()
    try:
        report=analyze(a.surface,a.vocabulary)
    except ValueError as exc:
        p.exit(2,str(exc)+"\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
