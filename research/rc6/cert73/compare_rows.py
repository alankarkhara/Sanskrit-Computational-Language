"""Compare immutable source identities and statuses; no denominator laundering."""
import collections
import json
import sys
from pathlib import Path

def load(path):
    items = {}
    for line in Path(path).read_text().splitlines():
        row = json.loads(line)
        key = (row["group"], row["source_row"])
        if key in items:
            raise ValueError(f"duplicate corpus row: {key}")
        if row["status"] not in {"exact", "mismatch", "matcher_gap"}:
            raise ValueError(row)
        if bool(row["candidates"]) != (row["status"] != "matcher_gap"):
            raise ValueError(row)
        items[key] = row
    return items

def compare(before, after):
    old, new = load(before), load(after)
    if set(old) != set(new) or len(old) != 1613:
        raise ValueError("corpus identity or denominator changed")
    groups = {}
    transitions = collections.Counter()
    changed = []
    for key in sorted(old):
        a, b = old[key], new[key]
        group = groups.setdefault(key[0], {"before": collections.Counter(), "after": collections.Counter()})
        group["before"][a["status"]] += 1
        group["after"][b["status"]] += 1
        if a["status"] == "exact" and b["status"] != "exact":
            raise ValueError(f"exact-match regression: {key}")
        if a["status"] != "matcher_gap" and b["status"] == "matcher_gap":
            raise ValueError(f"candidate regression: {key}")
        if not set(a["candidates"]).issubset(b["candidates"]):
            raise ValueError(f"baseline candidate removed: {key}")
        transitions[(a["status"], b["status"])] += 1
        if a["status"] != b["status"]:
            changed.append({"before": a["status"], **b})
    return {"schema": "SCL-CERT73-row-audit-v1", "rows": len(old), "groups": groups,
            "transitions": {f"{a}->{b}": n for (a,b),n in transitions.items()},
            "changed_rows": changed, "remaining_matcher_gaps": [r for r in new.values() if r["status"] == "matcher_gap"]}

if __name__ == "__main__":
    print(json.dumps(compare(*sys.argv[1:]), ensure_ascii=False, indent=2))
