"""Fixed-denominator CERT74 Vedic route gate; not a normative certificate."""
import collections
import json
from pathlib import Path
import sys

CERT73 = Path(__file__).resolve().parents[1] / "cert73"
sys.path.insert(0, str(CERT73))
from compare_rows import compare, load

ALLOWED_SCOPES = {"cert73", "source_transliteration_repair_candidate",
                  "edition_root_candidate", "vedic_lexical_or_secondary_candidate"}

def verify(before, after):
    result = compare(before, after)
    old, new = load(before), load(after)
    for k, row in new.items():
        scope = row["candidate_scope"]
        if scope not in ALLOWED_SCOPES:
            raise ValueError("unknown scope")
        if scope != "cert73" and old[k]["status"] != "matcher_gap":
            raise ValueError("extension outside unresolved input")
        if row["status"] == "matcher_gap" or row["unique_output_count"] <= 0:
            raise ValueError("unresolved or empty derivation")
        if bool(row["exact_candidates"]) != (row["status"] == "exact"):
            raise ValueError("exact-match evidence inconsistent")
        if scope != "cert73":
            outputs = row["new_route_outputs"]
            if len(set(outputs)) != row["unique_output_count"]:
                raise ValueError("missing output evidence")
    scopes = collections.Counter((r["candidate_scope"], r["status"]) for r in new.values())
    result["candidate_scope_counts"] = {f"{s}:{t}": n for (s,t),n in scopes.items()}
    result["all_rows_have_outputs"] = True
    result["candidate_coverage"] = {"numerator": len(new), "denominator": len(old)}
    result["exact_coverage"] = {"numerator": sum(r["status"] == "exact" for r in new.values()),
                                "denominator": len(old)}
    result["normative_certification"] = False
    result["production_authorization"] = False
    return result

if __name__ == "__main__":
    print(json.dumps(verify(*sys.argv[1:]), ensure_ascii=False, indent=2))
