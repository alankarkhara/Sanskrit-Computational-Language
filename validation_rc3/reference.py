"""Finite reference semantics. No SCL code, output, or signing dependencies."""
from itertools import permutations, product

DOCS = {"letterA": "Identical letter.", "letterB": "Identical letter."}
DIRECTIONS = [
    ("Sita", "Rama", "sītā", "rāmāya", "rāmaḥ"),
    ("Rama", "Sita", "rāmaḥ", "sītāyai", "sītā"),
]


def scenarios():
    for giver, recipient, subject, dative, reader in DIRECTIONS:
        for order, words in enumerate(permutations((subject, dative, "patraṃ"))):
            source = " ".join(words) + " dadāti । " + reader + " tat patraṃ paṭhati ।"
            for bits in product((False, True), repeat=4):
                permissions = {oid: dict(deliver=bits[i*2], read=bits[i*2+1])
                               for i, oid in enumerate(DOCS)}
                for choice in DOCS:
                    yield dict(giver=giver, recipient=recipient, source=source, order=order,
                               permissions=permissions, choice=choice)


def expected(case):
    # Roles are assigned by construction from the labelled inflections, before permutation.
    oid = case["choice"]
    receiver = case["recipient"]
    rights = case["permissions"][oid]
    result = dict(giver=case["giver"], recipient=receiver, reader=receiver, object=oid,
                  read_object=oid, give="failed", read={"status":"blocked"}, receipt=None, mailbox={})
    if rights["deliver"]:
        result.update(give="completed", receipt=dict(giver=case["giver"], recipient=receiver, document=oid),
                      mailbox={"delivery":dict(recipient=receiver, document=oid, text=DOCS[oid])})
        result["read"] = dict(reader=receiver, document=oid, status="denied")
        if rights["read"]:
            result["read"].update(status="completed", text=DOCS[oid])
    return result


def pending():
    return dict(state="clarifying", candidates=sorted(DOCS), bound=None, has_proposal=False,
                execution="unresolved document")
