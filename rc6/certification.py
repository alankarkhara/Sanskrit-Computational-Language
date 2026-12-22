"""Fail-closed Pāṇinian certification ledger. No self-issued scholarly approvals."""
from pathlib import Path
import csv
from collections import Counter
from rc6.g1_registry import build,canonical_id
from rc6.c5_catalog import build as native_build,summary as native_summary
from rc6.g2_backend import Deriver
from rc6.review import fingerprint

SCHEMA="scl.rc6.paninian-certification/1"
OBLIGATIONS=("edition_text_binding","normative_rule_scope","complete_dependency_review","implementation_mapping",
             "applicability_evidence","nonapplicability_evidence","exception_order_review",
             "independent_linguistic_gold","expert_review","whole_edition_interaction_review")
def verify_trace(c,d):
    """Check exact output, variant identity, step index, before/after and source."""
    fields={"rule_id","request","surface_slp1","step_index","step_result_slp1","variant_id","origin","previous_result_slp1"}
    if not isinstance(c,dict) or set(c)!=fields or c["rule_id"] not in d.registry or type(c["step_index"]) is not int or c["step_index"]<0:return False
    r=d.derive(c["request"])
    for v in r["variants"]:
        if (v["id"],v["surface_slp1"])!=(c["variant_id"],c["surface_slp1"]):continue
        i=c["step_index"];h=v["history"]
        if i>=len(h):continue
        if h[i]["canonical_rule_id"]==c["rule_id"] and h[i]["source"]=="Ashtadhyayi" and h[i]["result_slp1"]==c["step_result_slp1"] and (h[i-1]["result_slp1"] if i else None)==c["previous_result_slp1"]:return True
    return False

def ledger(certificates,bounded_evidence,deriver=None):
    d=deriver or Deriver();rows=build()
    native=native_build();native_by={canonical_id(r["sutra_id"]):r for r in native}
    direct={canonical_id(x) for x in native_summary(native)["direct_rule_ids"]}
    # Caller-provided evidence is never accepted as expert/gold approval.
    if not isinstance(certificates,dict) or set(certificates)-{r["canonical_id"] for r in rows}:raise ValueError("unknown rule witness")
    verified={rid for rid,c in certificates.items() if c.get("rule_id")==rid and verify_trace(c,d)}
    invalid=sorted(set(certificates)-verified)
    # Bounded expected-vs-actual evidence is generated internally, not
    # caller-declared. It is not independently curated Sanskrit gold.
    from rc6.native_oracle import run
    actual=run()
    if bounded_evidence!=actual:raise ValueError("bounded evidence differs from replay")
    bounded={rid for rid,cases in actual.items() if cases and all(x["pass"] for x in cases)}
    out=[]
    for r in rows:
        rid=r["canonical_id"];n=native_by[rid]
        checks={k:"pending" for k in OBLIGATIONS};checks["edition_text_binding"]="verified"
        if r["dependency_status"]=="local_declared_not_exhaustive":checks["complete_dependency_review"]="partial_local_only"
        if rid in verified or rid in direct:
            checks["implementation_mapping"]="bounded_trace_or_native_mapping"
        if rid in verified:checks["applicability_evidence"]="execution_replay_only"
        if rid in bounded:
            checks["applicability_evidence"]="bounded_contract_positive_negative_checks"
            checks["nonapplicability_evidence"]="bounded_contract_only"
        out.append(dict(rule_id=rid,legacy_id=r["legacy_sanskrit_library_id"],text_slp1=r["text_slp1"],
                     native_classification=n["audit_classification"],native_direct=rid in direct,
                     trace_status="verified_replay" if rid in verified else "failed_replay" if rid in invalid else "not_observed",
                     trace_certificate_digest=fingerprint(certificates[rid]) if rid in verified else None,
                     bounded_contract_status="passed" if rid in bounded else "failed" if rid in actual else "not_tested",
                     bounded_contract_count=len(actual.get(rid,[])),obligations=checks,
                     full_certified=False,full_status="pending"))
    summary=dict(schema=SCHEMA,edition_count=len(out),source_bound=len(out),external_verified_replay=len(verified),invalid_replays=invalid,
           native_direct_count=len(direct),direct_or_replay_count=len(direct|verified),bounded_contract_count=len(bounded),
           bounded_contract_cases=sum(len(actual[r]) for r in bounded),all_contract_cases=sum(map(len,actual.values())),
           rule_ids_without_trace_or_native_direct=len(out)-len(direct|verified),full_certified=0,full_pending=len(out),release_gate="HOLD",
           chapters={str(i):dict(indexed=sum(r["rule_id"].startswith(str(i)+".") for r in out),
                                 trace_replayed=sum(x.startswith(str(i)+".") for x in verified),
                                 direct_or_trace=sum(x.startswith(str(i)+".") for x in direct|verified),
                                 full_certified=0) for i in range(1,9)})
    return out,summary
