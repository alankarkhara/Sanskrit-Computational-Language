"""Bounded semantic-role recovery, precision, and source replay."""
from itertools import permutations
from copy import deepcopy
import unittest

from grammar.causal_roles_rc4 import analyze_cause, verify_report
from rc4_source_destination_check import run


class SourceDestinationTests(unittest.TestCase):
    def test_ablations_and_full_report_control_invariance(self):
        check = run()
        self.assertEqual(check["summary"]["controls"], {"preserved":11,"total":11})

    def test_fear_source_is_not_departure_or_threat(self):
        out = analyze_cause("rāmaḥ corāt bibheti")
        row, = out["readings"]
        self.assertEqual(set(row["bindings"]), {"experiencer","fear_source"})
        self.assertEqual(row["relation"]["actual_threat"], "not_established")
        self.assertEqual([r["sutra"] for r in row["rule_witnesses"]], ["1.4.25","2.3.28"])
        self.assertFalse(out["causal_link_verified"])

    def test_destination_case_alternation_is_order_independent(self):
        for goal, case in (("grāmam","dvitīyā"),("grāmāya","caturthī")):
            for tokens in permutations(("rāmaḥ","gṛhāt",goal,"gacchati")):
                with self.subTest(tokens=tokens):
                    result = analyze_cause(" ".join(tokens))
                    row, = result["readings"]
                    self.assertEqual({k:v["lemma"] for k,v in row["bindings"].items()},
                                     {"mover":"rāma","departure":"gṛha","destination":"grāma"})
                    self.assertEqual(row["bindings"]["destination"]["case"],case)
                    ids = {v["sutra"] for v in row["rule_witnesses"]}
                    self.assertIn("2.3.12" if case=="caturthī" else "2.3.2", ids)
                    self.assertEqual(row["relation"]["arrival"],"not_established")

    def test_exact_source_spans_and_replay(self):
        source = "  rāmaḥ\t  corād  bibheti   "
        out = analyze_cause(source)
        row, = out["readings"]
        for span in (row["finite_verb_span"], *(v["span"] for v in row["bindings"].values())):
            self.assertEqual(span["text"], source[span["start"]:span["end"]])
        self.assertIn("boundary_normalization", row["bindings"]["fear_source"])
        self.assertTrue(verify_report(out))
        changed = deepcopy(out)
        changed["readings"][0]["bindings"]["fear_source"]["span"]["text"] = "corāt"
        self.assertFalse(verify_report(changed))
        with self.assertRaises(ValueError):
            analyze_cause("corād rāmaḥ bibheti")

    def test_unresolved_people_and_fear_source_ask(self):
        for source, missing in (("saḥ bibheti",["experiencer","fear_source"]),
                                ("rāmaḥ bibheti",["fear_source"]),
                                ("sā grāmāya gacchati",["mover"])):
            with self.subTest(source=source):
                report = analyze_cause(source)
                self.assertEqual(report["status"],"clarification_required")
                self.assertEqual([q["role"] for q in report["readings"][0]["questions"]],missing)
                self.assertEqual(report["executable_candidates"],[])

    def test_negated_fear_or_motion_does_not_assert_it(self):
        for source in ("rāmaḥ corāt na bibheti","rāmaḥ grāmāya na gacchati"):
            row, = analyze_cause(source)["readings"]
            self.assertEqual(row["relation"]["polarity"],"negated_in_text")
            self.assertEqual(row["negation"]["text"],"na")
        with self.assertRaises(ValueError):
            analyze_cause("na rāmaḥ corāt bibheti")

    def test_competing_destinations_and_mixed_frames_are_not_guessed(self):
        for source in ("rāmaḥ grāmam gṛhāya gacchati", "rāmaḥ grāmāya gacchati gacchati",
                       "rāmaḥ corāt bibheti gacchati", "rāmaḥ bālam grāmāya gamayati",
                       "rāmaḥ grāmāya adhvānam gacchati"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                analyze_cause(source)


if __name__ == "__main__":
    unittest.main()
