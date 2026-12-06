"""Grammar coverage repairs and non-admission controls for RC4."""
import json
from pathlib import Path
import unittest

from grammar.causal_roles_rc4 import analyze_cause, verify_report as verify_cause
from grammar.compound_rc4 import analyze as compound, verify_report as verify_compound
from grammar.consonant_boundary_rc4 import derive_voicing
from grammar.reverse_sandhi_rc4 import analyze as reverse, verify_report as verify_reverse


EIGHT = (
    ("compound","raktotpalam",("karmadhāraya","head","lotus")),
    ("compound","brāhmaṇakambalaḥ",("tatpuruṣa","head","blanket")),
    ("compound","ūḍharathaḥ",("bahuvrīhi","external","bearer")),
    ("reverse","jagadīśaḥ",("jagat","īśaḥ")),
    ("reverse","vāgīśaḥ",("vāk","īśaḥ")),
    ("nonfinite","rāmaḥ pustakam likhitum ārabhate",("onset_in_text","write")),
    ("nonfinite","pustakam ādāya ; sītā gacchati",("prior_event_before_main_event","take")),
    ("nonfinite","rāmaḥ phalam bhoktum gacchati",("purpose_in_text","eat")),
)


def evidence():
    results=[]
    for family,text,expected in EIGHT:
        if family=="compound":
            report=compound(text)
            assert verify_compound(report)
            row,=report["readings"]
            actual=(row["family"],row["referent"]["scope"],row["referent"]["kind"])
        elif family=="reverse":
            report=reverse(text,expected)
            assert verify_reverse(report)
            row,=report["readings"]
            actual=tuple(row["parts"])
            assert row["witness"]["rule"]=="8.2.39"
        elif family=="nonfinite":
            report=analyze_cause(text)
            assert verify_cause(report) and not report["causal_link_verified"] and not report["event_truth_verified"]
            row,=report["readings"]
            actual=(row["relation"]["kind"],row["relation"].get("embedded_action") or
                     row["grammatical_evidence"]["prior"]["semantic_action"])
        assert actual==expected and report["state"]=="review_only" and not report["executable_candidates"]
        results.append(dict(family=family,source=text,expected=expected,report=report))
    return results


class RepairTests(unittest.TestCase):
    def test_all_eight_are_now_covered(self):
        self.assertEqual(len(evidence()),8)

    def test_member_type_does_not_follow_from_spelling(self):
        valid=dict(construction="genitive",left=["guru","guru","person"],
                   right=["gṛha","gṛha","place"],paradigm="a_n",referent="house")
        self.assertEqual(compound("gurugṛham")["status"],"unsupported")
        passed=compound("gurugṛham",declarations=[valid])
        self.assertTrue(verify_compound(passed))
        row,=passed["readings"]
        self.assertEqual(row["witness"]["example_basis"],"caller_declared_not_independently_verified")
        self.assertEqual(row["referent"],{"scope":"head","kind":"house","identity":None})
        invalid={**valid,"left":["guru","guru","artifact"]}
        with self.assertRaises(ValueError):
            compound("gurugṛham",declarations=[invalid])
        self.assertEqual(compound("gurugṛham",referent_scope="external",declarations=[valid])["readings"],[])

    def test_consonant_forward_inverse_and_negatives(self):
        r=reverse("agnicidatra",["agnicit","atra","agnicidatra"])
        self.assertEqual(r["status"],"unresolved")
        self.assertEqual({tuple(x["parts"]) for x in r["readings"]},{("agnicidatra",),("agnicit","atra")})
        self.assertTrue(verify_reverse(r))
        self.assertEqual(derive_voicing("triṣṭup","atra")["output"],"triṣṭubatra")
        for a,b in (("jagat","ca"),("vāk","śaḥ"),("vāc","īśaḥ")):
            with self.subTest(a=a,b=b),self.assertRaises(ValueError):
                derive_voicing(a,b)
        self.assertEqual(reverse("jagatīśaḥ",["jagat","īśaḥ"])["readings"],[])

    def test_onset_is_not_completion_or_desire(self):
        for t,k in (("ārabhate","onset_in_text"),("icchati","desire_in_text"),("gacchati","purpose_in_text")):
            text=f"rāmaḥ patraṃ lekhitum {t}"
            row,=analyze_cause(text)["readings"]
            self.assertEqual(row["relation"]["kind"],k)
            self.assertEqual(row["relation"]["embedded_occurrence"],"not_established")
        row,=analyze_cause("rāmau phalaṃ bhoktum na ārabhete")["readings"]
        self.assertEqual(row["relation"]["matrix_polarity"],"negated_in_text")
        self.assertEqual(row["relation"]["completion"],"not_established")

    def test_prefixed_form_keeps_actual_object_and_does_not_invent_time(self):
        text="patraṃ  ādāya ; rāmau gamiṣyataḥ"
        row,=analyze_cause(text)["readings"]
        p=row["grammatical_evidence"]["prior"]
        self.assertEqual(p["formation"]["affix"],"lyap")
        self.assertEqual(p["arguments"]["karma"]["source_span"]["text"],"patraṃ")
        self.assertIsNone(p["independent_tense"])
        self.assertEqual([w["sutra"] for w in row["rule_witnesses"]],["3.4.21","7.1.37"])
        for text in ("sītā patraṃ ādāya ; rāmau gacchataḥ","rāmaḥ sītām bhoktum gacchati",
                     "rāmaḥ phalam likhitum ārabhate"):
            with self.subTest(text=text),self.assertRaises(ValueError):
                analyze_cause(text)


if __name__=="__main__":
    import sys
    if len(sys.argv)==2 and sys.argv[1].endswith(".json"):
        Path(sys.argv[1]).write_text(json.dumps(evidence(),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    else:
        unittest.main()
