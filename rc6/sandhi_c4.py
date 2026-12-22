"""Bounded inverse of a local, citation-or-saṃhitā boundary transducer.
All returned paths have exact forward replay; no lexical completeness claim.
"""
import re
from functools import lru_cache
from grammar.sandhi_rc4 import derive,SandhiError,_token
from grammar.consonant_boundary_rc4 import derive_voicing,derive_palatalization
from rc6.morphology_c3 import nominal_analyses
from rc6.review import fingerprint
from morphology.engine import nfc
MAX_WORDS=8
MAX_VOCAB=48
MAX_STATES=50000
MAX_PATHS=128
CONSONANTS=frozenset("kgṅcjñṭḍṇtdnpbmyrlvśṣsh")
VOICED=frozenset("gṅjñḍṇdnbmyrlvh")
SOURCE="https://www.premabase.com/siddhanta-kaumudi/p05/textbook/index.html"
@lru_cache(maxsize=8192)
def _boundary(left,right):
    """Each tuple: emitted prefix, pending right suffix, rule IDs, mode.
    Fused and spaced spellings are separate surface options. Citation spelling
    remains permitted, not claimed as continuous classical pronunciation."""
    out=[(left+" ",right,(),"citation")]
    for fn in (derive,derive_voicing,derive_palatalization):
        try:w=fn(left,right)
        except SandhiError:continue
        if fn is derive:
            tail=right[len(w["boundary"][1]):]
        else:tail=right
        # Complete right-vowel consumption is still valid at terminal position,
        # but subsequent boundary processing is not licensed in this profile.
        prefix=w["output"][:-len(tail)] if tail else w["output"]
        out.append((prefix,tail,(w["rule"],),"fused"))
    if left.endswith("m") and right[0] in CONSONANTS:
        for sep in (""," "):out.append((left[:-1]+"ṃ"+sep,right,("8.3.23",),"anusvara"))
    if (left.endswith("aḥ") and right[0] in VOICED and
        any(x["paradigm"]=="a_m" and x["vibhakti"]=="prathamā" and x["vacana"]=="ekavacana" for x in nominal_analyses(left))):
        for sep in (""," "):out.append((left[:-2]+"o"+sep,right,("6.1.114","6.1.87"),"ordinary_a_nominal_visarga"))
    return tuple(dict.fromkeys(out))
def _witness(previous,right,prefix,tail,rules,mode):
    return dict(left_residual=previous,right=right,emitted=prefix,residual=tail,rules=list(rules),mode=mode)
def analyze(source,vocabulary):
    base=dict(schema="scl.rc6.c4.segmentation/1",source=source,readings=[],authorized=False,executed=False)
    try:
        if not isinstance(source,str) or not 1<=len(source)<=512 or not isinstance(vocabulary,(tuple,list)) or not 1<=len(vocabulary)<=MAX_VOCAB:
            raise ValueError("bounds")
        surface=" ".join(nfc(source).split())
        if not surface:raise ValueError("empty")
        for chunk in surface.split():_token(chunk)
        vocab=tuple(sorted({_token(x) for x in vocabulary}))
    except (ValueError,TypeError):return dict(base,status="unsupported",reason="invalid_source_or_vocabulary")
    rows=[]; states=0
    class Limit(Exception):pass
    def visit(parts,pending,offset,witnesses):
        nonlocal states
        states+=1
        if states>MAX_STATES:raise Limit()
        if surface[offset:]==pending:
            emitted="".join(w["emitted"] for w in witnesses)+pending
            assert emitted==surface
            core=dict(parts=list(parts),witnesses=witnesses,replay=emitted)
            rows.append(dict(core,id=fingerprint(core)))
            if len(rows)>MAX_PATHS:raise Limit()
        if not pending or len(parts)>=MAX_WORDS:return
        for right in vocab:
            for prefix,tail,rules,mode in _boundary(pending,right):
                if prefix and surface.startswith(prefix,offset):
                    visit(parts+(right,),tail,offset+len(prefix),witnesses+[_witness(pending,right,prefix,tail,rules,mode)])
    try:
        for word in vocab:visit((word,),word,0,[])
    except Limit:return dict(base,status="limit_exceeded",reason="no_truncation",vocabulary=list(vocab),normalized_source=surface)
    unique={r["id"]:r for r in rows}
    rows=sorted(unique.values(),key=lambda r:r["id"])
    # No selection based on downstream parseability.
    return dict(base,status="single" if len(rows)==1 else "ambiguous" if rows else "unsupported",
                vocabulary=list(vocab),normalized_source=surface,readings=rows,
                boundary="bounded declared lexicon and local transducer; not unrestricted Sanskrit segmentation")
