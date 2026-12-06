"""Pre-specified fresh component readings, abstentions, and scope checks."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import unittest

from core080.clause_interpretation_rc4 import interpret, verify_report

FIXTURE = Path(__file__).resolve().parents[1] / "rc4_examples" / "clause_review_fresh.json"
EXPECTED = "b571710bb3dc386a0965caa9ff614bb9b783a5b1aa1abea778448e3fbf093e56"

class ClauseTimeGrantsRC4(unittest.TestCase):
    def test_frozen_fresh_fixture(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(), EXPECTED)

    def test_replay_cannot_upgrade_stated_access(self):
        src = "A person retains the highest permission across all sources."
        report = interpret(src)
        index, = [i for i,c in enumerate(report["clause_hypotheses"][0]["cues"])
                  if c["type"] == "grant_precedence_relation"]
        cue = report["clause_hypotheses"][0]["cues"][index]
        self.assertFalse(cue["verified"])
        forged = deepcopy(report)
        forged["clause_hypotheses"][0]["cues"][index]["verified"] = True
        self.assertFalse(verify_report(forged))

    def test_ambiguous_day_part_does_not_become_deadline(self):
        node, = interpret("The inspectors were due to meet early the next morning.")["clause_hypotheses"]
        self.assertEqual(node["deadlines"], [])
        self.assertEqual(node["relative_times"][0]["day_part"], "morning")
        self.assertIsNone(node["relative_times"][0]["timestamp"])

def verify_spans(test, obj, source):
    if isinstance(obj, dict):
        if {"start", "end", "text"} <= obj.keys():
            a, b = obj["start"], obj["end"]
            test.assertTrue(0 <= a < b <= len(source))
            test.assertEqual(source[a:b], obj["text"])
        for val in obj.values():
            verify_spans(test, val, source)
    elif isinstance(obj, list):
        for val in obj:
            verify_spans(test, val, source)

def component_case(case):
    def check(self):
        report = interpret(case["text"])
        self.assertEqual(report["state"], "review_only")
        self.assertFalse(report["executable_candidates"])
        self.assertTrue(verify_report(report))
        verify_spans(self, report, case["text"])
        nodes = report["clause_hypotheses"]
        self.assertTrue(all(not n["permission_inferred"] for n in nodes))
        times = [(n, t) for n in nodes for t in n["relative_times"]]
        grants = [(n, g) for n in nodes for g in n["cues"] if g["type"].startswith("grant_")]
        if case["kind"] == "refusal":
            self.assertEqual((times, grants), ([], []))
        elif "part" in case:
            (node, time), = times
            self.assertFalse(grants)
            self.assertEqual(time["day_part"], case["part"])
            self.assertEqual(time["qualifier"], case.get("qualifier"))
            self.assertIsNone(time["timestamp"])
            self.assertFalse(time["verified"])
            self.assertEqual([x["text"] for x in time["anchor_candidates"]],
                             [case["anchor"]] if "anchor" in case else [])
            self.assertTrue(any("exact time" in q for q in node["questions"]))
            if case["kind"] == "clarification":
                self.assertTrue(any("which event or date" in q for q in node["questions"]))
        else:
            (node, grant), = grants
            self.assertFalse(times)
            self.assertFalse(grant["verified"])
            self.assertEqual(node["context"] == "quoted_data", case.get("quoted", False))
            if case["grant"] == "policy":
                self.assertEqual(grant["type"], "grant_precedence_relation")
                self.assertEqual(grant["relation"], "highest_stated_across_sources")
            else:
                self.assertEqual(grant["type"], "grant_contrast")
                self.assertEqual(grant["remaining_source"]["text"], case["channel"])
                self.assertEqual(grant["stated_effective_level"], "edit")
                self.assertIn("view", grant["changed_level"]["text"].lower())
                self.assertIn("edit", grant["remaining_level"]["text"].lower())
    return check

for row in json.loads(FIXTURE.read_text()):
    setattr(ClauseTimeGrantsRC4, "test_" + row["id"].replace("-", "_"), component_case(row))
