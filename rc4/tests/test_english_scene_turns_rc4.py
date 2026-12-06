"""Contrast tests for scene-local turn tracking and quote-scoped I/you."""
import unittest
from core080.clause_interpretation_rc4 import interpret, verify_report


class SceneTurnTests(unittest.TestCase):
    def turns(self,source):
        report=interpret(source)
        self.assertTrue(verify_report(report))
        self.assertFalse(report["executable_candidates"])
        r=report["scene_turn_review"]
        self.assertFalse(r["executable_candidates"])
        for t in r["items"]:
            self.assertFalse(t["verified"] or t["authority_inferred"])
            for p in [t["quote"],t["speech_scope"],*[x["source_span"] for x in t["bindings"]]]:
                self.assertEqual(p["text"],source[p["start"]:p["end"]])
        return r["items"]

    def test_explicit_turn_roles_keep_speaker_and_addressee_separate(self):
        t,=self.turns('"Ana, I need you here," Ren said.')
        self.assertEqual(t["speaker"]["label"]["text"],"Ren")
        self.assertEqual(t["addressee"]["label"]["text"],"Ana")
        self.assertEqual([(x["role"],x["role_id"]) for x in t["bindings"]],
                         [("speaker",t["speaker"]["role_id"]),("addressee",t["addressee"]["role_id"])])

    def test_bounded_continuation_carries_supported_roles(self):
        a,b=self.turns('"Nora, wait," Priya said. "I will be back for you," she added.')
        self.assertEqual(b["prior_turn_id"],a["id"])
        self.assertEqual(b["speaker"]["label"]["text"],"Priya")
        self.assertEqual(b["addressee"]["label"]["text"],"Nora")
        self.assertEqual(b["speaker"]["state"],"continuation_candidate")

    def test_do_not_carry_by_proximity_alone(self):
        for bridge,tail in ((' ', 'she said.'), ('\n\n','she added.'), (' Eric arrived. ','she added.'),
                            ('\n\nCHAPTER II\n\n','she added.')):
            with self.subTest(bridge=bridge,tail=tail):
                _,b=self.turns('"Nora, wait," Priya said.'+bridge+'"I can see you," '+tail)
                self.assertIsNone(b["prior_turn_id"])
                self.assertIsNone(b["speaker"]["label"])
                self.assertIsNone(b["addressee"]["label"])

    def test_other_tag_patterns_with_governed_recipient(self):
        for tag in ("Ren said to Ana.", "said Ren to Ana."):
            with self.subTest(tag=tag):
                t,=self.turns('"I asked you," '+tag)
                self.assertEqual([t[k]["label"]["text"] for k in ("speaker","addressee")],["Ren","Ana"])

    def test_competing_recipient_names_are_not_resolved(self):
        t,=self.turns('"Ana, I spoke to you," Ren said to Maya.')
        self.assertEqual(t["addressee"]["state"],"ambiguous")
        self.assertCountEqual([a["text"] for a in t["addressee"]["alternatives"]],["Ana","Maya"])
        self.assertIsNone(t["bindings"][-1]["role_id"])

    def test_unnamed_narrator_stable_but_addressee_not_recycled(self):
        a,b,c=self.turns('"I see you," I said. "I can call you," I added.\n\nCHAPTER II\n\n"I called you," I said.')
        self.assertEqual(a["speaker"]["role_id"],b["speaker"]["role_id"])
        self.assertNotEqual(b["speaker"]["role_id"],c["speaker"]["role_id"])
        self.assertNotEqual(a["addressee"]["role_id"],b["addressee"]["role_id"])
        self.assertTrue(all(x["speaker"]["label"] is None for x in (a,b,c)))

    def test_alias_only_with_explicit_prior_witness_and_no_conflict(self):
        a,=self.turns('Rina, also known as Kay, waited. "I will go," Kay said.')
        self.assertEqual(a["speaker"]["label"]["text"],"Rina")
        for src in ('"I will go," Kay said. Rina, also known as Kay, waited.',
                    'Rina, also known as Kay, waited.\nCHAPTER II\n"I will go," Kay said.'):
            t,=self.turns(src)
            self.assertEqual(t["speaker"]["label"]["text"],"Kay")
        t,=self.turns('Rina, also known as Kay, waited. May, also known as Kay, appeared. "I will go," Kay said.')
        self.assertEqual(t["speaker"]["state"],"ambiguous")

    def test_nested_literal_generic_or_incomplete_not_bound_as_ordinary_turn(self):
        a,=self.turns('''"I heard him say 'you are ready'," said Dana.''')
        self.assertFalse(a["bindings"])
        a,=self.turns('"Ana, you never know," said Ren.')
        self.assertEqual(a["bindings"][0]["state"],"generic_or_unresolved")
        self.assertIsNone(a["bindings"][0]["role_id"])
        self.assertFalse(self.turns('The phrase "I know you" is interesting.'))
        self.assertFalse(self.turns('Kira said, "I am on my way'))

    def test_reported_source_not_direct_and_explicit_narrator_kept_separate(self):
        a,=self.turns('The Captain said that the rain obliged her to "stay put".')
        self.assertEqual(a["form"],"embedded_report")
        self.assertFalse(a["bindings"])
        a,=self.turns('My name is Usha Rao.\n\n"I see you," I said.')
        self.assertEqual(a["speaker"]["label"]["text"],"Usha Rao")
        self.assertEqual(a["speaker"]["state"],"contextual_candidate")
