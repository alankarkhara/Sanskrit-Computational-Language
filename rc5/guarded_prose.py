"""Review-only prose controller. Language-model text is not sender confirmation."""
from copy import deepcopy

from rc5 import e446_hybrid as hybrid
from rc5.clarification_display import render_question
from rc5.e436_semantics import digest


def interpret_guarded_prose(packet, ordinary_backend, *, session, records=(),
                            anchor=None, controller_pub=None, public_context=None):
    """Use the native clarification state for admitted whole communications.

    The caller supplies its current session and authoritative history. Only
    existing controller-confirmed records are accepted; no model answer is
    elevated to a record. An application must keep its trusted history head
    separately in order to prevent rollback to an old valid history.
    This function is review-only and does not grant permission or execute.
    """
    if type(session) is not str or not session or type(records) not in (list, tuple):
        raise ValueError("session and confirmation history required")
    records = deepcopy(list(records))
    if anchor is None:
        if records:
            raise ValueError("trusted confirmation head required")
        anchor = digest([])
    if digest(records) != anchor or (records and controller_pub is None):
        raise ValueError("confirmation history does not match trusted context")

    report = hybrid.analyze(packet)
    result = dict(report=report, advisory=None, backend_called=False,
                  question=None, candidate=None, status="unverified_advisory",
                  authorized=False, executed=False)

    if report["mode"] == "full_scl" and report["whole_review"]["route"] == "communication":
        # The native verifier binds the records to the session, source/context
        # premise, current question and allowed exact structured answer.
        q = hybrid.resume(packet, session, records, anchor, controller_pub)
        if q["status"] == "question":
            candidates = report["whole_review"]["review"].get("candidates", [])
            result.update(status="needs_confirmation", question={
                "field": q["field"],
                "display_text": render_question(q, candidates),
                "options": deepcopy(q["options"]),
            })
        elif q["status"] == "unique_candidate":
            result.update(status="confirmed_interpretation" if records else "unique_interpretation",
                          candidate=deepcopy(q["candidate"]))
        else:
            result.update(status="unresolved_interpretation")
        return result

    if records:
        raise ValueError("this route cannot carry whole-source confirmations")
    if report["mode"] == "full_scl":
        result.update(status="review_only")
        return result

    # A grounded island is not enough to confirm mixed prose. For ordinary
    # and hybrid inputs preserve the existing transport and advisory behavior.
    advisory = hybrid.interpret(packet, ordinary_backend, public_context=public_context)
    result.update(advisory=advisory["advisory"], backend_called=advisory["backend_called"],
                  status=("unverified_advisory" if advisory["advisory_status"] == "unverified"
                          else "advisory_unavailable"))
    if "error" in advisory:
        result["error"] = advisory["error"]
    return result
