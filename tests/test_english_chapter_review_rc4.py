"""Chapter context and BookNLP source-alignment contrasts (no model downloads)."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from core080.english_booknlp_bridge_rc4 import Provider, read_output
from core080.english_chapter_review_rc4 import review_chapter
from core080.clause_interpretation_rc4 import span


def query(source):
    a=source.rindex('"I will help you,"')
    return (a,a+len('"I will help you,"'))


class ChapterContextTests(unittest.TestCase):
    def test_full_chapter_explicit_narrator_beyond_any_local_window(self):
        source="My name is Ada Chen.\n\n"+("The corridor had been painted green.\n\n"*130)+'"I will help you," I said.'
        target=query(source)
        r=review_chapter(source,target,(target[0],len(source)))
        self.assertIsNone(r["excerpt"]["turn"]["speaker"]["label"])
        self.assertEqual(r["chapter"]["speaker"]["state"],"chapter_named_narrator")
        self.assertEqual(r["chapter"]["speaker"]["label"]["text"],"Ada Chen")
        self.assertFalse(r["authority_inferred"] or r["executable_candidates"])

    def test_conflict_chapter_break_and_quoted_intro_not_narration(self):
        for source in (
            'My name is Ada.\n\nCHAPTER II\n\n"I will help you," I said.',
            'My name is Ada.\n\nMy name is Lou.\n\n"I will help you," I said.',
            '"My name is Ada," she said.\n\n"I will help you," I said.',
            '"I will help you," I said.\n\nMy name is Ada.',
        ):
            with self.subTest(source=source):
                a,b=query(source)
                self.assertIsNone(review_chapter(source,(a,b),(a,len(source)))["chapter"]["speaker"]["label"])

    def person_fixture(self,source,target,witness,name,cluster_conflict=False):
        a=source.index(witness)
        n=source.index(name)
        return Provider(sha256(source.encode()).hexdigest(),
                        {target:[dict(label=span(source,n,n+len(name)),mention=span(source,a,a+len(witness)),
                                      quote=span(source,*target),cluster_conflict=cluster_conflict)]})

    def test_hybrid_requires_same_source_scope_and_reporting_mention(self):
        src='Ada sat quietly.\n\n"I will help you," she said.'
        target=query(src)
        for word,conflict,expect in (('she',False,'Ada'),('sat',False,None),('she',True,None)):
            with self.subTest(word=word,conflict=conflict):
                p=self.person_fixture(src,target,word,'Ada',conflict)
                r=review_chapter(src,target,(0,len(src)),p)
                self.assertEqual((r['hybrid']['speaker']['label'] or {}).get('text'),expect)
                self.assertIsNone(r['hybrid']['addressee']['label'])

    def test_hybrid_does_not_replace_an_existing_speaker(self):
        src='Lena sat quietly.\n\n"I will help you," Ada said.'
        t=query(src);p=self.person_fixture(src,t,'Ada','Lena')
        r=review_chapter(src,t,(0,len(src)),p)
        self.assertEqual(r["hybrid"]["speaker"]["label"]["text"],"Ada")
        self.assertEqual(r["hybrid"]["reason"],"different_name_kept_separate")

    def test_provider_rejected_if_source_hash_different(self):
        src='Lena sat quietly.\n\n"I will help you," Ada said.'
        t=query(src);p=self.person_fixture(src,t,'Ada','Lena')
        changed=src.replace('Lena','Gina')
        with self.assertRaisesRegex(ValueError,"not aligned"):
            review_chapter(changed,t,(0,len(changed)),p)

    def test_exact_unicode_byte_and_character_alignment(self):
        s='Élan “Yes”'
        for encoded in (False,True):
            with TemporaryDirectory() as d:
                p=Path(d)
                toks=((0,0,4,'Élan'),(1,5,6,'“'),(2,6,9,'Yes'),(3,9,10,'”'))
                cv=lambda i:len(s[:i].encode()) if encoded else i
                (p/'a.tokens').write_text('token_ID_within_document\tword\tbyte_onset\tbyte_offset\n'+
                    ''.join(f'{i}\t{word}\t{cv(a)}\t{cv(b)}\n' for i,a,b,word in toks))
                (p/'a.entities').write_text('COREF\tstart_token\tend_token\tprop\tcat\n1\t0\t0\tPROP\tPER\n')
                (p/'a.quotes').write_text('quote_start\tquote_end\tmention_start\tmention_end\tchar_id\n1\t3\t0\t0\t1\n')
                provider=read_output(s,p,'a')
                self.assertEqual(provider.source_sha256,sha256(s.encode()).hexdigest())
                with self.assertRaisesRegex(ValueError,"do not align"):read_output(s.replace('Élan','Omar'),p,'a')

    def test_validations_do_not_guess_boundaries(self):
        s='"I will help you," she said.'
        with self.assertRaisesRegex(ValueError,"quote marks"):
            review_chapter(s,(1,len(s)-2),(0,len(s)))
        with self.assertRaisesRegex(ValueError,"out of bounds"):
            review_chapter(s,(0,17),(1,len(s)))
