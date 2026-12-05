"""Bounded Sanskrit transfer into an in-memory recipient mailbox."""
import unicodedata
from grammar.sentence import parse_sentence
from morphology import MorphologyEngine
from core080.agents084 import sha
from core080.grounded089 import signature_ok
from core080.unified094 import Kernel

PEOPLE = {"rāma": "Rama", "sītā": "Sita"}
LEXICON = {"rāma": "a_m", "sītā": "ā_f", "patra": "a_n"}


def review(source, documents, task_id, choice=None):
    """documents is the trusted local letter registry, mapping IDs to UTF-8 text."""
    if not documents or any(not isinstance(k, str) or not k.isidentifier()
                            or type(v) is not str for k, v in documents.items()):
        raise ValueError("invalid document registry")
    words = unicodedata.normalize("NFC", source).split()
    if len(words) != 4 or words[-1] != "dadāti":
        raise ValueError("expected three singular nominals and final dadāti")
    # License this one contextual spelling; retain the original in the review.
    normalized = ["patram" if w == "patraṃ" else w for w in words]
    parsed = parse_sentence(" ".join(normalized), morphology=MorphologyEngine(LEXICON))
    candidates = []
    for analysis in parsed["payload"]["analyses"]:
        roles = {n["role"]: n for n in analysis["nominals"]}
        if set(roles) != {"kartā", "karma", "sampradāna"}:
            continue
        if any(n["vacana"] != "ekavacana" for n in roles.values()):
            continue
        if (roles["karma"]["lemma"] == "patra" and
                all(roles[r]["lemma"] in PEOPLE for r in ("kartā", "sampradāna"))):
            candidates.append(roles)
    if len(candidates) != 1:
        raise ValueError("expected one licensed role assignment")
    roles = candidates[0]
    giver = PEOPLE[roles["kartā"]["lemma"]]
    recipient = PEOPLE[roles["sampradāna"]["lemma"]]
    if giver == recipient:
        raise ValueError("self-delivery outside fragment")
    fields = dict(requester=giver, executor="Courier", operation="prakāśaya",
                  object_type="UTF8Document", result_type="DeliveryReceipt",
                  effect="bāhya", constraints=[], permission="external_requires_approval")
    ids = sorted(documents)
    if len(ids) == 1:
        if choice is not None:
            raise ValueError("unsolicited clarification")
        fields["object_id"] = ids[0]
    kernel = Kernel(task_id, giver, {giver:"manuṣya", recipient:"manuṣya", "Courier":"abhikartṛ"},
                    dict.fromkeys(ids, "UTF8Document"), fields)
    if len(ids) > 1:
        kernel.ask("Courier")
        if choice is not None:
            if choice not in ids:
                raise ValueError("unknown clarification choice")
            kernel.answer(giver, {"object_id": choice})
    packet = dict(source=source, grammar=parsed, roles=roles, recipient=recipient,
                  candidates=ids, choice=choice, task_id=task_id)
    if kernel.state == "clarifying":
        return kernel, dict(packet, state="clarifying", question="Which letter?", events=kernel.session.events)
    proposal = kernel.propose()
    oid = proposal["contract"]["object_id"]
    return kernel, dict(packet, state="proposed", proposal=proposal, document_digest=sha(documents[oid]))


def execute(packet, documents, approvals, owner_keys, authority_key, allowed, mailbox):
    """Caller supplies trusted public keys, grant policy, and a single-process mailbox."""
    kernel, original = review(packet["source"], documents, packet["task_id"], packet["choice"])
    if original != packet or packet["state"] != "proposed":
        raise ValueError("unresolved or altered review")
    c = kernel.session.contract
    route = (c["requester"], packet["recipient"], c["object_id"])
    if route not in allowed:
        raise ValueError("route prohibited")
    for purpose, key in (("owner", owner_keys[c["requester"]]), ("grant", authority_key)):
        if not signature_ok(key, [purpose, packet], approvals[purpose]):
            raise ValueError("invalid " + purpose)
    kernel.approve(c["requester"])
    kernel.begin("Courier", dict(authorized=True, contract_hash=sha(c), executor="Courier", allowed_effect="bāhya"))
    text = documents[c["object_id"]]
    receipt = dict(task=kernel.task_id, giver=route[0], recipient=route[1], document=route[2],
                   content_digest=sha(text), review_digest=sha(packet))
    kernel.finish("Courier", dict(status="success", receipt=receipt),
                  dict(verified=True, contract_hash=sha(c), receipt_digest=sha(receipt)))
    if kernel.task_id in mailbox:
        raise ValueError("task already delivered")
    mailbox[kernel.task_id] = dict(recipient=route[1], text=text)
    return dict(receipt=receipt, certificate=kernel.certificate())


def replay(packet, documents, approvals, owner_keys, authority_key, allowed, result, mailbox):
    simulated = {}
    rebuilt = execute(packet, documents, approvals, owner_keys, authority_key, allowed, simulated)
    return rebuilt == result and mailbox.get(packet["task_id"]) == simulated[packet["task_id"]]
