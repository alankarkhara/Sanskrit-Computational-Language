"""Compare every fixed source row. No surface normalization or inferred authority."""
import json
from collections import Counter
from pathlib import Path
import sys

def load(path):
    rows = {}
    for line in Path(path).read_text().splitlines():
        r = json.loads(line)
        key = (r["group"], r["source_row"])
        if key in rows:
            raise ValueError("duplicate source row")
        rows[key] = r
    return rows

ROUTES = {
    ("paś", "", ""): ("paSya~", "Bhvadi", ""),
    ("mī", "", ""): ("mina~", "Adadi", ""),
    ("pramī", "mī", "pra"): ("mina~", "Adadi", "pra"),
    ("āvivās", "van", "ā"): ("vivAsa~", "Bhvadi", "AN"),
    ("vivās", "van", ""): ("vivAsa~", "Bhvadi", ""),
    ("vivas", "vas", "vi"): ("ucCa~", "Bhvadi", "vi"),
    ("marmṛj", "mṛj", ""): ("marmfja~", "Adadi", ""),
}

def candidate_suffix(group, fields):
    route = ROUTES.get(tuple(fields[4:7])) if group == "लट्-stem" else None
    if route is None:
        return []
    stem, gana, prefix = route
    prefixes = json.dumps([prefix] if prefix else [], ensure_ascii=False)
    return [f'Mula(Muladhatu {{ aupadeshika: Slp1String("{stem}"), gana: {gana}, antargana: None, sanadi: [], prefixes: {prefixes}, gatis: [], artha: None }})/nic=false']

def verify(before, after):
    old, new = load(before), load(after)
    if len(old) != 1613 or old.keys() != new.keys():
        raise ValueError("fixed corpus changed")
    counts = Counter()
    gains = Counter()
    residuals = Counter()
    for key, prev in old.items():
        row = new[key]
        if prev["candidates"] + candidate_suffix(key[0], key[1].split("\t")) != row["candidates"] or prev["candidate_scope"] != row["candidate_scope"]:
            raise ValueError("lexical candidates changed")
        if not set(prev["new_route_outputs"]).issubset(row["new_route_outputs"]):
            raise ValueError("legacy outputs lost")
        if row["unique_output_count"] != len(set(row["new_route_outputs"])) or row["unique_output_count"] < 1:
            raise ValueError("empty or incomplete output audit")
        if not set(prev["exact_candidates"]).issubset(row["exact_candidates"]):
            raise ValueError("legacy exact candidate lost")
        if any(not x.endswith(("/nic=false", "/nic=true", "@vedic_subjunctive")) for x in row["exact_candidates"]):
            raise ValueError("unknown exact candidate identity")
        if bool(row["exact_candidates"]) != (row["status"] == "exact"):
            raise ValueError("inconsistent exact evidence")
        if prev["status"] == "exact" and row["status"] != "exact":
            raise ValueError("regression")
        counts[(key[0], prev["status"], row["status"])] += 1
        if prev["status"] != "exact" and row["status"] == "exact":
            if not any(x.endswith("@vedic_subjunctive") for x in row["exact_candidates"]):
                raise ValueError("unattributed new match")
            gains[key[0]] += 1
        if row["status"] != "exact":
            residuals[(key[0], key[1].split("\t")[4])] += 1
    return {"total":len(new),"candidate_outputs":len(new),
            "before_exact":sum(x["status"]=="exact" for x in old.values()),
            "after_exact":sum(x["status"]=="exact" for x in new.values()),
            "gains":dict(gains),"lost_legacy_rows":0,
            "transitions":[{"group":g,"before":b,"after":a,"count":n} for (g,b,a),n in sorted(counts.items())],
            "residual_lemmas":[{"group":g,"lemma":l,"count":n} for (g,l),n in residuals.most_common()],
            "normative_certification":False,"production_authorization":False}
if __name__ == "__main__":
    print(json.dumps(verify(*sys.argv[1:]), ensure_ascii=False, indent=2))
