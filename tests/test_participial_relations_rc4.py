"""Keep cause, purpose and background distinct in review and wire replay."""
from copy import deepcopy
from itertools import permutations
import unittest

from grammar.causal_roles_rc4 import analyze_cause, verify_report
from rc4_context_peer_demo import CASES, run


class ParticipialContext(unittest.TestCase):
    def one(self, s):
        r=analyze_cause(s)
        self.assertEqual(r["state"],"review_only")
        self.assertIs(r["causal_link_verified"],False)
        self.assertIs(r["event_truth_verified"],False)
        self.assertEqual(r["executable_candidates"],[])
        item,=r["readings"]
        return r,item

    def test_documented_participial_contrasts(self):
        for s, label in (
            ("śayānāḥ bhuñjate yavanāḥ","accompanying_circumstance_in_text"),
            ("harim paśyan mucyate","reason_presented_in_text"),
            ("arjayan vasati","purpose_expressed_in_text"),
        ):
            with self.subTest(s=s):
                _,a=self.one(s)
                self.assertEqual(a["relation"]["kind"],label)
                self.assertEqual(a["relation"]["actor_relationship"],"shared_grammatical_actor")
                self.assertEqual({w["sutra"] for w in a["rule_witnesses"]},{"3.2.124","3.2.126"})

    def test_context_not_participle_ending_controls_relation(self):
        _,reason=self.one("harim paśyan mucyate")
        _,unknown=self.one("harim paśyan gacchati")
        self.assertEqual(reason["participle"]["span"]["text"],unknown["participle"]["span"]["text"])
        self.assertEqual(unknown["relation"]["kind"],"relation_needs_clarification")
        self.assertEqual(set(unknown["missing_roles"]),{"shared_actor","relation"})
        self.assertEqual(unknown["source_status"],"constructed_review_control")

    def test_ordinary_word_order_permutations_preserve_role_and_label(self):
        for words in permutations(("yavanāḥ","śayānāḥ","bhuñjate")):
            with self.subTest(words=words):
                _,a=self.one(" ".join(words))
                self.assertEqual(a["bindings"]["main_actor"]["lemma"],"yavana")
                self.assertEqual(a["relation"]["kind"],"accompanying_circumstance_in_text")

    def test_locative_background_patient_is_not_agent(self):
        report,a=self.one("saḥ goṣu duhyamānāsu gataḥ")
        self.assertEqual(report["status"],"clarification_required")
        self.assertEqual(a["bindings"]["background_patient"]["lemma"],"go")
        self.assertNotIn("background_actor",a["bindings"])
        self.assertEqual(a["bindings"]["main_actor"]["identity"],"unresolved_pronominal_antecedent")
        self.assertEqual(a["relation"]["actor_relationship"],"separate_event_roles_no_shared_actor_inferred")
        self.assertEqual(a["relation"]["phase"],"ongoing_background_event")
        self.assertEqual([q["role"] for q in a["questions"]],["main_actor"])

    def test_background_phase_is_not_observed_completion(self):
        _,a=self.one("goṣu dugdhāsu āgataḥ")
        self.assertEqual(a["relation"]["phase"],"completed_background_event")
        self.assertEqual(a["relation"]["event_truth"],"not_verified")
        self.assertEqual(a["relation"]["main_action"],"return")

    def test_boundaries_fail_closed(self):
        for s in (
            "śayānāḥ bhuñjate rāmaḥ", "paśyan mucyate", "harim paśyan vasati",
            "goṣu duhyamānāsu āgataḥ", "saḥ goṣu duhyamāneṣu gataḥ",
            "saḥ goṣu duhyamānāsu gacchati", "harim paśyan paṭhitum gacchati",
            "rāmaḥ na arjayan vasati", '"arjayan vasati"',
        ):
            with self.subTest(s=s),self.assertRaises(ValueError):
                analyze_cause(s)

    def test_unchanged_prior_time_clause_has_shared_actor_not_absolute(self):
        _,a=self.one("pustakam paṭhitvā ; rāmaḥ gacchati")
        self.assertEqual(a["relation"]["kind"],"prior_event_before_main_event")
        self.assertIn("kartā_shared_by_construction",a["grammatical_evidence"])

    def test_replay_preserves_offsets_case_and_relation(self):
        s="  saḥ\t goṣu duhyamānāsu gataḥ  "
        r,a=self.one(s)
        for span in (a["main_span"],a["participle"]["span"],a["bindings"]["background_patient"]["span"]):
            self.assertEqual(s[span["start"]:span["end"]],span["text"])
        self.assertTrue(verify_report(r))
        tampered=deepcopy(r)
        tampered["readings"][0]["relation"]["kind"]="reason_presented_in_text"
        self.assertFalse(verify_report(tampered))

    def test_two_programs_exchange_exact_reports_and_reject_altered_evidence(self):
        for name in CASES:
            with self.subTest(name=name):
                outcome=run(name)
                self.assertTrue(outcome["passed"])
                self.assertEqual(outcome["verdict"]["replayed"],name!="altered")


if __name__=="__main__":
    unittest.main()
