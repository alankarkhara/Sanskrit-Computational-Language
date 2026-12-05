"""Controlled English ingress for RC3's two-person give-and-read fragment."""
import re
from grammar.sentence import ROLE_SUTRA
from core080.sequence104 import compile_sequence

PEOPLE = {"Rama": ("rāmaḥ", "rāmāya"), "Sita": ("sītā", "sītāyai")}
ROLES = {"giver": "kartā", "document": "karma", "recipient": "sampradāna", "reader": "kartā"}
QUESTIONS = {"giver": "Who gives the letter?", "document": "Which letter is being given?",
             "recipient": "Who receives the letter?", "reader": "Who reads that same letter?"}
PERSON = r"Rama|Sita|someone|they|he|she"
REQUEST = re.compile(
    rf"(?:(?P<giver>{PERSON}) gives|give) "
    rf"(?:(?:the|a) letter(?: (?P<document>\w+))?|(?P<id>\w+))"
    rf"(?: to (?P<recipient>{PERSON}|them|him|her))?"
    rf"(?:,? (?:and then|then)| and) (?:(?P<reader>{PERSON}|the recipient) reads|read) "
    rf"(?:it|that letter|the same letter)\.?", re.IGNORECASE)


def _interpret(source, documents, task_id, answers=()):
    """Rebuild each question from the original English and ordered (field, value) answers."""
    if not isinstance(source, str) or len(source) > 4096:
        raise ValueError("invalid English source")
    if not documents or any(not isinstance(k, str) or not k.isidentifier() or
                            not isinstance(v, str) for k, v in documents.items()):
        raise ValueError("invalid document registry")
    match = REQUEST.fullmatch(" ".join(source.split()))
    if match is None:
        return {"state": "unsupported", "source": source, "reason": "outside give-and-read grammar"}
    bindings = {}
    for field in ("giver", "recipient", "reader"):
        word = (match[field] or "").capitalize()
        if word in PEOPLE:
            bindings[field] = word
    oid = match["document"] or match["id"]
    if oid is not None and oid not in documents:
        return {"state": "unsupported", "source": source, "reason": "unknown document ID"}
    if oid or len(documents) == 1:
        bindings["document"] = oid or next(iter(documents))
    history = []
    supplied = iter(answers)
    for field, role in ROLES.items():
        if field == "reader" and (match["reader"] or "").lower() == "the recipient":
            bindings[field] = bindings["recipient"]
        if field in bindings:
            continue
        choices = sorted(documents if field == "document" else PEOPLE)
        question = dict(field=field, role=role, sutra=ROLE_SUTRA[role],
                        question=QUESTIONS[field], candidates=choices)
        answer = next(supplied, None)
        if answer is None:
            return dict(state="clarifying", source=source, task_id=task_id, history=history, **question)
        if not isinstance(answer, (tuple, list)) or len(answer) != 2 or answer[0] != field or answer[1] not in choices:
            raise ValueError("answer must select a listed candidate for " + field)
        bindings[field] = answer[1]
        history.append(dict(**question, answer=answer[1]))
    if list(supplied):
        raise ValueError("unsolicited clarification")
    giver, recipient = bindings["giver"], bindings["recipient"]
    if giver == recipient or bindings["reader"] != recipient:
        return dict(state="unsupported", source=source, history=history, bindings=bindings,
                    reason="RC3 requires distinct participants and the recipient as reader")
    native = (f"{PEOPLE[giver][0]} {PEOPLE[recipient][1]} patraṃ dadāti । "
              f"{PEOPLE[recipient][0]} tat patraṃ paṭhati ।")
    choice = bindings["document"] if len(documents) > 1 else None
    plan = compile_sequence(native, documents, task_id, choice)
    contract = plan["give"]["proposal"]["contract"]
    compiled = dict(giver=contract["requester"], recipient=plan["give"]["recipient"],
                    reader=plan["read"]["reader"], document=contract["object_id"])
    if compiled != bindings or plan["read"]["object_id"] != compiled["document"]:
        raise ValueError("compiled plan disagrees with clarified roles")
    return dict(state="pending_approval", source=source, task_id=task_id, history=history,
                bindings=bindings, native_source=native, plan=plan)

def review_english(source, documents, task_id, answers=()):
    """Replay user turns, retaining the active question until a valid answer arrives."""
    if not isinstance(source, str):
        raise ValueError("English source must be text")
    if not isinstance(documents, dict) or not documents or any(
            not isinstance(k, str) or not k.isidentifier() or not isinstance(v, str)
            for k, v in documents.items()):
        raise ValueError("invalid document registry")
    active = source
    selections = []
    transcript = []
    repaired = False
    turns = iter(answers)
    end = object()
    feedback = None
    while True:
        if len(active) <= 4096:
            review = _interpret(active, documents, task_id, selections)
        else:
            review = {"state": "unsupported", "reason": "English request exceeds 4096 characters"}
        if review["state"] == "unsupported":
            review = dict(state="clarifying", field="request", reason=review["reason"],
                          question="Can you restate the give-and-read instruction, or cancel?",
                          example="Sita gives the letter to Rama, then the recipient reads it.",
                          document_ids=sorted(documents))
        turn = next(turns, end)
        if turn is end:
            if repaired or review.get("field") == "request":
                review.update(source=source, active_source=active, task_id=task_id,
                              turns=list(transcript))
            if feedback:
                review["feedback"] = feedback
            return review
        if (not isinstance(turn, (tuple, list)) or len(turn) != 2 or
                not all(isinstance(part, str) for part in turn)):
            raise ValueError("each dialogue turn must be a field and a text answer")
        field, value = turn
        transcript.append([field, value])
        feedback = None
        if field == "cancel" and value == "cancel":
            if next(turns, end) is not end:
                raise ValueError("cancelled dialogue is closed")
            return dict(state="cancelled", source=source, active_source=active,
                        task_id=task_id, turns=transcript)
        if field == "request":
            repaired = True
            if value.strip():
                active = value
                selections = []
            else:
                feedback = "Enter the replacement request or cancel."
        elif review["state"] == "pending_approval":
            raise ValueError("instruction already resolved; replace the request to revise it")
        elif field == review["field"] and value in review.get("candidates", ()):
            selections.append((field, value))
        else:
            repaired = True
            feedback = "Answer the current question, revise the request, or cancel."
