"""Score reviewer-authored JSONL against the frozen RC3 fragment."""
import json
import sys
from pathlib import Path
from core080.transfer103 import review


def score(case):
    try:
        k, p = review(case["sentence"], case["documents"], "evaluation", case.get("choice"))
    except ValueError:
        return {"state": "rejected"}
    return {"state": p["state"], "giver": k.session.contract["requester"],
            "recipient": p["recipient"], "document": k.session.contract.get("object_id")}


if __name__ == "__main__":
    cases = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines() if line.strip()]
    if not cases:
        raise SystemExit("Empty evaluation")
    matches = []
    for case in cases:
        observed = score(case)
        matches.append(case["expected"] == observed)
        print(json.dumps({"sentence": case["sentence"], "observed": observed, "match": matches[-1]}, ensure_ascii=False))
    print(f"{sum(matches)}/{len(matches)} exact")
    sys.exit(0 if all(matches) else 1)
