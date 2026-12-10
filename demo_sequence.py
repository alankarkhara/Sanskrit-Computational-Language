import argparse
import json
from pathlib import Path
from core080.grounded089 import Ed25519PrivateKey, pubkey, sign
from core080.sequence104 import compile_sequence, run

SOURCE = "sītā rāmāya patraṃ dadāti । rāmaḥ tat patraṃ paṭhati ।"
DOCS = dict(letterA="Identical letter.", letterB="Identical letter.")
POLICY = dict(deliver=[["Sita","Rama",oid] for oid in DOCS], read=[["Rama","letterA"]])


def record(oid, owner, authority, policy=POLICY):
    pending = compile_sequence(SOURCE, DOCS, "delivery")
    plan = compile_sequence(SOURCE, DOCS, "delivery", oid)
    signatures = dict(owner=sign(owner, ["owner",plan["give"]]),
                      grant=sign(authority, ["grant",plan["give"]]),
                      sequence=sign(owner, ["sequence approval",plan]),
                      policy=sign(authority, ["sequence policy",plan,policy]))
    keys = {"Sita":pubkey(owner)}
    result = run(plan, DOCS, policy, signatures, keys, pubkey(authority))
    return dict(pending=pending, plan=plan, documents=DOCS, policy=policy,
                signatures=signatures, owner_keys=keys, authority=pubkey(authority), result=result)


def replay(e):
    plan = e["plan"]
    pending = compile_sequence(plan["source"], e["documents"], plan["give"]["task_id"])
    return pending == e["pending"] and e["result"] == run(plan, e["documents"], e["policy"],
        e["signatures"], e["owner_keys"], e["authority"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path, nargs="+")
    for path in parser.parse_args().record:
        e = json.loads(path.read_text())
        if not replay(e):
            raise SystemExit(f"{path}: replay mismatch")
        print(path.name, e["result"]["give"]["status"], e["result"]["read"])
