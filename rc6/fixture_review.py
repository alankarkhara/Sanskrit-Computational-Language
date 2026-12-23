"""CERT58 proposal audit; never substitutes candidate results in RG03.

Source-backed developer proposals and independently approved normative fixtures
are distinct. This module does not issue approval or authorize release.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "research/rc6/cert58/fixture-proposals.json"
RESULT = re.compile(r"\btest ([\w:]+) \.\.\. (ok|FAILED|ignored)\s*$")

def audit(register, source_root, transcript):
    if register["status"] != "proposal_only":
        raise ValueError("This audit accepts proposals only, not approvals")
    baseline_ids = register["baseline_open_ids"]
    if len(baseline_ids) != register["historical_baseline_open"] or len(set(baseline_ids)) != len(baseline_ids):
        raise ValueError("Inconsistent frozen open-ID count")
    if register["historical_baseline_pass"] + len(baseline_ids) != register["historical_denominator"]:
        raise ValueError("Historical denominator mismatch")
    for path, spec in register["frozen_prefixes"].items():
        root = Path(source_root).resolve()
        source = (root / path).resolve()
        if not source.is_relative_to(root):
            raise ValueError("Source path escapes root")
        original = source.read_bytes()[:spec["bytes"]]
        if len(original) != spec["bytes"] or hashlib.sha256(original).hexdigest() != spec["sha256"]:
            raise ValueError("Frozen test prefix changed: " + path)
    statuses = {}
    for line in transcript.splitlines():
        m = RESULT.search(line)
        if m:
            statuses.setdefault(m.group(1), set()).add(m.group(2))
    proposals = []
    seen = set()
    for row in register["proposals"]:
        original = row["original"]
        tests = row["candidate_tests"]
        if original not in baseline_ids or original in seen or not tests or len(set(tests)) != len(tests):
            raise ValueError("Invalid proposal identity: " + original)
        if original in tests or not row["sources"] or not row["rationale"] or row["review_status"] != "pending_independent_review":
            raise ValueError("Invalid proposal provenance: " + original)
        seen.add(original)
        result = {test: sorted(statuses.get(test, set())) for test in tests}
        proposals.append({"original": original, "candidate_results": result,
                          "candidate_pass": all(v == ["ok"] for v in result.values()),
                          "independently_approved": False})
    return {"historical_baseline_pass": register["historical_baseline_pass"],
            "historical_denominator": register["historical_denominator"],
            "proposals": proposals,
            "candidate_pass_count": sum(p["candidate_pass"] for p in proposals),
            "unproposed_open_ids": sorted(set(baseline_ids)-seen),
            "independent_approvals": 0,
            "normative_gate_authorized": False,
            "historical_score_adjusted": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=ROOT)
    parser.add_argument("--register", type=Path, default=REGISTER)
    parser.add_argument("--transcript", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = audit(json.loads(args.register.read_text()), args.source_root, args.transcript.read_text())
    content = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(content)
    else:
        print(content, end="")

if __name__ == "__main__":
    main()
