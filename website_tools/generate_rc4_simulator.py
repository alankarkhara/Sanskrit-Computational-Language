"""Generate deterministic browser replay data from pinned SCL RC4 fixtures.

The browser does not parse prose, sign requests, or execute any workflows.
Run from the repository checkout: python -B website_tools/generate_rc4_simulator.py
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "rc4"))
from rc4_workflow_clarification_demo import MULTI, OBJECT, OPS, reply, run  # noqa: E402
from rc4_workflow_carry_demo import snapshot  # noqa: E402
from core080.workflow_clarification_rc4 import confirm, dialogue, verify_dialogue  # noqa: E402

COMMIT = "8850fe17c86736ea3f61d2dd7bb830a15ae87021"
REPO = "https://github.com/alankarkhara/Sanskrit-Computational-Language"
DOI = "https://doi.org/10.5281/zenodo.24884508"
OUT = ROOT / "docs/simulator/fixtures.js"

def when(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%H:%M UTC")

def trace(report):
    """Keep machine output separate from explanatory copy."""
    return {k: report[k] for k in ("status", "remaining_meanings", "dialogue_digest", "question", "conflicts") if k in report}

def ask(report, field, option_map, summary, facts):
    q = report["question"]
    return {"kind": "clarify", "summary": summary, "facts": facts, "native": trace(report),
            "question": {"field": field, "prompt": q["question"],
                         "options": [{"value": option_map[o["id"]], "label": o["description"]}
                                     for o in q["options"]]}}

def make_track(track, source, examples):
    is_deadline = track == "deadline"
    res = {}
    opening = dialogue(source, operations=OPS)
    assert opening["question"]["kind"] == "deadline_scope"
    res["start"] = ask(opening, "scope", {"option1": "share_only", "option2": "all_steps"},
                       "A deadline is explicit. Its scope is not.",
                       ["The deadline is exclusive: a governed action must be before 18:00 UTC.",
                        "Step 2 is scheduled for 18:15 UTC. The parser does not move it."])
    for opt, selector in (("option1", "share_only"), ("option2", "all_steps")):
        answers = [reply(opening, opt)]
        branch = dialogue(source, operations=OPS, answers=answers)
        if selector == "all_steps":
            assert branch["status"] == "revise_time_conflict"
            conflict, = branch["conflicts"]
            assert conflict["step"] == "step2" and conflict["at"].endswith("18:15:00Z") and conflict["cutoff"].endswith("18:00:00Z")
            res[selector] = {"kind": "conflict", "summary": "18:15 is later than the 18:00 cutoff that governs both steps.",
                "facts": ["RC4 stops here instead of asking an irrelevant next question.",
                          "No timestamp or deadline scope is silently changed.", "No plan was approved or executed."],
                "native": trace(branch)}
            continue
        option_map = {"option1": "scheduled", "option2": "success"} if is_deadline else {"option1": "noteA", "option2": "noteB"}
        assert branch["question"]["kind"] == ("success_trigger" if is_deadline else "object")
        res[selector] = ask(branch, "trigger" if is_deadline else "object", option_map,
                            "The scope is settled. One material question remains.",
                            ["The deadline governs step 1 only.", "The 18:15 time is retained.",
                             "Scheduled order is not the same as verified success." if is_deadline else "The two notes contain identical text but have different registry IDs."])
        for of in branch["question"]["options"]:
            key = option_map[of["id"]]
            picked = answers + [reply(branch, of["id"])]
            final = dialogue(source, operations=OPS, answers=picked)
            assert final["status"] == "confirm_interpretation" and verify_dialogue(final, answers=picked)
            checked = confirm(source, snapshot(), operations=OPS, answers=picked, dialogue_digest=final["dialogue_digest"])
            review = checked["workflow"]["review"]
            assert review["state"] == "ready"
            last = review["steps"][-1]
            assert last["at"] == 1796667300 and last["end"] is None
            assert last["object"] == ("noteB" if is_deadline else key)
            assert last["needs"] == (["step1"] if key == "success" else [])
            facts = []
            for step in review["steps"]:
                action = "shares" if step["effect"] == "share" else "reads"
                dest = f" with {step['recipient']}" if step["recipient"] else ""
                end = f"; must be before {when(step['end'])}" if step["end"] is not None else ""
                facts.append(f"{step['id']}: {step['actor']} {action} {step['object']}{dest} at {when(step['at'])}{end}.")
            native = {"review_state": review["state"], "dialogue": trace(final), "accepted_answers": picked,
                      "steps": [{k:s[k] for k in ("id", "actor", "object", "recipient", "effect", "at", "end", "after", "needs")} for s in review["steps"]]}
            workflow = checked["workflow"]
            chosen = workflow["paragraph"]["provenance"]["selected"]
            native["native_scl_program"] = workflow["translation"]["candidates"][chosen]["native"]
            if is_deadline:
                statuses = examples["scheduled_order_and_verified_success_diverge"][of["id"]]
                assert statuses == (["denied","blocked"] if key == "success" else ["denied","completed"])
                facts += ["Dependency: verified step 1 success required." if key == "success" else
                          "Dependency: scheduled order only; a failed share does not itself block an independently authorized read.",
                          f"Separate fictional test (Rama already holds an authorized read copy): share {statuses[0]}, read {statuses[1]}."]
                native["separate_synthetic_failed_share_example"] = statuses
            facts.append("This replays the confirmation-to-review step. No permission, signature, or execution was issued by the website.")
            res[f"{selector}.{key}"] = {"kind":"review", "summary":"Ready for review, not approved and not executed.",
                                       "facts":facts, "native":native}
    return {"id":track,"label":"Deadline and success" if is_deadline else "Which document?",
            "scenario":source,"states":res}

def build():
    evidence=run()
    assert evidence["passed"] == 9
    return {"version":"v1.0.0-rc.4","commit":COMMIT,"doi":DOI,
            "source":f"{REPO}/blob/{COMMIT}/rc4/rc4_workflow_clarification_demo.py",
            "tracks":[make_track("deadline",MULTI,evidence["cases"]),
                      make_track("identity",OBJECT,evidence["cases"])]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true",help="verify exact bytes without writing")
    args=p.parse_args()
    rendered = "// Generated by website_tools/generate_rc4_simulator.py; do not edit.\n" + "globalThis.SCL_RC4_DATA = " + json.dumps(build(),indent=2,ensure_ascii=False) + ";\n"
    if args.check:
        if OUT.read_text(encoding="utf-8") != rendered:
            sys.exit("Outdated simulator fixtures")
    else:
        OUT.write_text(rendered,encoding="utf-8")
    print("2 scenarios, 10 reachable states, 4 reviewed plans, 2 conflicts; exact RC4 replay")
if __name__=="__main__":
    main()
