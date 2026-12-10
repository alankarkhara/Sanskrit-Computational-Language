"""Regression checks for the browser adapter against the released engine."""
import unittest
from copy import deepcopy
from rc5_lab_bridge import Lab, SNAPSHOTS
from rc5.e446_hybrid import review_for_display

DEADLINE = ("Have Sita share noteA with Rama at 2027-01-02T10:00:00Z before 2027-01-02T11:00:00Z. "
            "Then have Rama read it at 2027-01-02T11:00:00Z.")
VERSION = "Have Sita read noteB at 2027-01-02T10:00:00Z."
class BrowserBridge(unittest.TestCase):
    def test_protected_report_parity_and_deadline_branches(self):
        lab=Lab()
        for i in range(2):
            result=lab.reset(DEADLINE,"workflow",None)
            ctx=deepcopy(SNAPSHOTS["workflow"])
            expected=review_for_display(dict(source=DEADLINE,language="english",context=ctx))
            self.assertEqual(result["report"],expected["protected_report"])
            self.assertEqual(result["question"]["text"],expected["display_question"])
            q=result["question"]
            option=q["options"][i]
            row=lab.respond(q["token"],option["answer"])["active"][0]
            self.assertEqual("steps 1 and 2" in option["label"],
                             "scheduled_time_conflicts_with_deadline" in row["reviews"][1]["blockers"])
            self.assertFalse(row["authorized"])
            self.assertFalse(row["executed"])
    def test_stale_and_invalid_choice(self):
        lab=Lab()
        q=lab.reset(VERSION,"workflow",None)["question"]
        with self.assertRaises(ValueError):
            lab.respond(q["token"],"unlisted choice")
        lab.reset(VERSION,"workflow",None)
        with self.assertRaises(ValueError):
            lab.respond(q["token"],q["options"][0]["answer"])
    def test_date_and_status_boundary(self):
        lab=Lab()
        text="Have Sita read noteA on 2027-01-02."
        self.assertEqual(lab.reset(text,"workflow",None)["dialogue"]["source_issue"]["code"],"calendar_zone_required")
        r=lab.reset(text,"workflow","America/Vancouver")
        self.assertEqual(r["active"][0]["semantic"][0]["schedule"]["at"]["precision"],"date")
        for text in ("Has Sita read noteB?","Have Sita read noteB."):
            r=lab.reset(text,"workflow",None)
            self.assertEqual(r["report"]["mode"],"ordinary_prose")
            self.assertEqual(r["report"]["source"],text)
            self.assertIn("supported",r["boundary"]["reason"])
    def test_hybrid_preserves_complete_text(self):
        lab=Lab()
        t=VERSION+" Discuss its significance."
        r=lab.reset(t,"workflow",None)["report"]
        self.assertEqual(r["mode"],"hybrid_scl")
        spans=sorted(r["local_hypotheses"]+r["residual_spans"],key=lambda s:s["start"])
        self.assertEqual("".join(x["source"] for x in spans),t)
        self.assertFalse(r["execution_eligible"])
