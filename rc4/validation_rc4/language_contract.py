"""Fail-closed release checks for the controlled RC4 workflow CLI.

This is a bounded fixture suite, not a natural-language accuracy measure.
The demo keys are public test keys; no real-world action is performed.
"""
from datetime import datetime, timezone
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "rc4_examples"


def verify(output, demo):
    checks = {}
    work = output.parent / "language-contract-inputs"
    work.mkdir()

    def check(name, condition):
        checks[name] = bool(condition)

    def cli(script, *args):
        call = subprocess.run([sys.executable, "-B", *script, *(str(a) for a in args)],
                              cwd=ROOT, capture_output=True, text=True, check=False)
        try:
            value = json.loads(call.stdout if call.returncode in (0, 1) else call.stderr)
        except ValueError:
            value = None
        return call.returncode, value

    def written(name, value):
        file = work / (name + ".json")
        file.write_text(json.dumps(value), encoding="utf-8")
        return file

    def load(file):
        return json.loads(file.read_text(encoding="utf-8"))

    source = EXAMPLES / "scope_and_time.scl"
    snapshot = EXAMPLES / "snapshot.json"
    answers = EXAMPLES / "answers.json"
    program = ["paragraph_rc4_cli.py"]

    def review(*flags, src=source, snap=snapshot):
        return cli(program, src, snap, *flags)

    code, unresolved = review()
    check("scope_alternatives_preserved", code == 0 and isinstance(unresolved, dict)
          and unresolved.get("state") == "clarifying" and unresolved.get("key") == "scope.deadline"
          and unresolved.get("candidates") == [["send"], ["send", "readback"]]
          and "steps" not in unresolved and bool(unresolved.get("question")))

    code, identity = review("--answers", written("scope-only", {"scope.deadline": ["send"]}))
    check("object_identity_not_guessed", code == 0 and isinstance(identity, dict)
          and identity.get("state") == "clarifying" and identity.get("key") == "step.send.object"
          and set(identity.get("candidates", [])) == {"noteA", "noteB"} and "steps" not in identity)

    def invalid(result):
        code, body = result
        return code == 2 and isinstance(body, dict) and body.get("state") == "invalid" and "events" not in body

    check("out_of_menu_answers_rejected", invalid(review(
        "--answers", written("bad-choice", {"scope.deadline": ["readback"]}))))
    code, plan = review("--answers", answers)
    check("explicit_choices_produce_repeatable_review",
          code == 0 and isinstance(plan, dict) and plan.get("state") == "ready"
          and review("--answers", answers) == (0, plan) and "events" not in plan)
    steps = (plan or {}).get("steps", [])
    check("scope_stays_local", len(steps) == 2
          and steps[0].get("start") is not None and steps[1].get("start") is None)
    check("typed_roles_objects_and_effects_preserved",
          [(s["actor"], s["object"], s["recipient"], s["effect"]) for s in steps] ==
          [("Sita", "noteB", "Rama", "share"), ("Rama", "noteB", None, "observe")])
    # Pinned tzdata 2026.6 uses UTC-07:00 in Vancouver on this date.
    check("time_and_success_dependency_preserved", len(steps) == 2
          and datetime.fromtimestamp(steps[0]["at"], timezone.utc).isoformat() == "2026-12-07T16:30:00+00:00"
          and steps[1]["at"] - steps[0]["at"] == 2700 and steps[1]["needs"] == ["send"])

    untyped = load(snapshot)
    untyped["objects"]["noteB"]["state"]["text"] = 17
    check("bad_object_type_rejected", invalid(review("--answers", answers, snap=written("bad-type", untyped))))
    check("unrestricted_prose_not_executable_input",
          invalid(review(src=EXAMPLES / "english_clause_review.txt")))
    code, prose = cli(["-m", "core080.clause_interpretation_rc4"], EXAMPLES / "english_clause_review.txt")
    check("prose_review_offers_no_executable_candidates",
          code == 0 and isinstance(prose, dict) and prose.get("state") == "review_only"
          and prose.get("executable_candidates") == [])

    keys, proofs, record_file = (demo / f"{name}.json" for name in ("keys", "proofs", "record"))
    base = ("--answers", answers, "--keys", keys)
    check("clarification_cannot_execute_even_with_signatures",
          invalid(review("--keys", keys, "--proofs", proofs)))
    missing_actor = load(proofs)
    del missing_actor["actors"]["Rama"]
    check("missing_actor_signature_blocks_execution",
          invalid(review(*base, "--proofs", written("missing-actor", missing_actor))))
    record = load(record_file)
    check("signed_simulation_matches_record", review(*base, "--proofs", proofs) == (0, record)
          and [e["status"] for e in record.get("events", [])] == ["completed", "completed"])
    # Obtain fresh valid signatures on the no-grant plan to test grant checks
    # independently of signature checks. A review may describe a denied effect.
    from core080.grounded089 import Ed25519PrivateKey, sign
    from core080.paragraph_rc4 import approval

    def demo_key(label):
        seed = hashlib.sha256(("PUBLIC SCL RC4 DEMO " + label).encode()).digest()
        return Ed25519PrivateKey.from_private_bytes(seed)

    without_grant = load(snapshot)
    without_grant["grants"] = [g for g in without_grant["grants"] if g[0] != "Sita"]
    no_grant = written("no-grant", without_grant)
    code, denied_plan = review("--answers", answers, snap=no_grant)
    denied = False
    if code == 0 and isinstance(denied_plan, dict) and denied_plan.get("state") == "ready":
        valid_proofs = {"policy": sign(demo_key("Authority"), approval("policy", denied_plan)),
                        "actors": {x: sign(demo_key(x), approval("actor", denied_plan, x))
                                   for x in ("Sita", "Rama")}}
        code, blocked = review(*base, "--proofs", written("no-grant-proofs", valid_proofs), snap=no_grant)
        denied = (code == 0 and isinstance(blocked, dict)
                  and [(e["status"], e["evidence"]) for e in blocked.get("events", [])] ==
                  [("denied", None), ("blocked", None)])
    check("signatures_do_not_override_missing_grant", denied)
    check("exact_record_replays", review(*base, "--replay", record_file) == (0, {"verified": True}))
    modified = {**record, "final_digest": "0" * 64}
    check("modified_record_does_not_replay",
          review(*base, "--replay", written("changed-record", modified)) == (1, {"verified": False}))
    changed = load(snapshot)
    changed["objects"]["noteA"]["state"]["text"] = "Changed after review"
    check("approvals_cannot_cross_snapshots",
          invalid(review(*base, "--proofs", proofs, snap=written("changed-snapshot", changed))))

    result = {"scope": "bounded controlled SCL workflow contract; no prose accuracy claim",
              "passed": sum(checks.values()), "total": len(checks), "checks": checks}
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return all(checks.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--demo", type=Path, required=True)
    args = parser.parse_args()
    raise SystemExit(0 if verify(args.output.resolve(), args.demo.resolve()) else 1)
