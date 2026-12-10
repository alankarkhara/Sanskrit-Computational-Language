"""Generate or independently replay one self-contained synthetic transcript."""
import json
import sys
from pathlib import Path
from core080.transfer103 import review, execute, replay
from core080.grounded089 import Ed25519PrivateKey, pubkey, sign


def example():
    owner = Ed25519PrivateKey.generate()
    authority = Ed25519PrivateKey.generate()
    documents = {"letterA": "First letter", "letterB": "Second letter"}
    source = "rāmaḥ sītāyai patraṃ dadāti"
    _, pending = review(source, documents, "demo")
    _, packet = review(source, documents, "demo", "letterB")
    approvals = {"owner": sign(owner, ["owner", packet]), "grant": sign(authority, ["grant", packet])}
    keys = {"Rama": pubkey(owner)}
    route = [("Rama", "Sita", "letterB")]
    mailbox = {}
    result = execute(packet, documents, approvals, keys, pubkey(authority), route, mailbox)
    return dict(pending=pending, packet=packet, documents=documents, approvals=approvals,
                owner_keys=keys, authority_key=pubkey(authority), allowed=route, result=result, mailbox=mailbox)


def verify(e):
    p = e["packet"]
    _, pending = review(p["source"], e["documents"], p["task_id"])
    return pending == e["pending"] and replay(p, e["documents"], e["approvals"], e["owner_keys"],
        e["authority_key"], set(map(tuple, e["allowed"])), e["result"], e["mailbox"])


if __name__ == "__main__":
    if len(sys.argv) == 2:
        if not verify(json.loads(Path(sys.argv[1]).read_text())):
            raise SystemExit("Replay mismatch")
        print("Verified morphology, clarification, signatures, contract, receipt and mailbox")
    else:
        print(json.dumps(example(), ensure_ascii=False, indent=2))
