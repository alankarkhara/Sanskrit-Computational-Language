"""Reproducible RC4 role recovery check with independent rule ablations."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from unittest.mock import patch

from grammar.causal_roles_rc4 import analyze_cause, verify_report
from grammar.source_destination_rc4 import _FEAR_CASES, _MOTION_CASES

# References and constructed contrasts are intentionally not blind prose.
TARGETS = {
    "fear_source": (
        ("corād bibheti", {"fear_source":"cora"}),
        ("rāmaḥ corāt bibheti", {"experiencer":"rāma","fear_source":"cora"}),
        ("sītā corāt na bibheti", {"experiencer":"sītā","fear_source":"cora"}),
    ),
    "destination": (
        ("rāmaḥ grāmaṃ gacchati", {"mover":"rāma","destination":"grāma"}),
        ("rāmaḥ grāmāya gacchati", {"mover":"rāma","destination":"grāma"}),
        ("sītā gṛham gacchati", {"mover":"sītā","destination":"gṛha"}),
        ("sītā gṛhāya gacchati", {"mover":"sītā","destination":"gṛha"}),
        ("bālaḥ vidyālayam gacchati", {"mover":"bāla","destination":"vidyālaya"}),
        ("bālaḥ vidyālayāya gacchati", {"mover":"bāla","destination":"vidyālaya"}),
        ("rāmaḥ gṛhāt grāmāya gacchati", {"mover":"rāma","departure":"gṛha","destination":"grāma"}),
    ),
}
CONTROLS = {
    "rāmaḥ grāmāt gacchati":"physical_source",
    "rāmaḥ grāmāya pustakam dadāti":"recipient",
    "rāmaḥ pustakam dīpena paṭhati":"instrument",
    "rāmaḥ bālam grāmam gamayati":"causative",
    "rāmaḥ adhvānam gacchati":"rejected",
    "rāmaḥ adhvane gacchati":"rejected",
    "rāmaḥ grāmāya adhvānam gacchati":"rejected",
    "rāmaḥ corāya bibheti":"rejected",
    "rāmaḥ grāmāt bibheti":"rejected",
    "rāmaḥ pustakam paṭhitum gacchati":"infinitival_purpose",
    "rāmaḥ harim paśyan gacchati":"participial_unresolved",
}


def observe(source):
    try:
        report = analyze_cause(source)
    except ValueError:
        return {"kind":"rejected"}
    if (report["state"]!="review_only" or report["executable_candidates"] or
        any(report[k] for k in ("event_truth_verified","causal_link_verified",
                                "causal_mechanism_inferred","authority_inferred")) or not verify_report(report)):
        raise AssertionError("source/destination review crossed the evidence boundary")
    row, = report["readings"]
    kind = report["construction"]
    roles = {k:v["lemma"] for k,v in row.get("bindings",{}).items()}
    if kind=="ordinary_clause":
        evidence = row["grammatical_evidence"]["bindings"]
        if "sampradāna" in evidence:
            kind = "recipient"
        else:
            labels = {v["kind"] for v in row["means_or_source_roles"]}
            kind = "physical_source" if "source" in labels else "instrument" if "instrument" in labels else kind
    elif kind=="participial_context" and report["status"]=="clarification_required":
        kind = "participial_unresolved"
    elif row["relation"]["kind"]=="purpose_in_text":
        kind = "infinitival_purpose"
    return {"kind":kind,"roles":roles,"report_digest":report["report_digest"]}


def run():
    rows = {}
    summary = {}
    for rule, cases in TARGETS.items():
        config, base = (_FEAR_CASES, frozenset()) if rule=="fear_source" else (_MOTION_CASES,frozenset({"dvitīyā"}))
        expected_kind = "fear_source" if rule=="fear_source" else "motion_destination"
        rows[rule] = []
        for source, expected in cases:
            with patch.dict(config,{rule:base}):
                before = observe(source)
            after = observe(source)
            def match(result):
                return result["kind"]==expected_kind and result.get("roles")==expected
            rows[rule].append(dict(source=source,expected_roles=expected,off=before,on=after,
                                   off_match=match(before),on_match=match(after)))
        summary[rule] = {k:sum(row[k+"_match"] for row in rows[rule]) for k in ("off","on")} | {"total":len(cases)}
    controls = []
    for source, expected in CONTROLS.items():
        with patch.dict(_FEAR_CASES, {"fear_source":frozenset()}), patch.dict(_MOTION_CASES, {"destination":frozenset({"dvitīyā"})}):
            before = observe(source)
        after = observe(source)
        controls.append(dict(source=source, expected=expected, off=before, on=after,
                             preserved=before==after and after["kind"]==expected))
    summary["controls"] = dict(preserved=sum(row["preserved"] for row in controls),total=len(controls))
    required = {"fear_source":{"off":0,"on":3,"total":3},
                "destination":{"off":3,"on":7,"total":7},
                "controls":{"preserved":11,"total":11}}
    if summary!=required:
        raise AssertionError(f"role recovery or specificity differed: {summary!r}")
    return dict(summary=summary, targets=rows, controls=controls,
                scope="controlled cases only; vocabulary and parser held fixed within each ablation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    report = run()
    encoded = json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n"
    if args.output is not None:
        args.output.write_text(encoded,encoding="utf-8")
    print(json.dumps(report["summary"],sort_keys=True))


if __name__=="__main__":
    main()
