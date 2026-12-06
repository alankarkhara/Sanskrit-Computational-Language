"""Check source-linked grammatical review with one rule disabled at a time."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from unittest.mock import patch

from grammar.causal_roles_rc4 import analyze_cause, verify_report
from grammar.origin_background_rc4 import _RULES

# Counts are controlled fixtures, including variant spellings and constructed
# subject/case contrasts, not independent samples of unrestricted prose.
FIXTURES = {
    "1.4.29": ("instruction_source_in_text", (
        ("upādhyāyād adhīte",{"instruction_source":"upādhyāya"}),
        ("rāmaḥ upādhyāyāt adhīte",{"learner":"rāma","instruction_source":"upādhyāya"}),
    )),
    "1.4.30": ("material_origin_in_text", (
        ("śṛṅgāc charo jāyate",{"source_material":"śṛṅga","product":"śara"}),
        ("śṛṅgāt śaraḥ jāyate",{"source_material":"śṛṅga","product":"śara"}),
    )),
    "1.4.31": ("site_of_first_appearance_in_text", (
        ("himavato gaṅgā prabhavati",{"appearance_site":"himavat","appearing_entity":"gaṅgā"}),
        ("himavataḥ gaṅgā prabhavati",{"appearance_site":"himavat","appearing_entity":"gaṅgā"}),
    )),
    "2.3.38": ("background_disregard_in_text", (
        ("rudataḥ prāvrājīt",{}),("rudati prāvrājīt",{}),
        ("krośataḥ prāvrājīt",{}),("krośati prāvrājīt",{}),
        ("rāmaḥ putrasya krośataḥ prāvrājīt",{"main_actor":"rāma","background_actor":"putra"}),
        ("rāmaḥ putre krośati prāvrājīt",{"main_actor":"rāma","background_actor":"putra"}),
    )),
}
CONTROLS = {
    "naṭasya gāthāṃ śṛṇoti":"hearing_with_content_relation_in_text",
    "rāmaḥ naṭasya gāthām śṛṇoti":"hearing_with_content_relation_in_text",
    "rāmaḥ grāmāt gacchati":"ordinary_clause",
    "rāmaḥ corād bibheti":"fear_source",
    "rāmaḥ gṛhāt grāmāya gacchati":"motion_destination",
    "saḥ goṣu duhyamānāsu gataḥ":"locative_absolute",
    "rāmaḥ harim paśyan gacchati":"participial_context",
    "rāmaḥ naṭāt adhīte":"rejected",
    "himavataḥ gaṅgā jāyate":"rejected",
    "śṛṅgāt śaraḥ prabhavati":"rejected",
    "rāmaḥ putrasya rudati prāvrājīt":"rejected",
    "rāmaḥ putre rudataḥ prāvrājīt":"rejected",
}


def observe(text):
    try:
        report=analyze_cause(text)
    except ValueError:
        return {"kind":"rejected"}
    if (report["state"]!="review_only" or report["executable_candidates"] or
        any(report[k] for k in ("event_truth_verified","causal_link_verified",
                                "causal_mechanism_inferred","authority_inferred")) or not verify_report(report)):
        raise AssertionError("origin/background evidence crossed the review boundary")
    return {"kind":report["construction"],"report":report}


def run():
    summary={}
    targets={}
    for rule,(kind,cases) in FIXTURES.items():
        rows=[]
        for text,expected in cases:
            with patch.dict(_RULES,{rule:False}):
                before=observe(text)
            after=observe(text)

            def matches(result):
                if result["kind"]!=kind:
                    return False
                row,=result["report"]["readings"]
                return ({k:v["lemma"] for k,v in row["bindings"].items()}==expected
                        and {w["sutra"] for w in row["rule_witnesses"]}=={rule})

            if before["kind"]!="rejected" or not matches(after):
                raise AssertionError(f"rule-dependent interpretation failed: {rule} {text!r}")
            rows.append(dict(text=text,expected_roles=expected,off=before,on=after))
        targets[rule]=rows
        summary[rule]=dict(off=0,on=len(rows),total=len(cases))
    controls=[]
    for text,expected in CONTROLS.items():
        with patch.dict(_RULES,dict.fromkeys(_RULES,False)):
            before=observe(text)
        after=observe(text)
        if before!=after or after["kind"]!=expected:
            raise AssertionError(f"control changed: {text!r}")
        if expected=="hearing_with_content_relation_in_text":
            row,=after["report"]["readings"]
            if (row["bindings"]["performer_linked_to_content"]["case"]!="ṣaṣṭhī"
                or row["relation"]["performer_relation_target"]!="heard_content"
                or row["rule_witnesses"]):
                raise AssertionError("the performer was mislabeled as an instruction source")
        controls.append(dict(text=text,expected=expected,review=after))
    summary["controls"]=dict(preserved=len(controls),total=len(CONTROLS))
    return dict(summary=summary,targets=targets,controls=controls)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    out=run()
    if args.output:
        args.output.write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out["summary"],sort_keys=True))


if __name__=="__main__":
    main()
