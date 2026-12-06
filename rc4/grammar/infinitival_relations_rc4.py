"""Evidence-only tumun purpose/desire frames; no completion or agency inferred."""
from __future__ import annotations

from functools import lru_cache
from itertools import product

from .inflection_clause_bridge_rc4 import PRONOUNS
from .nominal_productive_rc4 import nominal_analyses
from .nonfinite_stems_rc4 import attach_affix, eating_forms, writing_forms
from .verb_inflection_matrix_rc4 import compile_registry

INF = {
    attach_affix("tumun","paṭhi")["surface"]: ("paṭh", "read", "document"),
    "dātum": ("dā", "give", "gift"),
}
_WRITING = {form["surface"]:form for form in writing_forms("tumun")}
_EATING = {form["surface"]:form for form in eating_forms()}
_PREPARED = {**_WRITING,**_EATING}
_INF_PROVENANCE = {**_PREPARED, **{word[:-1]+"ṃ":form for word,form in _PREPARED.items()}}
_EMBEDDED_PROFILE={"likh":("likh","write","document"),"bhuj":("bhuj","eat","food")}
_INFS = {**INF, "paṭhituṃ":INF["paṭhitum"], "dātuṃ":INF["dātum"],
         **{word:_EMBEDDED_PROFILE[form["dhātu"]] for word,form in _INF_PROVENANCE.items()}}
_TUM_MODES = {
    "gam": ("purpose_in_text", ("3.3.10",)),
    "iṣ": ("desire_in_text", ("3.3.157","3.3.158")),
    "rabh": ("onset_in_text", ()),
}
_READING_OBJECTS = frozenset({"grantha","pustaka","patra","veda"})
_GIFTS = frozenset({"dhana","patra","phala","pustaka"})
_OBJECTS={"document":_READING_OBJECTS,"gift":_GIFTS,"food":frozenset({"phala","anna"})}
_MATRIX_ACTION={"gam":"go","iṣ":"want","rabh":"begin"}
_ACTORS = frozenset({"rāma","sītā","bāla","bālā","devadatta","asmad","yuṣmad"})
_GOALS = frozenset({"grāma","gṛha"})
_NOUNS = {"grantha":"a_m","veda":"a_m","dhana":"a_n","anna":"a_n",
          "bāla":"a_m","bālā":"ā_f","devadatta":"a_m"}


@lru_cache(maxsize=1)
def _finite():
    registry={"schema":"scl.inflection-input.rc4/1","verbs":[
        {"root":"gam","stems":{"active":{"present":"gaccha"}}},
        {"root":"iṣ","stems":{"active":{"present":"iccha"}}},
        {"root":"rabh","stems":{"middle":{"present":"ārabha"}}},
    ]}
    return {r["surface"]:r for r in compile_registry(registry) if r["system"]=="laṭ"}


def is_infinitive_token(word):
    return word in _INFS


def _need(ok, why):
    if not ok:
        raise ValueError(why)


def _nouns(word):
    if word in PRONOUNS:
        lemma,person,number=PRONOUNS[word]
        return [{"lemma":lemma,"puruṣa":person,"vacana":number,"vibhakti":"prathamā"}]
    items=nominal_analyses(word,_NOUNS)
    if word.endswith("ṃ"):
        items+=nominal_analyses(word[:-1]+"m",_NOUNS)
    return list({(n["lemma"],n["vibhakti"],n["vacana"]):{**n,"puruṣa":"prathama"}
                 for n in items}.values())


