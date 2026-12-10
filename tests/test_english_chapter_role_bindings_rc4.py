"""Role bindings and the distinction between grammatical roles and coreference."""
from hashlib import sha256
import unittest

from core080.clause_interpretation_rc4 import span
from core080.english_chapter_review_rc4 import review_chapter
from core080.english_booknlp_bridge_rc4 import Provider


class ChapterRoleBindingTests(unittest.TestCase):
    def run_case(self,t,quote,candidate=None,pronoun=None):
        a=t.index(quote);b=a+len(quote)
        provider=None
        if candidate:
            z=t.index(candidate);p=t.index(pronoun)
            provider=Provider(sha256(t.encode()).hexdigest(),{(a,b):[dict(
                label=span(t,z,z+len(candidate)),mention=span(t,p,p+len(pronoun)),
                quote=span(t,a,b),cluster_conflict=False)]})
        r=review_chapter(t,(a,b),(0,len(t)),provider)
        self.assertFalse(r["authority_inferred"] or r["executable_candidates"])
        return r

    def labels(self,r):
        return [(r["hybrid"][k]["label"] or {}).get("text") for k in ("speaker","addressee")]

    def test_subject_roles_in_cleft_and_preposed_cause(self):
        self.assertEqual(self.labels(self.run_case(
            'It was Lena, who, after a pause, cried out on seeing her, "I can help you."',
            '"I can help you."')),["Lena",None])
        self.assertEqual(self.labels(self.run_case(
            'They were waiting, when Mr. Blake startled her, by saying, "I will stay. Amira, I need your help."',
            '"I will stay. Amira, I need your help."')),["Mr. Blake","Amira"])

    def test_perception_and_self_address(self):
        self.assertEqual(self.labels(self.run_case(
            'She heard the Fox say to itself, "I will stay!"','"I will stay!"')),["the Fox","the Fox"])
        self.assertEqual(self.labels(self.run_case(
            'She wanted to hear the Fox say to itself, "I will stay!"','"I will stay!"')),[None,None])

    def test_continued_subject_and_named_recipient_are_distinct(self):
        self.assertEqual(self.labels(self.run_case(
            'Dara thought she saw a path, and she said, therefore, "I will wait for you."',
            '"I will wait for you."')),["Dara",None])
        self.assertEqual(self.labels(self.run_case(
            'Dara thought she saw Owen, and she said, therefore, "I will wait for you."',
            '"I will wait for you."')),[None,None])

    def test_grammatical_speaker_slot_does_not_name_pronoun(self):
        s='Nora waited.\\n\\nThen, lowering her voice, she said to Ada, "I will stay."'.replace('\\n','\n')
        r=self.run_case(s,'"I will stay."','Nora','she')
        self.assertEqual(self.labels(r),[None,"Ada"])
        self.assertIn(r["hybrid"]["reason"],
                      {"reporting_pronoun_without_independent_identity","reporting_mention_not_corroborated"})

    def test_quoted_overt_recipient_without_named_or_inferred_speaker(self):
        r=self.run_case('"Now, Ada, tell me what happened."','"Now, Ada, tell me what happened."')
        self.assertEqual(self.labels(r),[None,"Ada"])
