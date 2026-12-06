"""Source-linked 1.4.29–31 and 2.3.38 review frames.

Fixed predicate and lexical cells define an auditable fragment, not a general
analyzer for Sanskrit inheritance, compounds, or sandhi. An output is a
reading of the sentence and never an observed or executable event.
"""
from __future__ import annotations

from .nominal_productive_rc4 import nominal_analyses

_RULES = dict.fromkeys(("1.4.29", "1.4.30", "1.4.31", "2.3.38"), True)
_MAINS = frozenset({"adhīte", "śṛṇoti", "jāyate", "prabhavati", "prāvrājīt"})
_PEOPLE = frozenset({"rāma","sītā","devadatta","bāla","putra"})
_NOUNS = {"devadatta":"a_m","bāla":"a_m","putra":"a_m","upādhyāya":"a_m",
          "naṭa":"a_m","gāthā":"ā_f","śṛṅga":"a_n","śara":"a_m","gaṅgā":"ā_f"}
_FIXED = {
    # Genitive/ablative syncretism is retained as lexical evidence, even
    # where the admitted prabhavati clause licenses the ablative role.
    "himavataḥ": [("himavat","pañcamī"),("himavat","ṣaṣṭhī")],
}
_BACKGROUND = {"rudataḥ":("cry","ṣaṣṭhī"), "rudati":("cry","saptamī"),
               "krośataḥ":("cry_out","ṣaṣṭhī"), "krośati":("cry_out","saptamī")}


def _commentary(sutra):
    book,pada,_ = sutra.split(".")
    return f"https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/{book}/{sutra}.htm"


def _witness(sutra, application):
    return dict(sutra=sutra,source=_commentary(sutra),local_application=application)


def _need(ok, reason):
    if not ok:
        raise ValueError(reason)


def _nominals(token):
    if token in _FIXED:
        return _FIXED[token]
    if token in {"saḥ","sā"}:
        return [("tad","prathamā")]
    if token.endswith("ṃ"):
        token = token[:-1]+"m"
    return [(row["lemma"],row["vibhakti"]) for row in nominal_analyses(token,_NOUNS)
            if row["vacana"]=="ekavacana"]


def _bounded_normalization(words, verb):
    canonical = dict(enumerate(words))
    if verb=="adhīte":
        for i in range(len(words)-1):
            if words[i:i+2]==["upādhyāyād","adhīte"]:
                canonical[i]="upādhyāyāt"
    elif verb=="jāyate":
        for i in range(len(words)-2):
            if words[i:i+3]==["śṛṅgāc","charo","jāyate"]:
                canonical[i]="śṛṅgāt"
                canonical[i+1]="śaraḥ"
    elif verb=="prabhavati":
        for i in range(len(words)-1):
            if words[i:i+2]==["himavato","gaṅgā"]:
                canonical[i]="himavataḥ"
    return canonical


def _bind(words, spans, skip, canonical, profile):
    bindings={}
    for i,word in enumerate(words):
        if i in skip:
            continue
        forms=sorted(set(_nominals(canonical[i])))
        matches=[(role,lemma,case) for lemma,case in forms for role,lemmas,cases in profile
                 if lemma in lemmas and case in cases]
        _need(len(matches)==1,"unsupported or competing nominal role in this bounded frame")
        role,lemma,case=matches[0]
        _need(role not in bindings,"duplicate participant or competing role in this bounded frame")
        entry=dict(lemma=lemma,case=case,span=spans[i])
        if lemma=="tad":
            entry["identity"]="unresolved_pronominal_antecedent"
        if canonical[i]!=word:
            entry["morphology_input"]=canonical[i]
            entry["normalization"]="local documented word-boundary profile"
        if len({c for l,c in forms if l==lemma})>1:
            entry["lexical_case_candidates"]=sorted({c for l,c in forms if l==lemma})
        bindings[role]=entry
    return bindings


def analyze_origin_background(spans, words):
    """Return None for unrelated frames and reject unsupported target shapes."""
    predicates=[(i,w) for i,w in enumerate(words) if w in _MAINS]
    if not predicates:
        return None
    _need(len(predicates)==1,"expected exactly one supported source or background predicate")
    vi,verb=predicates[0]
    canonical=_bounded_normalization(words,verb)
    skip={vi}
    nom=frozenset({"prathamā"})
    abl=frozenset({"pañcamī"})
    actor=_PEOPLE|{"tad"}
    question_roles={}
    required=set()
    witnesses=[]
    extra={}
    if verb=="adhīte":
        key="1.4.29"
        kind="instruction_source_in_text"
        profile=(("learner",actor,nom),("instruction_source",{"upādhyāya"},abl))
        required={"instruction_source"}
        question_roles={"learner":"Who is studying under the teacher?"}
        witnesses.append(_witness(key,"teacher as source in the admitted study construction"))
        extra={"learning_success":"not_established"}
    elif verb=="śṛṇoti":
        key=None
        kind="hearing_with_content_relation_in_text"
        profile=(("listener",actor,nom),("performer_linked_to_content",{"naṭa"},{"ṣaṣṭhī"}),
                 ("heard_content",{"gāthā"},{"dvitīyā"}))
        required={"performer_linked_to_content","heard_content"}
        question_roles={"listener":"Who is listening?"}
        extra={"performer_relation_target":"heard_content","instruction":"not_established"}
    elif verb=="jāyate":
        key="1.4.30"
        kind="material_origin_in_text"
        profile=(("product",{"śara"},nom),("source_material",{"śṛṅga"},abl))
        required={"product","source_material"}
        witnesses.append(_witness(key,"horn is material in the attested arrow construction"))
        extra={"producer":"not_established"}
    elif verb=="prabhavati":
        key="1.4.31"
        kind="site_of_first_appearance_in_text"
        profile=(("appearing_entity",{"gaṅgā"},nom),("appearance_site",{"himavat"},abl))
        required={"appearing_entity","appearance_site"}
        witnesses.append(_witness(key,"site of first encounter under the Kāśikā/Nyāsa reading"))
        extra={"producer":"not_established","physical_cause":"not_established"}
    else:
        key="2.3.38"
        kind="background_disregard_in_text"
        participles=[(i,_BACKGROUND[w]) for i,w in enumerate(words) if w in _BACKGROUND]
        _need(len(participles)==1,"expected one documented crying or calling background form")
        pi,(action,case)=participles[0]
        skip.add(pi)
        profile=(("main_actor",actor,nom),("background_actor",actor,{case}))
        question_roles={"main_actor":"Who departed into ascetic life?",
                        "background_actor":"Who was crying or calling out?"}
        witnesses.append(_witness(key,"the documented disregard frame licenses genitive or locative background"))
        extra=dict(main_action="depart_into_ascetic_life",background_action=action,
                   background_case=case,background_span=spans[pi],
                   background_as_cause="not_established")
    _need(key is None or _RULES[key], "target rule disabled; no source claim")
    bindings=_bind(words,spans,skip,canonical,profile)
    _need(required<=set(bindings),"a required source or content role is missing")
    questions=[dict(role=role,question=prompt) for role,prompt in question_roles.items()
               if role not in bindings or "identity" in bindings[role]]
    return dict(construction=kind,readings=[dict(
        relation=dict(kind=kind,polarity="asserted_in_text",**extra),
        bindings=bindings,finite_verb_span=spans[vi],rule_witnesses=witnesses,
        construction_source=_commentary(key or "1.4.29"),
        missing_roles=[q["role"] for q in questions],questions=questions)])
