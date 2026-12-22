import unittest

from rc6.review import Document
from rc6.workflow import Person, analyze
from rc6.workplace import analyze_workplace

PEOPLE = [Person(a.lower(), a, (a,), "directory:" + a) for a in ("Isa", "Mina", "Ali")]
DOCS = [Document("budget", "Budget sheet", ("budget sheet",), provenance="folder:budget"),
        Document("minutes", "Minutes", ("minutes",), provenance="folder:minutes")]


class Workflow(unittest.TestCase):
    def analyze(self, text, documents=DOCS, people=PEOPLE):
        return analyze(text, documents, people, session="case", snapshot="one")

    def test_sentence_deadline_binds_to_delivery(self):
        text = "Have Mina email the budget sheet to Ali before 2027-02-04T08:30:00-08:00."
        result = self.analyze(text)
        self.assertEqual(result["status"], "represented")
        step, = result["steps"]
        self.assertEqual(step["time"]["kind"], "before")
        self.assertEqual(step["recipient"]["choices"][0]["id"], "ali")
        a = step["object"]["span"]
        self.assertEqual(text[a["start"]:a["end"]], "budget sheet")
        self.assertFalse(result["authorized"])
        self.assertFalse(result["executed"])

    def test_paragraph_preserves_guard_and_order(self):
        result = self.analyze("If Isa approves, have Mina review the budget sheet.\n\n"
                              "Then have Mina email it to Ali before 2027-02-04T18:00:00Z.\n"
                              "Also have Ali draft the minutes.")
        self.assertEqual(result["status"], "represented")
        p, q, r = result["steps"]
        self.assertEqual(p["guard"]["state"], "unverified")
        self.assertEqual(q["after_step"], 1)
        self.assertEqual(q["object"]["inherits_from"], 1)
        self.assertIsNone(r["after_step"])
        self.assertIsNone(r["time"])
        self.assertIsNone(r["guard"])

    def test_unavailable_evidence(self):
        r = self.analyze("Have Mina review the budget sheet.", documents=[])
        self.assertEqual(r["unresolved"], [{"step": 1, "field": "object", "reason": "missing_evidence"}])
        self.assertEqual(r["status"], "needs_clarification")

    def test_ambiguous_grounding_never_chooses(self):
        docs = DOCS + [Document("budget-draft", "Budget draft", ("budget sheet",), provenance="folder:draft")]
        r = self.analyze("Have Mina review the budget sheet. Then have Ali read it.", docs)
        self.assertEqual(r["status"], "needs_clarification")
        self.assertEqual(len(r["steps"][0]["object"]["choices"]), 2)
        self.assertEqual(r["steps"][1]["object"]["inherits_from"], 1)

    def test_negative_inputs_are_not_silently_truncated(self):
        for text in (
            "Have Mina email the budget sheet to Ali unless Isa objects.",
            "Have Mina review the budget sheet and update the chart.",
            "Have Mina review the budget sheet. Also have Ali read it.",
            "Have Mina email the budget sheet.",
            "Have Mina review the budget sheet before tomorrow.",
            "Have Mina review the budget sheet at 2027-02-31T08:00:00Z.",
            "Have Mina email the budget sheet to Ali or Isa.",
            "Have Mina review the budget sheet to Ali.",
        ):
            with self.subTest(text=text):
                r = self.analyze(text)
                self.assertEqual(r["status"], "unsupported")
                self.assertEqual(r["steps"], [])

    def test_workplace_entry_point(self):
        packet = {"source": "If Isa approves, have Mina review the budget sheet. Then have Ali read it.",
                  "language": "english", "context": {}}
        r = analyze_workplace(packet, DOCS, people=PEOPLE, session="case", snapshot="one")
        self.assertEqual(r["route"], "rc6_workflow_review")
        self.assertEqual(r["workflow_review"]["status"], "represented")

    def test_shared_approval_applies_to_both_and_keeps_time_scope(self):
        r = self.analyze("Only if Isa approves both steps, have Mina review the budget sheet "
                         "and then have Ali update the minutes now.")
        a, b = r["steps"]
        self.assertEqual(a["guard"]["steps"], [1, 2])
        self.assertEqual(b["guard"], a["guard"])
        self.assertEqual(b["after_step"], 1)
        self.assertIsNone(a["time"])
        self.assertEqual(b["time"], {"kind": "immediate", "value": None})
        self.assertFalse(r["authorized"])

    def test_negative_constraint_is_represented_not_executed(self):
        r = self.analyze("Have Mina review the budget sheet. Do not send it.")
        self.assertEqual(r["status"], "represented")
        self.assertEqual(r["restrictions"][0]["object"]["inherits_from"], 1)
        self.assertEqual(r["restrictions"][0]["action"], "send")
        self.assertEqual(len(r["steps"]), 1)
        self.assertFalse(r["executed"])

    def test_positive_and_negative_send_require_clarification(self):
        r = self.analyze("Have Mina email the budget sheet to Ali. Do not send it.")
        self.assertEqual(r["status"], "needs_clarification")
        self.assertEqual(r["unresolved"][0]["reason"], "possible_action_prohibition_conflict")
        self.assertFalse(r["authorized"])

    def test_never_guess_shared_scope_or_antecedent(self):
        sources = [
            "Only if Isa approves both steps, have Mina review the budget sheet.",
            "Only if Isa approves both steps, have Mina review the budget sheet. "
            "Then if Mina approves, have Ali read it.",
            "Have Mina review the budget sheet and then have Ali draft the minutes. Don't email it.",
            "Have Mina review the budget sheet. Do not send it. Do not edit it.",
        ]
        for source in sources:
            with self.subTest(source=source):
                r = self.analyze(source)
                self.assertEqual(r["status"], "unsupported")
                self.assertEqual(r["steps"], [])
