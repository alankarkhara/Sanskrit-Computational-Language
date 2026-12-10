"""Separation of role, identity, uncertainty, and quoted source scope."""
import unittest
from hashlib import sha256

from core080.english_attribution_links_rc4 import QuoteRole, RoleIdentity, compose, review_links
from core080.english_booknlp_bridge_rc4 import Provider
from core080.clause_interpretation_rc4 import span


class AttributionLinksTests(unittest.TestCase):
    def review(self,text,provider=None):
        a=text.index('"')
        b=text.index('"',a+1)+1
        r=review_links(text,(a,b),(max(0,a-400),min(len(text),b+400)),provider)
        self.assertFalse(r["authority_inferred"] or r["executable_candidates"])
        return r

    def test_quote_role_survives_without_character_identity(self):
        r=self.review('"I will stay," she told the doctor.')
        a=r["roles"]
        self.assertEqual(a["speaker"]["state"],"unresolved_identity")
        self.assertEqual(a["addressee"]["state"],"unresolved_identity")
        self.assertEqual(a["speaker"]["role_mentions"][0]["text"],"she")
        self.assertEqual(a["addressee"]["role_mentions"][0]["text"],"the doctor")

    def test_definitions_compose_in_both_orders_without_nearest_name_guess(self):
        for s in ("The doctor was Ada.", "Ada was the doctor."):
            with self.subTest(s=s):
                r=self.review(s+' Nora waited nearby. "I will stay," she told the doctor.')
                a=r["roles"]["addressee"]
                self.assertEqual(a["label"]["text"],"Ada")
                self.assertIsNone(r["roles"]["speaker"]["label"])
                self.assertEqual(a["paths"][0]["identity_rule"],"explicit_chapter_definition")
                self.assertNotEqual(a["paths"][0]["role_evidence"],a["paths"][0]["identity_evidence"])

    def test_definitions_do_not_cross_scene_or_use_future_or_quoted_name(self):
        for s in ('The doctor was Ada.\nCHAPTER II\n"I will stay," she told the doctor.',
                  '"I will stay," she told the doctor. The doctor was Ada.',
                  '"The doctor was Ada," she said.\n\n"I will stay," she told the doctor.'):
            with self.subTest(s=s):
                r=self.review(s)
                self.assertIsNone(r["roles"]["addressee"]["label"])

    def test_competing_role_to_person_edges_remain_distinct(self):
        r=self.review('The doctor was Ada. The doctor was Rina. "I will stay," she told the doctor.')
        a=r["roles"]["addressee"]
        self.assertEqual(a["state"],"competing_identities")
        self.assertCountEqual([x["text"] for x in a["alternatives"]],["Ada","Rina"])

    def test_explicit_alias_and_split_inverted_tag(self):
        q=self.review('The doctor was Ada. "I will stay," said the doctor to Nora.')
        self.assertEqual(q["roles"]["speaker"]["label"]["text"],"Ada")
        self.assertEqual(q["roles"]["addressee"]["label"]["text"],"Nora")
        self.assertIn("separate_recipient_suffix",q["normalizations"])
        r=self.review('Ada, also known as Robin, looked up. "I will stay," Robin told Nora.')
        self.assertEqual(r["roles"]["speaker"]["label"]["text"],"Ada")

    def test_explicit_chain_and_cycle(self):
        s='Ada, also known as Robin, stayed. The doctor was Robin. "I will stay," she told the doctor.'
        x=self.review(s)["roles"]["addressee"]
        self.assertEqual(x["label"]["text"],"Ada")
        self.assertEqual(len(x["paths"][0]["definition_chain"]),2)
        self.assertEqual(self.review(s)["recommendation"]["addressee"]["label"]["text"],"Ada")
        s='Ada, also known as Robin, stayed. Robin, also known as Ada, sat. "I will stay," she told Ada.'
        x=self.review(s)["roles"]["addressee"]
        self.assertIsNone(x["label"])
        self.assertEqual(x["state"],"identity_definition_cycle_or_budget")
        self.assertIsNone(self.review(s)["recommendation"]["addressee"]["label"])

    def test_independent_conflict_is_not_overwritten(self):
        r=self.review('Ana said to Rina: "I will stay," Nora told Lydia.')
        self.assertIsNone(r["roles"]["speaker"]["label"])
        self.assertIsNone(r["roles"]["addressee"]["label"])

    def test_model_advice_does_not_create_a_named_coreference(self):
        s='Dara appeared. "I will stay," she told the doctor.'
        a=s.index('"');b=s.index('"',a+1)+1
        p=s.index('she');q=span(s,a,b)
        ext=Provider(sha256(s.encode()).hexdigest(),{(a,b):[dict(
            quote=q,mention=span(s,p,p+3),label=span(s,0,4),cluster_conflict=False)]})
        r=self.review(s,ext)
        x=r["roles"]["speaker"]
        self.assertIsNone(x["label"])
        self.assertTrue(any(not y["supported"] and y["label"]["text"]=="Dara" for y in x["paths"]))

    def test_invalid_or_detached_edges_are_rejected(self):
        s='Ada spoke to Bea.'
        with self.assertRaisesRegex(ValueError,"invalid role edge"):
            compose(s,[QuoteRole("speaker",span(s,0,3),span(s,13,16),"irrelevant")],[])
        with self.assertRaisesRegex(ValueError,"invalid identity edge"):
            compose(s,[],[RoleIdentity(span(s,0,3),span(s,13,16),span(s,0,3),"irrelevant",True)])

    def test_scope_excludes_nested_quotes_and_preserves_no_role_state(self):
        r=self.review('The phrase "I will stay" is printed here.')
        self.assertEqual(r["roles"]["speaker"]["state"],"no_role_link")
        self.assertEqual(r["roles"]["addressee"]["state"],"no_role_link")
