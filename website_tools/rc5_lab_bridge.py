"""Data-only bridge to frozen RC5; never calls any execution or advisory backend."""
from copy import deepcopy
import json
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.grounded089 import pubkey
from rc5 import integrated, e446_hybrid
from rc5.clarification_display import render_question

SNAPSHOTS = json.loads(Path(__file__).with_name("rc5_lab_snapshot.json").read_text(encoding="utf-8"))
ZONES = ("America/Vancouver", "UTC", "Asia/Kolkata")

def describe_answer(answer):
    value = json.loads(answer)
    if isinstance(value, dict) and {"value", "scope"} <= value.keys():
        steps = [s.removeprefix("step") for s in value["scope"]]
        return f'{value["value"]} applies to ' + ("step " + steps[0] + " only" if len(steps) == 1 else "steps " + " and ".join(steps))
    if isinstance(value, list) and value and all(isinstance(item,list) and len(item)==2 for item in value):
        return ", ".join(f"{identity} (version {version})" for identity, version in value)
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False)

class Lab:
    def __init__(self):
        self.key = Ed25519PrivateKey.generate()
        self.pub = pubkey(self.key)
        self.packet = None
        self.serial = 0

    def reset(self, source, snapshot, zone):
        if not isinstance(source,str) or not source.strip() or len(source)>4096:
            raise ValueError("Enter between 1 and 4,096 characters.")
        if snapshot not in SNAPSHOTS or (zone is not None and zone not in ZONES):
            raise ValueError("Unknown fictional context.")
        ctx = deepcopy(SNAPSHOTS[snapshot])
        if snapshot == "workflow":
            ctx["calendar_zone"] = zone
        self.serial += 1
        self.packet = dict(language="english", source=source, context=ctx)
        self.records = []
        self.session = f"rc5-web-review-{self.serial}"
        self.report = e446_hybrid.review_for_display(self.packet)["protected_report"]
        return self.result()

    def question(self):
        r = self.report
        if r["mode"] == "full_scl" and r["whole_review"]["route"] == "communication":
            return e446_hybrid.resume(self.packet, self.session, self.records, integrated.digest(self.records), self.pub)
        return None

    def current_token(self,q):
        return integrated.digest([self.session, self.records, q])

    def respond(self, token, answer):
        if self.packet is None:
            raise ValueError("Check an instruction first.")
        q = self.question()
        if not q or q.get("status")!="question" or token!=self.current_token(q):
            raise ValueError("That question is no longer current. Check the latest reading.")
        record = e446_hybrid.confirm(self.packet, self.session, self.records, integrated.digest(self.records), self.pub, answer, self.key)
        self.records.append(record)
        return self.result()

    def result(self):
        r = self.report
        q = self.question()
        rows = (r.get("whole_review") or {}).get("review", {}).get("candidates", [])
        # Only the engine chooses which readings survive clarification.
        remaining = set(q.get("remaining", [])) if q else set()
        if q and q.get("options"):
            remaining.update(key for opt in q["options"] for key in opt["candidates"])
        active = [row for row in rows if integrated.digest(row.get("semantic", [])) in remaining] if remaining else rows
        question = None
        if q and q["status"] == "question":
            question = dict(text=render_question(q, active), token=self.current_token(q),
                            options=[dict(answer=o["answer"], label=describe_answer(o["answer"])) for o in q["options"]])
        boundary = None
        if r["mode"] == "ordinary_prose":
            review = integrated.evaluate(self.packet)
            boundary = {k: review.get(k) for k in ("status", "reason", "code")}
        return dict(report=r, boundary=boundary, dialogue=q, question=question, active=active,
                    answers=[describe_answer(r["body"]["answer"]) for r in self.records])

_lab = Lab()

def dispatch(raw):
    message = json.loads(raw)
    if message["action"] == "check":
        response = _lab.reset(message["source"], message["snapshot"], message.get("zone"))
    elif message["action"] == "answer":
        response = _lab.respond(message["token"], message["answer"])
    else:
        raise ValueError("Unknown review operation.")
    return json.dumps(response, ensure_ascii=False)