def analyze_infinitival(spans, words):
    """Process one explicit governing verb plus one lexical infinitive."""
    infs=[(i,_INFS[w]) for i,w in enumerate(words) if w in _INFS]
    finite=[(i,_finite()[w]) for i,w in enumerate(words) if w in _finite()]
    _need(len(infs)==1 and len(finite)==1,"expected one admitted present governing verb and one infinitive")
    ii,(root,embedded,object_class)=infs[0]
    vi,verb=finite[0]
    matrix=verb["dhātu"]
    _need(matrix in _TUM_MODES,"infinitive relation is outside the enabled frame")
    relation,witnesses=_TUM_MODES[matrix]
    _need(matrix!="rabh" or embedded in {"write","read","eat"},
          "onset is only supported for admitted writing, reading, or eating actions")
    negation=[i for i,w in enumerate(words) if w=="na"]
    _need(not negation or negation==[vi-1],"scope of negation outside the directly marked governing clause is unsupported")

    options=[]
    for i,w in enumerate(words):
        if i in (ii,vi) or i in negation:
            continue
        local=[]
        for n in _nouns(w):
            lemma,case,num,person=(n[k] for k in ("lemma","vibhakti","vacana","puruṣa"))
            role=None
            if (case=="prathamā" and lemma in _ACTORS and
                (person,num)==(verb["puruṣa"],verb["vacana"])):
                role="actor"
            elif case=="dvitīyā":
                if lemma in _OBJECTS[object_class]:
                    role="embedded_object"
                elif matrix=="gam" and lemma in _GOALS:
                    role="matrix_goal"
            elif case=="caturthī" and embedded=="give" and lemma in _ACTORS:
                role="embedded_recipient"
            if role:
                local.append((role,{"lemma":lemma,"case":case,"number":num,"span":spans[i]}))
        _need(local,"token has no supported role in the infinitival frame")
        options.append(local)

    combinations=1
    for local in options:
        combinations*=len(local)
    _need(combinations<=1024,"infinitival role budget exceeded; no partial result")
    readings=[]
    for selected in product(*options):
        bindings=dict(selected)
        if len(bindings)!=len(selected):
            continue
        actor=bindings.get("actor")
        unknown=actor is None or actor["lemma"] in ("asmad","yuṣmad")
        roles_missing=(["actor_identity"] if unknown else []) + (
            ["embedded_object"] if "embedded_object" not in bindings else []) + (
            ["embedded_recipient"] if embedded=="give" and "embedded_recipient" not in bindings else [])
        readings.append({
            "relation":{"kind":relation,"matrix_action":_MATRIX_ACTION[matrix],
                        "embedded_action":embedded,
                        "matrix_polarity":"negated_in_text" if negation else "asserted_in_text",
                        "embedded_occurrence":"not_established",
                        "causal_link_claimed":False,
                        **({"onset_scope":"assertion_about_beginning","completion":"not_established"}
                           if matrix=="rabh" else {})},
            "finite_verb":{**verb,"span":spans[vi]},
            "infinitive":{"dhātu":root,"span":spans[ii],"affix":"tumun",
                          "independent_tense":None,
                          "lexical_basis":("prepared-base suffix attachment" if words[ii] in _INF_PROVENANCE
                                           else "listed form, not productive derivation"),
                          **({"formation":_INF_PROVENANCE[words[ii]].copy()} if words[ii] in _INF_PROVENANCE else {})},
            "actor_link":{"kind":"shared_actor_in_admitted_frame","role":"actor",
                          "identity_verified":False},
            "bindings":bindings,"negation":spans[negation[0]] if negation else None,
            "missing_roles":roles_missing,
            "questions":[{"role":r,"question":{"actor_identity":"Who is the shared actor?",
                           "embedded_object":{"write":"What is to be written?","eat":"What is to be eaten?"}.get(embedded,"What is read or given?"),
                           "embedded_recipient":"Who is to receive it?"}[r]} for r in roles_missing],
            **({"decision_basis":{"kind":"SCL-local governing verb frame","source":
                "https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_XIII"}}
                if matrix=="rabh" else {}),
            "rule_witnesses":[{"sutra":r,"source":f"https://www.sanskritlibrary.org/grammatical/data/A.{r}.html",
                               "scope":"local infinitival construction; no event inference"} for r in witnesses],
        })
        _need(len(readings)<=128,"infinitival reading budget exceeded; no partial result")
    _need(readings,"no complete assignment within the supported infinitival frame")
    return {"construction":"infinitival_relation","readings":readings}
