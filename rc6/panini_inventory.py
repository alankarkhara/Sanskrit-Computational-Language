"""Reference-only coverage census. No new grammar is claimed by importing IDs."""
from collections import Counter
import argparse
import csv
import json
from pathlib import Path
import re

EDITION_ID = re.compile(r"[1-8]\.[1-4]\.[1-9][0-9]*")
GRETiL_NUMBER = re.compile(r"\bPS_([1-8]),([1-4])\.([1-9][0-9]*)\b")
ROOT = Path(__file__).resolve().parents[1]


def ids_from_reference(data):
    found = [".".join(groups) for groups in GRETiL_NUMBER.findall(data)]
    if not found or len(set(found)) != len(found):
        raise ValueError("Edition input is empty or has duplicate rule numbers; inspect source")
    return found


def inventory(registry, edition_ids=None):
    with open(registry, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    ids = [r["sutra_id"] for r in rows]
    if not ids or len(ids) != len(set(ids)) or not all(EDITION_ID.fullmatch(x) for x in ids):
        raise ValueError("Expected a nonempty register with unique valid sūtra IDs")
    result = {"reference_rows": len(rows),
              "classifications": dict(sorted(Counter(r["classification"] for r in rows).items())),
              "scholarly_validation": dict(sorted(Counter(r["scholarly_validation"] for r in rows).items()))}
    if edition_ids is not None:
        edition_set = set(edition_ids)
        result.update(edition_ids=len(edition_set), shared_ids=len(edition_set.intersection(ids)),
                      missing_from_register=len(edition_set.difference(ids)),
                      register_ids_not_in_edition=sorted(set(ids).difference(edition_set)))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--registry", type=Path, default=ROOT / "docs/rc5/PANINIAN_RULE_REGISTER.csv")
    p.add_argument("--gretil-html", type=Path,
                   help="Optional local reference copy from GRETIL; report numbers and counts, not corpus text")
    args = p.parse_args()
    edition = ids_from_reference(args.gretil_html.read_text(encoding="utf-8")) if args.gretil_html else None
    print(json.dumps(inventory(args.registry, edition), ensure_ascii=False, indent=2))
