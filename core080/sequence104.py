"""Two-clause transfer and dependent read in a fresh synthetic mailbox."""
import unicodedata
from core080.operational_rules import apply_rule
from core080 import transfer103 as transfer
from core080.grounded089 import signature_ok


def compile_sequence(source, documents, task_id, choice=None):
    normalized = unicodedata.normalize("NFC", source)
    give, read = normalized.rstrip().removesuffix("।").split("।")
    _, packet = transfer.review(give.strip(), documents, task_id, choice)
    words = read.split()
    if len(words) != 4 or words[-1] != "paṭhati":
        raise ValueError("expected a singular reading clause")
    # The demonstrative must directly precede its noun; accept either NP order.
    start = words.index("tat")
    if start >= 2 or words[start+1] not in ("patram", "patraṃ"):
        raise ValueError("expected the anaphoric phrase tat patram")
    simple = [("patram" if w == "patraṃ" else w) for w in words if w != "tat"]
    grammar = transfer.parse_sentence(" ".join(simple), morphology=transfer.MorphologyEngine(transfer.LEXICON))
    readers = []
    for analysis in grammar["payload"]["analyses"]:
        roles = {n["role"]:n for n in analysis["nominals"]}
        if (set(roles) == {"kartā","karma"} and roles["karma"]["lemma"] == "patra"
                and roles["kartā"]["lemma"] in transfer.PEOPLE):
            readers.append(transfer.PEOPLE[roles["kartā"]["lemma"]])
    if readers != [packet["recipient"]]:
        raise ValueError("dependent reader must be the recipient")
    oid = packet.get("proposal", {}).get("contract", {}).get("object_id")
    return dict(schema="scl.sequence/1", source=source, give=packet,
                read=dict(grammar=grammar, reader=readers[0], object_id=oid,
                          object_type="UTF8Document", depends_on="give.receipt.document"))


def run(plan, documents, policy, signatures, owner_keys, authority):
    """Compute one isolated run. The returned mailbox is the synthetic effect."""
    give = plan["give"]
    if plan != compile_sequence(plan["source"], documents, give["task_id"], give["choice"]):
        raise ValueError("plan mismatch")
    if give["state"] != "proposed":
        raise ValueError("unresolved document")
    giver = give["proposal"]["contract"]["requester"]
    if not signature_ok(authority, ["sequence policy",plan,policy], signatures["policy"]):
        raise ValueError("invalid policy signature")
    if not signature_ok(owner_keys[giver], ["sequence approval",plan], signatures["sequence"]):
        raise ValueError("invalid sequence approval")
    mailbox = {}
    try:
        delivery = transfer.execute(give, documents, signatures, owner_keys, authority,
                                    set(map(tuple, policy["deliver"])), mailbox)
    except ValueError as exc:
        return dict(give=dict(status="failed", reason=str(exc)), read=dict(status=apply_rule("read_status",delivered=False,permitted=False)), mailbox={})
    receipt = delivery["receipt"]
    reader = plan["read"]["reader"]
    oid = receipt["document"]
    if not apply_rule("delivery_binding",karma=plan["read"]["object_id"],sampradāna=reader,
                      receipt_object=oid,receipt_recipient=receipt["recipient"]):
        raise ValueError("receipt does not satisfy read dependency")
    entry = mailbox[receipt["task"]]
    entry["document"] = oid
    read = dict(reader=reader, document=oid, status=apply_rule("read_status",delivered=True,permitted=[reader,oid] in policy["read"]))
    if read["status"]=="completed":
        read.update(status="completed", text=entry["text"])
    return dict(give=dict(status="completed", evidence=delivery), read=read, mailbox=mailbox)
