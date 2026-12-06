"""Curated Sanskrit workflow vocabulary; words themselves grant no capability."""
from __future__ import annotations
from copy import deepcopy

SCHEMA="scl.workflow-vocabulary.rc4/1"
META={
 "send": ("dadāti","typed_dispatch"),
 "receive": ("paṭhati","analysis_only"),
 "read": ("paṭhati","typed_read"),
 "write": ("paṭhati","analysis_only"),
 "verify": ("paṭhati","analysis_only"),
 "approve": ("paṭhati","authority_language"),
 "decline": ("paṭhati","authority_language"),
 "schedule": (None,"planning_language"),
 "cancel": ("paṭhati","planning_language"),
 "retry": (None,"planning_language"),
}
APPROVAL_FORMS={
    # Local controlled passive/gerundive contrasts; no free inflection.
    "anumoditam":("approval_report","passive_participle","past"),
    "anumodayitavyam":("approval_obligation","gerundive","unspecified"),
}

def _records():
    from .workflow_noun_data_rc4 import NOUN_RECORDS, PHRASE_RECORDS
    from .workflow_verb_data_rc4 import VERB_RECORDS
    return NOUN_RECORDS,VERB_RECORDS,PHRASE_RECORDS

def vocabulary():
    nouns,verbs,phrases=_records()
    return dict(schema=SCHEMA,nouns=deepcopy(nouns),verbs=deepcopy(verbs),phrases=deepcopy(phrases),
                execution={op:mode for op,(_,mode) in META.items()},
                authority_boundary="No lexical term, clause, or report constitutes an approval or a grant.")

def noun_declarations():
    nouns,_,_=_records()
    return {n["lemma"]:n["paradigm"] for n in nouns if n["paradigm"] is not None}

def predicate_metadata():
    _,verbs,_=_records()
    return {r["predicate"]:{**r,"frame":META[r["operation"]][0],"execution_class":META[r["operation"]][1]}
            for r in verbs}

def analysis_profiles():
    """Controlled bundled readings. Omits forms with no declared grammar path."""
    values=[]
    for predicate,record in predicate_metadata().items():
        concept=record["operation"]
        present=record["forms"] if record["parse_supported"] or concept in ("verify","schedule","retry") else []
        specs=[(form,"laṭ","present","indicative","statement") for form in present]
        specs.extend((form,"loṭ","unspecified","imperative","directive") for form in record.get("imperative_forms",[]))
        specs.extend((form,"lṛṭ","future","indicative","statement") for form in record.get("future_forms",[]))
        for form,lakara,tense,mood,force in specs:
            values.append((tuple(form.split()),dict(surface=form,predicate=predicate,dhātu=record["dhātu"],
                          vacana="ekavacana",puruṣa="prathama",lakāra=lakara,pada=record.get("pada"),tense=tense,
                          mood=mood,force=force,workflow_concept=concept,execution_class=record["execution_class"],
                          witnesses=[{"basis":record["form_evidence"].get(form,"controlled-form"),
                            "sources":record["sources"],"sense_note":record["sense_note"]}])))
    approver=next((r for r in predicate_metadata().values() if r["operation"]=="approve"),None)
    if approver:
        for form,(force,mood,tense) in APPROVAL_FORMS.items():
            values.append(((form,),dict(surface=form,predicate=approver["predicate"],dhātu=approver["dhātu"],
              vacana="ekavacana",puruṣa=None,lakāra=None,tense=tense,mood=mood,force=force,
              workflow_concept="approve",execution_class="authority_language",
              witnesses=[{"basis":"selected controlled neuter singular decision phrase, not general passive morphology",
                           "sources":approver["sources"]+([{"title":"Mahābhārata 5.192.3, neuter anumoditam",
                              "url":"https://enjoylearningsanskrit.com/scriptures/mahabharata/book-5/chapter-192/verse-3/","kind":"primary-text"}]
                            if force=="approval_report" else [{"title":"Whitney §1051, causative gerundive pattern",
                              "url":"https://en.wikisource.org/wiki/Page:Sanskrit_Grammar_by_Whitney_p1.djvu/413","kind":"grammar"}]),
                           "meaning":"a decision report or obligation is not verified authority"}])))
    return values

def main():
    import json
    print(json.dumps(vocabulary(),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
