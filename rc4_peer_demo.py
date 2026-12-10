"""Two local software peers exchange a controlled RC4 task over stdio.

The demo uses deterministic public TEST keys and a frozen fictional snapshot.
Wire frames are not credentials. Both peers independently assess the plan
using the same RC4 implementation. No network, model API or real effect.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from core080.grounded089 import Ed25519PrivateKey, pubkey, sign
from core080.paragraph_rc4 import approval, digest, execute, parse_paragraph, replay, review
from core080.wire100 import MAX_FRAME_BYTES, VERSION, ReceiveSequence, decode, encode

ROOT = Path(__file__).resolve().parent
EX = ROOT / "rc4_examples"
MODES = ("success", "alternative-intent", "no-grant", "unlicensed-answer",
         "wrong-plan", "bad-signature", "changed-result")
EXPECTED_FAILURE = {
    "unlicensed-answer": "answer_outside_menu",
    "wrong-plan": "proposal_mismatch",
    "bad-signature": "signature_or_approval_rejected",
    "changed-result": "replay_mismatch",
}


class Stop(ValueError):
    """A rejected demo conversation, not an executable task."""


class PeerRejected(Stop):
    """The counterpart already sent a rejection frame."""


def need(ok, reason):
    if not ok:
        raise Stop(reason)


def key(label):
    # Deliberately public, test-only; never reuse in a deployment.
    seed = hashlib.sha256(("PUBLIC SCL RC4 PEER DEMO " + label).encode()).digest()
    return Ed25519PrivateKey.from_private_bytes(seed)


def fixtures(mode):
    source = (EX / "scope_and_time.scl").read_text(encoding="utf-8")
    snapshot = json.loads((EX / "snapshot.json").read_text(encoding="utf-8"))
    if mode == "alternative-intent":
        source = source.replace("(kālāntara 2700", "(kālāntara 900")
        snapshot["grants"] += [["Sita", "give", "noteA", "Rama"], ["Rama", "read", "noteA", None]]
    if mode == "no-grant":
        snapshot["grants"] = [row for row in snapshot["grants"] if row[0] != "Sita"]
    actors = {name: pubkey(key(name)) for name in ("Sita", "Rama")}
    return source, snapshot, actors, pubkey(key("Authority"))


class Peer:
    def __init__(self, name, partner, mode, reader, writer, transcript):
        self.name, self.partner = name, partner
        self.session = "rc4-peer-demo-" + mode
        self.reader, self.writer = reader, writer
        self.transcript = transcript
        self.incoming = ReceiveSequence()
        self.sequence = 0

    def send(self, message_kind, **payload):
        frame = dict(version=VERSION, session=self.session, sender=self.name,
                     sequence=self.sequence, kind=message_kind, payload=payload)
        self.writer.write(encode(frame) + b"\n")
        self.writer.flush()
        self.sequence += 1
        if self.transcript is not None:
            self.transcript.append(frame)

    def receive(self, *kinds):
        raw = self.reader.readline(MAX_FRAME_BYTES + 2)
        need(raw.endswith(b"\n") and len(raw) <= MAX_FRAME_BYTES + 1, "missing_or_oversize_frame")
        frame = decode(raw[:-1])
        need(encode(frame) == raw[:-1], "noncanonical_frame")
        need(frame["session"] == self.session and frame["sender"] == self.partner, "wrong_peer_or_session")
        self.incoming.accept(frame)
        if self.transcript is not None:
            self.transcript.append(frame)
        need(frame["kind"] in kinds or frame["kind"] == "reject", "unexpected_message")
        if frame["kind"] == "reject":
            raise PeerRejected(frame["payload"].get("reason", "peer_rejected"))
        return frame["kind"], frame["payload"]


def configured_intent(mode):
    if mode == "alternative-intent":
        return {"scope.deadline": ["send", "readback"], "step.send.object": "noteA"}
    return json.loads((EX / "answers.json").read_text(encoding="utf-8"))


def policy_proof(plan, task, snapshot, agreed_answers, mode):
    """Scripted fictional authority independently pins choices, not a wire instruction."""
    expected = configured_intent(mode)
    need(agreed_answers == expected and plan == review(task, snapshot, expected), "policy_review_mismatch")
    return sign(key("Authority"), approval("policy", plan))


def worker(mode):
    peer = Peer("Rama", "Sita", mode, sys.stdin.buffer, sys.stdout.buffer, None)
    try:
        _, request = peer.receive("request")
        source, snapshot, actors, authority = fixtures(mode)
        need(request == {"source": source, "snapshot_digest": digest(snapshot)}, "unexpected_fixture_or_snapshot")
        task, answers = parse_paragraph(request["source"]), {}
        while True:
            plan = review(task, snapshot, answers)
            if plan["state"] != "clarifying":
                break
            peer.send("clarify", **plan)
            _, answer = peer.receive("answer")
            field = plan["key"]
            need(set(answer) == {"key", "value"} and answer["key"] == field
                 and answer["value"] in plan["candidates"] and field not in answers, "answer_outside_menu")
            answers[field] = answer["value"]
        need(plan["state"] == "ready", "unresolved_workflow")
        proposed_digest = "0" * 64 if mode == "wrong-plan" else digest(plan)
        peer.send("propose", plan_digest=proposed_digest)
        _, approved = peer.receive("approve")
        need(set(approved) == {"plan_digest", "requester", "policy"}
             and approved["plan_digest"] == digest(plan), "approval_plan_mismatch")
        proofs = {"policy": approved["policy"], "actors": {
            "Sita": approved["requester"], "Rama": sign(key("Rama"), approval("actor", plan, "Rama"))}}
        try:
            record = execute(task, snapshot, answers, proofs, actors, authority)
        except ValueError as err:
            raise Stop("signature_or_approval_rejected") from err
        if mode == "changed-result":
            record = deepcopy(record)
            record["events"][0]["status"] = "blocked"
        peer.send("result", record=record)
    except PeerRejected:
        return
    except Stop as err:
        peer.send("reject", reason=str(err))


def requester(mode):
    source, snapshot, actors, authority = fixtures(mode)
    task = parse_paragraph(source)
    owner_answers = configured_intent(mode)
    answers, transcript, report = {}, [], {}
    with subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()), "--worker", "--case", mode],
                          cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as process:
        peer = Peer("Sita", "Rama", mode, process.stdout, process.stdin, transcript)
        try:
            peer.send("request", source=source, snapshot_digest=digest(snapshot))
            while True:
                kind, received = peer.receive("clarify", "propose")
                local = review(task, snapshot, answers)
                if kind == "propose":
                    need(local["state"] == "ready" and received == {"plan_digest": digest(local)},
                         "proposal_mismatch")
                    break
                need(local["state"] == "clarifying" and received == local, "clarification_mismatch")
                field = local["key"]
                need(field in owner_answers and field not in answers
                     and owner_answers[field] in local["candidates"], "owner_answer_unavailable")
                value = owner_answers[field]
                peer.send("answer", key=field, value="outside_menu" if mode == "unlicensed-answer" else value)
                answers[field] = value
            signature = sign(key("Sita"), approval("actor", local, "Sita"))
            peer.send("approve", plan_digest=digest(local),
                      requester="not-a-signature" if mode == "bad-signature" else signature,
                      policy=policy_proof(local, task, snapshot, answers, mode))
            _, result = peer.receive("result")
            need(set(result) == {"record"} and replay(result["record"], task, snapshot, answers, actors, authority),
                 "replay_mismatch")
            record = result["record"]
            events = [{"step": e["id"], "status": e["status"], "object": e["object"], "at": e["at"]}
                      for e in record["events"]]
            report.update(state="verified", plan_digest=digest(local), answers=answers, events=events,
                          scoped_steps=[s["id"] for s in local["steps"] if s["start"] is not None])
        except Stop as err:
            if not isinstance(err, PeerRejected) and str(err) != "replay_mismatch":
                peer.send("reject", reason=str(err))
            report.update(state="rejected", reason=str(err))
        finally:
            # Close the exchange even when the requester rejects a proposal.
            process.stdin.close()
            if process.wait(timeout=5):
                raise RuntimeError("worker did not exit cleanly")
    return {**report, "transcript": transcript}


def accept(mode, outcome):
    """The pass criteria are explicit before running, even for denied effects."""
    path = [frame["kind"] for frame in outcome["transcript"]]
    prefix = ["request", "clarify", "answer", "clarify", "answer", "propose"]
    if mode in EXPECTED_FAILURE:
        paths = {
            "unlicensed-answer": ["request", "clarify", "answer", "reject"],
            "wrong-plan": prefix + ["reject"],
            "bad-signature": prefix + ["approve", "reject"],
            "changed-result": prefix + ["approve", "result"],
        }
        return (outcome["state"] == "rejected" and outcome["reason"] == EXPECTED_FAILURE[mode]
                and path == paths[mode] and "events" not in outcome)
    expected = ["denied", "blocked"] if mode == "no-grant" else ["completed", "completed"]
    alternate = mode == "alternative-intent"
    scope = ["send", "readback"] if alternate else ["send"]
    object_id, gap = ("noteA", 900) if alternate else ("noteB", 2700)
    return (outcome["state"] == "verified" and path == prefix + ["approve", "result"]
            and outcome["answers"] == {"scope.deadline": scope, "step.send.object": object_id}
            and outcome["scoped_steps"] == scope
            and [(e["step"], e["object"], e["status"]) for e in outcome["events"]]
                == [("send", object_id, expected[0]), ("readback", object_id, expected[1])]
            and outcome["events"][1]["at"] - outcome["events"][0]["at"] == gap
            and (mode != "no-grant" or all(e["evidence"] is None for e in
                 outcome["transcript"][-1]["payload"]["record"]["events"])))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case", choices=MODES)
    roles = p.add_mutually_exclusive_group()
    roles.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    roles.add_argument("--requester", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.worker:
        if args.case is None:
            p.error("worker case required")
        worker(args.case)
        return 0
    if args.requester:
        if args.case is None:
            p.error("requester case required")
        print(json.dumps(requester(args.case), ensure_ascii=False))
        return 0
    cases = (args.case,) if args.case else MODES
    results = {}
    for case in cases:
        run = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()),
                              "--requester", "--case", case], cwd=ROOT, timeout=15,
                             capture_output=True, text=True, encoding="utf-8")
        if run.returncode:
            raise RuntimeError(f"requester case {case} failed: {run.stderr}")
        outcome = json.loads(run.stdout)
        results[case] = {"passed": accept(case, outcome), **outcome}
    report = {"schema": "scl.rc4.local-peer-demo/1", "passed": sum(r["passed"] for r in results.values()),
              "total": len(results), "cases": results}
    if args.output:
        with args.output.open("x", encoding="utf-8") as out:
            json.dump(report, out, ensure_ascii=False, indent=2)
            out.write("\n")
    print(json.dumps({k: v for k, v in report.items() if k != "cases"}, indent=2))
    return 0 if all(r["passed"] for r in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
