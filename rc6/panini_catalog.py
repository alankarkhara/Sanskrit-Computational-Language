"""Edition-index audit. Rule identifiers alone are not implementation coverage."""
from pathlib import Path
import csv, json, re
from collections import Counter
from rc6.panini_case import RULES as CASE_RULES
from rc6.panini_definitions import RULES as DEF_RULES
RULES={**CASE_RULES,**DEF_RULES}
TESTS={"1.4.14":"test_definition_pada","1.4.21":"test_definition_vacana","1.4.22":"test_definition_vacana",
       "2.3.1":"test_anabhihita_never_assigns_to_expressed_role;test_missing_premise_does_not_commit",
       "2.3.2":"test_six_unexpressed_karakas;test_closed_premise_grid",
       "2.3.12":"test_motion_exception_keeps_both_cases;test_motion_route_exclusion;test_morphology_composition",
       "2.3.13":"test_six_unexpressed_karakas;test_sanskrit_send_retains_lexical_and_reference_ambiguity",
       "2.3.18":"test_six_unexpressed_karakas;test_active_passive_read_preserve_same_projection",
       "2.3.28":"test_six_unexpressed_karakas;test_closed_premise_grid",
       "2.3.36":"test_six_unexpressed_karakas;test_closed_premise_grid",
       "2.3.46":"test_bounded_nominative;test_active_passive_read_preserve_same_projection"}
ROOT=Path(__file__).resolve().parents[1]
ID=re.compile(r"[1-8]\.[1-4]\.[1-9][0-9]*\Z")

def build(edition,old_rows):
    ids=edition["ids"]
    if not ids or len(set(ids))!=len(ids) or any(not ID.fullmatch(i) for i in ids):
        raise ValueError("invalid numbered edition index")
    prior={r["sutra_id"]:r for r in old_rows}
    if len(prior)!=len(old_rows): raise ValueError("duplicate prior ID")
    if not set(prior)<=set(ids) or not set(RULES)<=set(ids):
        raise ValueError("rule numbering conflict")
    rows=[]
    for i in ids:
        old=prior.get(i)
        status="c2_bounded_definition_operation" if i in DEF_RULES else "c2_bounded_case_operation" if i in CASE_RULES and i!="2.3.1" else (
            "c2_executable_inherited_condition" if i=="2.3.1" else "rc5_registered" if old else "indexed_only")
        rows.append({"sutra_id":i,"edition_source":edition["source"],"rc5_classification":old["classification"] if old else "",
            "c2_status":status,"c2_scope":RULES.get(i,""),"source_to_code":"rc6/panini_definitions.py" if i in DEF_RULES else "rc6/panini_case.py" if i in CASE_RULES else "",
            "test_module":"rc6/test_panini_case.py" if i in RULES else "",
            "test_methods":TESTS.get(i,""),"scholarly_validation":"pending"})
    return rows

def load():
    edition=json.loads((ROOT/"docs/rc6/sanskrit-library-ids.json").read_text())
    with (ROOT/"docs/rc5/PANINIAN_RULE_REGISTER.csv").open(newline="",encoding="utf-8-sig") as f:
        return build(edition,list(csv.DictReader(f)))

def summary(rows):
    return {"edition_ids":len(rows),"rc5_references":sum(bool(r["rc5_classification"]) for r in rows),
        "c2_bounded_case_operations":sum(r["c2_status"]=="c2_bounded_case_operation" for r in rows),
        "c2_bounded_definition_operations":sum(r["c2_status"]=="c2_bounded_definition_operation" for r in rows),
        "c2_inherited_conditions":sum(r["c2_status"]=="c2_executable_inherited_condition" for r in rows),
        "distinct_source_linked_ids":sum(r["c2_status"]!="indexed_only" for r in rows),
        "status_counts":dict(Counter(r["c2_status"] for r in rows)),
        "fully_implemented_sutras_claimed":0,"scholarly_validation_pending":len(rows)}

if __name__=="__main__":
    import sys
    rows=load()
    if len(sys.argv)>1:
        with open(sys.argv[1],"w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(summary(rows),indent=2))
