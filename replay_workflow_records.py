"""Replay saved records using the separately provided context and public keys."""
import json
import sys
from pathlib import Path
from core080.rc3 import replay_workflow

if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv)>1 else "workflow_results")
    keys = json.loads((folder/"trusted_public_keys.json").read_text())
    records = json.loads((folder/"records.json").read_text())
    contexts = json.loads((folder/"trusted_contexts.json").read_text())
    if set(records) != {"allowed","last_read_denied"} or set(records) != set(contexts):
        raise SystemExit("Incomplete record set")
    for name, record in records.items():
        if not replay_workflow(record,contexts[name],keys["owners"],keys["authority"]):
            raise SystemExit("Replay failed for "+name)
        print(name, "verified", [e["status"] for e in record["events"]])
