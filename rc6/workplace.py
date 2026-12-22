"""Opt-in, read-only review facade for unmodified workplace prose."""
from rc5.runtime import analyze_prose
from rc6.review import review, Document
from rc6.workflow import analyze as analyze_workflow, Person
from rc6.clause import Entity, analyze_english
from rc6.clause_c3 import analyze_english as analyze_english_c3
from rc6.clause_c5 import analyze_english as analyze_english_c5


def analyze_workplace(packet, documents, *, session, snapshot, people=()):
    """Maintain native precedence and preserve the RC5 fallback report exactly.

    Workplace evidence is supplied independently by the host. A recognized
    reference does not mean the remaining prose was understood.
    """
    baseline = analyze_prose(packet)
    if baseline["mode"] != "ordinary_prose":
        return {"route": "rc5", "rc5_report": baseline, "reference_review": None}
    documents = tuple(documents)
    people = tuple(people)
    workflow = analyze_workflow(packet["source"], documents, people, session=session, snapshot=snapshot)
    if workflow["status"] != "unsupported":
        return {"route": "rc6_workflow_review", "rc5_report": baseline,
                "reference_review": None, "workflow_review": workflow}
    clause_entities = [Entity(r.key, "document", r.aliases, r.provenance) for r in documents
                       if isinstance(r, Document)] + [Entity(r.key, "person", r.aliases, r.provenance)
                       for r in people if isinstance(r, Person)]
    clause = (analyze_english(packet["source"], clause_entities, session=session, snapshot=snapshot)
              if all(isinstance(r, Document) for r in documents) and all(isinstance(r, Person) for r in people) else {})
    if clause.get("status") in ("represented", "needs_confirmation"):
        return {"route": "rc6_clause_review", "rc5_report": baseline,
                "reference_review": None, "clause_review": clause}
    c3 = (analyze_english_c3(packet["source"], clause_entities, session=session, snapshot=snapshot)
          if all(isinstance(r, Document) for r in documents) and all(isinstance(r, Person) for r in people) else {})
    if c3.get("status") in ("represented", "needs_confirmation"):
        return {"route": "rc6_c3_clause_review", "rc5_report": baseline,
                "reference_review": None, "clause_review": c3}
    c5 = (analyze_english_c5(packet["source"], clause_entities, session=session, snapshot=snapshot)
          if all(isinstance(r, Document) for r in documents) and all(isinstance(r, Person) for r in people) else {})
    if c5.get("status") in ("represented", "needs_confirmation"):
        return {"route": "rc6_c5_clause_review", "rc5_report": baseline,
                "reference_review": None, "clause_review": c5}
    candidate = review(packet["source"], documents, session=session, snapshot=snapshot)
    return {"route": "rc5" if candidate["status"] == "unverified_fallback" else "rc6_reference_review",
            "rc5_report": baseline, "reference_review": candidate}
