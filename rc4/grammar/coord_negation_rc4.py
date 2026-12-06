"""Source-linked coordination and lexical-negative compound review profiles."""
from __future__ import annotations

from .clause_tam_rc4 import analyze_clause
from .nominal_productive_rc4 import nominal_analyses

_BASE="https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/"
_COORD = {
    "devadattayajñadatta":("a_m",("devadatta","yajñadatta"),"individual_members","dvivacana"),
    "plakṣanyagrodha":("a_m",("plakṣa","nyagrodha"),"individual_members","dvivacana"),
    "dhavakhadirapalāśa":("a_m",("dhava","khadira","palāśa"),"individual_members","bahuvacana"),
    # Final morphology is declared from the commentary form, not derived.
    "vāktvaca":("a_n",("vāc","tvac"),"collective_unit","ekavacana"),
}
_NEGATIVE = {
    "abrāhmaṇa":("a_m","a","brāhmaṇa","class_membership"),
    "anucita":("a_m","an","ucita","appropriateness"),
    "apramāṇita":("a_n","a","pramāṇita","document_verification"),
}


def _citation(surface):
    return surface[:-1]+"m" if surface.endswith("ṃ") else surface


def _forms(surface,stem,paradigm,number=None):
    rows=nominal_analyses(_citation(surface),{stem:paradigm})
    return [dict(case=r["vibhakti"],number=r["vacana"],gender=r["liṅga"])
            for r in rows if r["lemma"]==stem and (number is None or r["vacana"]==number)]


def compound_readings(surface):
    """Return matching local readings without making any constituent an actor."""
    out=[]
    for stem,(paradigm,members,mode,number) in _COORD.items():
        forms=_forms(surface,stem,paradigm,number)
        if forms:
            out.append(dict(family="dvandva",formation_stem=stem,member_lemmas=list(members),
                morphology=forms,relation=mode,
                referent=dict(scope="group",kind=mode,identity=None),
                members_as_separate_effect_targets="not_inferred",
                shared_approval="not_inferred",
                witness=dict(sutra="2.2.29",source=_BASE+"2.2.29.htm",
                             example_basis="commentary profile with bounded inflection")))
    for stem,(paradigm,prefix,head,property_) in _NEGATIVE.items():
        forms=_forms(surface,stem,paradigm)
        if forms:
            out.append(dict(family="nañ_tatpuruṣa",formation_stem=stem,member_lemmas=["nañ",head],
                morphology=forms,relation="lexical_negation_in_text",
                referent=dict(scope="head",kind=property_,identity=None),
                negation=dict(scope="compound_head_property",property=property_,marker=prefix,
                              clause_negation_inferred=False),
                witness=dict(sutra="2.2.6",source=_BASE+"2.2.6.htm",
                             example_basis=("commentary nominal profile" if stem=="abrāhmaṇa"
                                            else "bounded lexical illustration"))))
    return out


def analyze_negative_document(spans, words):
    """One singular document frame separates a modifier from explicit clause na."""
    marked={"apramāṇitam","apramāṇitaṃ"}
    mods=[i for i,w in enumerate(words) if w in marked]
    if not mods:
        return None
    verbs=[i for i,w in enumerate(words) if w=="paṭhati"]
    docs=[i for i,w in enumerate(words) if w in {"patram","patraṃ","pustakam","pustakaṃ"}]
    if len(mods)!=1 or len(verbs)!=1 or len(docs)!=1:
        raise ValueError("expected one negative document modifier, a document, and paṭhati")
    mi,vi,di=mods[0],verbs[0],docs[0]
    negative=[i for i,w in enumerate(words) if w=="na"]
    if negative and negative!=[vi-1]:
        raise ValueError("clause negation must directly precede paṭhati")
    used=[i for i in range(len(words)) if i!=mi and i not in negative]
    report=analyze_clause(" ".join(_citation(words[i]) for i in used))
    mod_readings=compound_readings(words[mi])
    mod,=mod_readings
    rows=[]
    for proof in report["analyses"]:
        object_=proof["bindings"].get("karma")
        if object_ is None or used[object_["position"]]!=di or not any(
            m["case"]=="dvitīyā" and m["number"]==object_["vacana"] and m["gender"]==object_["liṅga"]
            for m in mod["morphology"]):
            continue
        bindings={k:{**v,"source_span":spans[used[v["position"]]]} for k,v in proof["bindings"].items()}
        rows.append(dict(relation=dict(kind="document_property_negation_in_text",
                   action="read",action_polarity="negated_in_text" if negative else "asserted_in_text",
                   document_property=dict(scope="document_verification",value="negated_in_text")),
                   bindings=bindings,lexical_negation_span=spans[mi],finite_verb_span=spans[vi],
                   clause_negation_span=spans[negative[0]] if negative else None,
                   rule_witnesses=[mod["witness"]]))
    if not rows:
        raise ValueError("negative modifier does not agree with a supported document object")
    return dict(construction="negative_document_property",readings=rows)
