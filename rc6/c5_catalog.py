"""Deduplicated C5 register and conservative scope classification."""
import csv,json,sys
from collections import Counter
from rc6.c4_catalog import build as c4
from rc6.panini_c5 import RULES
PROFILE={"2.3.37":("direct_case_operation","locative temporal background; explicit premises","panini_c5.py","test_special_case_truth_table;test_locative_absolute"),
 "2.3.50":("direct_case_operation","residual nominal genitive; explicit premises","panini_c5.py","test_special_case_truth_table;test_genitive_evidence"),
 "3.2.124":("inherited_participial_review","listed present participial form","clause_c5.py","test_participle"),
 "3.2.126":("inherited_participial_review","source-linked circumstantial/reason/purpose profile","clause_c5.py","test_participle"),
 "1.4.22":("inherited_number_bridge","explicit ordinary dual/singular count","clause_c5.py","test_group_scope_and_agreement")}
def build():
    rows=c4()
    assert set(PROFILE)<={r["sutra_id"] for r in rows}
    for r in rows:
        rid=r["sutra_id"]
        status,scope,code,test=PROFILE.get(rid,("unchanged","","",""))
        r.update(c5_status=status,c5_scope=scope,c5_code="rc6/"+code if code else "",c5_test="rc6/test_c5.py:"+test if test else "")
        # Mutually exclusive strongest conservative classification. C3 traces
        # do not promote a contextual/recognizer ID to a direct operation.
        if status=="direct_case_operation": cls="c5_direct_case_operation"
        elif r["c4_status"] in ("new_bounded_surface_operation","new_bounded_net_operation"):cls="c4_direct_surface_or_net_operation"
        elif r["c2_status"]=="c2_bounded_case_operation":cls="c2_direct_case_operation"
        elif r["c2_status"]=="c2_bounded_definition_operation":cls="c2_direct_designation_operation"
        elif r["rc5_classification"]:cls="rc5_"+r["rc5_classification"]
        elif r["c3_status"]!="unchanged":cls="c3_contextual_trace_only"
        elif r["c4_status"]!="unchanged" or status!="unchanged":cls="other_source_linked_profile"
        else:cls="indexed_only"
        r["audit_classification"]=cls
    return rows
def summary(rows):
    counts=Counter(r["audit_classification"] for r in rows)
    direct={k:counts[k] for k in ("rc5_bounded_direct_operation","c2_direct_case_operation","c2_direct_designation_operation","c4_direct_surface_or_net_operation","c5_direct_case_operation")}
    direct_ids=[r["sutra_id"] for r in rows if r["audit_classification"] in direct]
    return dict(edition_ids=len(rows),distinct_linked_ids=len(rows)-counts["indexed_only"],index_only=counts["indexed_only"],
                conservative_direct_ids=len(direct_ids),direct_breakdown=direct,direct_rule_ids=direct_ids,
                joint_attributions=counts["rc5_joint_bounded_operation_attribution"],all_classes=dict(counts),
                full_sutra_implementations_certified=0,scholarly_validation="pending")
if __name__=="__main__":
    rows=build()
    if len(sys.argv)>1:
        with open(sys.argv[1],"w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(summary(rows),indent=2))
