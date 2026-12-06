"""Chapter reporting and address witnesses without any external model."""
from hashlib import sha256
import unittest

from core080.clause_interpretation_rc4 import span
from core080.english_booknlp_bridge_rc4 import Provider
from core080.english_chapter_review_rc4 import review_chapter


class ChapterWitnessTests(unittest.TestCase):
    def report(self,s,q,mention=None,alias=None,clash=False):
        a=s.index(q); b=a+len(q)
        provider=None
        if mention:
            at=s.index(mention); x=s.index(alias)
            model=dict(mention=span(s,at,at+len(mention)),label=span(s,x,x+len(alias)),
                       quote=span(s,a,b),cluster_conflict=clash)
            provider=Provider(sha256(s.encode()).hexdigest(),{(a,b):[model]})
        r=review_chapter(s,(a,b),(0,len(s)),provider)
        self.assertFalse(r["authority_inferred"] or r["executable_candidates"])
        return r

    def named(self,r,k,where="chapter"):
        a=r[where][k]["label"]
        return a and a["text"]

    def test_explicit_voice_onset_without_terminal_period(self):
        r=self.report('Dara burst forth with indignation\n\n"I will stay!"','"I will stay!"')
        self.assertEqual(self.named(r,"speaker"),"Dara")

    def test_elliptical_terminal_punctuation_keeps_postposed_attribution(self):
        r=self.report('"I will stay!..." cried Dara, warmly.','"I will stay!..."')
        self.assertEqual(self.named(r,"speaker"),"Dara")

    def test_controlled_complement_matches_anonymous_reporting_subject(self):
        s='Mina closed the window. After a pause, she went so far as to say--\n\n"I will stay."'
        r=self.report(s,'"I will stay."','she','Mina')
        self.assertEqual(self.named(r,"speaker","hybrid"),"Mina")
        self.assertIsNone(self.named(r,"speaker"))
        self.assertEqual(r["hybrid"]["reason"],"scl_scope_corroborated")
        r=self.report(s,'"I will stay."','window','Mina')
        self.assertIsNone(self.named(r,"speaker","hybrid"))
        r=self.report(s,'"I will stay."','she','Mina',True)
        self.assertEqual(r["hybrid"]["reason"],"conflicting_character_cluster")
        self.assertIsNone(self.named(r,"speaker","hybrid"))

    def test_medial_vocative_works_separately_from_speaker_identity(self):
        s='Mina closed the window. At length she replied:\n\n"Do not be afraid, Dara, if I stay."'
        r=self.report(s,'"Do not be afraid, Dara, if I stay."','she','Mina')
        self.assertEqual(self.named(r,"speaker","hybrid"),"Mina")
        self.assertEqual(self.named(r,"addressee"),"Dara")

    def test_unrelated_or_ambiguous_reference_does_not_ground_turn(self):
        for s,q in (
            ('Dara burst out laughing.\n\n"I will stay."','"I will stay."'),
            ('Dara stood still.\n\n"I will stay."','"I will stay."'),
            ('Dara did not speak.\n\n"I will stay."','"I will stay."'),
            ('Dara stayed quiet. She considered the phrase "I will stay."','"I will stay."'),
            ('Dara closed the window.\n\nCHAPTER II\n\n"I will stay."','"I will stay."'),
        ):
            with self.subTest(s=s):
                self.assertIsNone(self.named(self.report(s,q),"speaker"))

    def test_bare_chapter_heading_is_not_part_of_reporting_clause(self):
        q='"Do not worry, Nara, if I stay."'
        r=self.report("CHAPTER I\n\nAt length Kira replied:\n\n"+q,q)
        self.assertEqual(self.named(r,"speaker"),"Kira")
        self.assertEqual(self.named(r,"addressee"),"Nara")

    def test_list_name_not_recipient(self):
        q='"Do you remember the witnesses, including Dara, if you were there?"'
        r=self.report('At length Nina replied: '+q,q)
        self.assertIsNone(self.named(r,"addressee"))
