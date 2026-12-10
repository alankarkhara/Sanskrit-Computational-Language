"""Core-gate unit tests without downloading or loading a language model."""
import unittest
from unittest.mock import patch
from core080.clause_interpretation_rc4 import interpret, verify_report
from core080.english_dependency_review_rc4 import _whole_report


def probe(role,label,reason=None):
    return dict(role=role,label=dict(text=label,start=0,end=len(label)),rejection=reason)


class DependencyPolicyTests(unittest.TestCase):
    def evaluate(self,text,predictions):
        with patch("core080.english_dependency_review_rc4._raw",return_value=predictions):
            r=_whole_report(text,None)
        self.assertEqual(r["base"],interpret(text))
        self.assertTrue(verify_report(r["base"]))
        self.assertFalse(r["executable_candidates"] or r["dependency_review"]["executable_candidates"])
        return r["dependency_review"]["items"]

    def test_accepts_evidence_as_candidate_only(self):
        t,=self.evaluate('Dora grumbled to Liam, "I see you."', [probe("speaker","Dora"),probe("addressee","Liam")])
        self.assertEqual(t["roles"]["speaker"]["state"],"candidate_only")
        self.assertEqual(t["roles"]["addressee"]["state"],"candidate_only")
        self.assertFalse(t["identity_verified"] or t["authority_inferred"])

    def test_conflicting_or_unsafe_evidence_abstains(self):
        t,=self.evaluate('Dora grumbled, "I see you."', [probe("speaker","Dora"),probe("speaker","Liam"),
                         probe("addressee","Ana","subordinate_or_nonlocal_reporting")])
        self.assertEqual(t["roles"]["speaker"]["state"],"ambiguous")
        self.assertIsNone(t["roles"]["addressee"]["candidate"])

    def test_native_label_is_never_overwritten(self):
        t,=self.evaluate('Dora said, "I see you."', [probe("speaker","Liam")])
        self.assertEqual(t["roles"]["speaker"]["state"],"native_kept_parser_disagreed")
        self.assertIsNone(t["roles"]["speaker"]["candidate"])

    def test_quote_integrity_gate(self):
        for text in ('Dora grumbled, "I see you.', '''Dora grumbled, "I heard the phrase 'you may go'."'''):
            with self.subTest(text=text):
                self.assertFalse(self.evaluate(text,[probe("speaker","Dora")]))

    def test_addressee_cannot_be_same_person_or_override_vocative(self):
        for text in ('Dora grumbled, "I see you."', 'Dora grumbled, "I see you, Ana."'):
            t,=self.evaluate(text,[probe("speaker","Dora"),probe("addressee","Dora")])
            self.assertIsNone(t["roles"]["addressee"]["candidate"])
