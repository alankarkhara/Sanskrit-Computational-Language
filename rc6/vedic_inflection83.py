"""CERT83 opt-in historical ending and prefix alternatives.
Not a root-to-stem deriver. CERT82 behavior is intentionally unchanged.
"""
from dataclasses import replace
from rc6.vedic_inflection82 import Request, generate, ALPHABET, SCHEMA

# Explicit stem boundary operations only. No implicit sentence sandhi.
PREFIXES = {"anu": "anu", "A": "A", "aBi": "aBi", "sam": "sam", "ud": "ud"}
CONSONANTS = frozenset("kgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh")

def prefix_stem(prefix, stem):
    if not isinstance(stem,str) or not ALPHABET.fullmatch(stem) or len(stem)>64:
        raise ValueError("valid preselected SLP1 stem required")
    if not isinstance(prefix,str) or prefix not in PREFIXES: raise ValueError("prefix not in bounded historical profile")
    realization=PREFIXES[prefix]
    rule="explicit_concat"
    if prefix=="sam" and stem[0] in CONSONANTS:
        realization="saM";rule="explicit_anusvara_candidate"
    if prefix=="ud" and stem.startswith("n"):
        realization="un";rule="explicit_d_n_assimilation_candidate"
    result=realization+stem
    if len(result)>64:raise ValueError("combined stem exceeds limit")
    return {"prefix":prefix,"unprefixed_stem":stem,"realization":realization,
            "stem":result,"boundary_rule":rule}

def extra_generate(q):
    """Three additional narrowly typed paradigms (Whitney §§547,549,550,
    790 and historical accounts of raráṇatā). Additional analyses do not
    assert the source token has the proposed morphological category."""
    if not isinstance(q,Request):raise ValueError("typed request required")
    if (not isinstance(q.stem,str) or not 1<=len(q.stem)<=64
        or not ALPHABET.fullmatch(q.stem)):
        raise ValueError("invalid SLP1 stem")
    if type(q.person) is not int or type(q.number) is not int or q.person not in (1,2,3) or q.number not in (1,2,3):
        raise ValueError("explicit person and number")
    if q.voice not in ("active","middle") or q.terminal_s not in ("both","s","visarga"):
        raise ValueError("explicit voice and terminal-s policy")
    cell=(q.person,q.number,q.voice)
    if q.profile=="weak_middle_plural":
        if q.stem_kind!="athematic" or q.stem[-1] not in CONSONANTS:raise ValueError("weak consonant stem required")
        endings=("ate","ata") if cell==(3,3,"middle") else ()
    elif q.profile=="perfect_active_dual":
        if q.stem_kind!="athematic" or q.stem[-1] not in CONSONANTS:raise ValueError("consonant stem required")
        endings={(2,2,"active"):("aTus",),(3,2,"active"):("atus",)}.get(cell,())
    elif q.profile=="metrical_imperative":
        if q.stem_kind!="thematic" or not q.stem.endswith("a"):raise ValueError("thematic stem required")
        endings=("ta","tA") if cell==(2,3,"active") else ()
    else:
        return generate(q)
    variants=[]
    for e in endings:
        word=q.stem+e
        choices=[(word,"unchanged")]
        if word.endswith("s"):
            choices=[(word,"terminal_s_retained"),(word[:-1]+"H","terminal_visarga_option")]
            if q.terminal_s!="both": choices=[choices[0 if q.terminal_s=="s" else 1]]
        for surface,spelling in choices:
            variants.append({"surface_slp1":surface,"ending":e,"stem":q.stem,"stem_kind":q.stem_kind,
                             "orthography":spelling,"profile":q.profile,"cell":list(cell)})
    return {"schema":SCHEMA,"variants":variants,"independently_adjudicated":False,
            "authorized":False,"executed":False,"scope":"preselected_stem_only"}

def generate_prefixed(q,prefix=None):
    # Profile never guesses the boundary from the target.
    if not isinstance(q,Request):raise ValueError("typed request required")
    trace=prefix_stem(prefix,q.stem) if prefix is not None else None
    result=extra_generate(replace(q,stem=trace["stem"]) if trace else q)
    return dict(result,prefix_trace=trace)
