"""Multilingual source marks, semantic scope, and action-authority boundaries."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from core080.discourse_surface_rc4 import analyze, inspect, review_discourse, verify_report
from core080.english_prose_rc4 import translate
from core080.grounded089 import Ed25519PrivateKey, pubkey, sign
from core080.paragraph_rc4 import approval, execute, parse_paragraph, review, replay, rule

T="2026-12-07T18:05:00Z"
T2="2026-12-07T18:10:00Z"
ROOT=Path(__file__).resolve().parents[1]

class DiscourseRC4(unittest.TestCase):
    def setUp(self):
        self.snap=json.loads((ROOT/"rc4_examples/snapshot.json").read_text())
    def act(self,source,**ctx):
        d=analyze(source,**ctx)
        return review_discourse(source,self.snap,selected="reading1",review_digest=d["review_digest"],**ctx)
    def test_same_restriction_from_english_and_hindi(self):
        samples=(("actor",f"Only Sita is to read noteA at {T}.",f"केवल Sita, noteA को {T} पर पढ़ें।"),
                 ("object",f"Have Sita read only noteA at {T}.",f"Sita, केवल noteA को {T} पर पढ़ें।"))
        for axis,en,hi in samples:
            with self.subTest(axis=axis):
                x=analyze(en)
                y=analyze(hi,profile="hi")
                c=x["candidates"]["reading1"]
                self.assertEqual(c["paragraph"],y["candidates"]["reading1"]["paragraph"])
                self.assertEqual(parse_paragraph(c["native"]),c["paragraph"])
                self.assertEqual(c["paragraph"]["steps"][0]["exclusive_focus"],axis)
                self.assertEqual(x["focus_hints"][0]["historical"]["role"],"kartā" if axis=="actor" else "karma")
                self.assertEqual(y["source_alignment"][0]["original"]["text"],"केवल")
                self.assertNotEqual(x["review_digest"],y["review_digest"])

    def test_actor_and_object_exclusivity_differ_in_paragraph(self):
        actor=f"Have only Sita read noteA at {T}."
        obj=f"Have Sita read only noteA at {T}."
        bad_actor=f" Have Rama read noteA at {T2}."
        bad_obj=f" Have Sita read noteB at {T2}."
        for focus,bad in ((actor,bad_actor),(obj,bad_obj)):
            with self.subTest(focus=focus), self.assertRaisesRegex(ValueError,"exclusive .* focus conflicts"):
                self.act(focus+bad)
        self.assertEqual(self.act(actor+bad_obj)["review"]["focus_witnesses"][0]["axis"],"actor")
        self.assertEqual(self.act(obj+bad_actor)["review"]["focus_witnesses"][0]["axis"],"object")

    def test_catalog_observe_alias_cannot_bypass_exclusivity(self):
        self.snap["types"]["Document"]["operations"]["inspect"]={"effect":"observe","evidence":[]}
        d=analyze(f"Have only Sita read noteA at {T}. Have Rama read noteA at {T2}.")
        task=deepcopy(d["candidates"]["reading1"]["paragraph"])
        task["steps"][1]["verb"]="inspect"
        with self.assertRaisesRegex(ValueError,"exclusive actor focus"):
            review(task,self.snap)

    def test_source_should_and_unattached_only_do_not_create_actions(self):
        for source,reason in (
            (f"Only Sita should read noteA at {T}.","directive_force"),
            (f"Have Sita only read noteA at {T}.","focus_scope"),
            (f"Have only Sita read only noteA at {T}.","focus_scope"),
            (f"Have Sita read only a Document at {T}.","focus_binding"),
            (f"Have only Sita share noteA with Rama at {T}.","focus_binding"),
        ):
            with self.subTest(reason=reason):
                d=analyze(source)
                self.assertEqual((d["state"],d["reason"],d["candidates"]),("clarify_source",reason,{}))

    def test_style_does_not_turn_into_exclusive_scope(self):
        for marker in ("*","**"):
            d=analyze(f"Have {marker}Sita{marker} read noteA at {T}.")
            self.assertEqual((d["state"],d["native_marker"]),("clarify_source","viśeṣa"))
            self.assertEqual(d["source_marks"]["emphasis"][0]["content"]["text"],"Sita")
            self.assertEqual(d["candidates"],{})
        src=f"Have Sita read noteA at {T}."
        d=analyze(src,emphasis=[{"start":5,"end":9}])
        self.assertEqual(d["reason"],"emphasis_scope")
        self.assertTrue(verify_report(d))
        with self.assertRaises(ValueError):analyze(src,emphasis=[{"start":5,"end":500}])
        with self.assertRaises(ValueError):analyze(src,emphasis=[{"start":5,"end":9},{"start":6,"end":9}])
        # Uppercase identifiers remain exact, not automatically focused.
        x=analyze(f"Have SITA read noteA at {T}.")
        self.assertEqual(x["focus_hints"],[])
        self.assertEqual(x["candidates"]["reading1"]["paragraph"]["steps"][0]["actor"],"SITA")

    def test_quoted_actions_within_other_text_never_lower(self):
        for lang,text in (
            ("en",f'Sita said “Read noteA at {T}.” Have Rama read noteB at {T2}.'),
            ("hi",f'“noteA को {T} पर पढ़ें।”'),
            ("ar",f'«اقرأ noteA عند {T}.»'),
            ("zh","「读取记录！」"),
        ):
            with self.subTest(lang=lang):
                d=analyze(text,profile=lang,addressee="Rama")
                self.assertEqual((d["reason"],d["native_marker"],d["candidates"]),("quotation","uddharaṇa",{}))
                self.assertTrue(any(m["quoted"] for m in d["source_marks"]["marks"]))
                self.assertTrue(verify_report(d))

    def test_question_forms_and_foreign_pause_spans(self):
        for lang,text in (("ar","متى تقرأ التقرير، يا مايا؟"),("zh","你读报告了吗？"),("hi","क्या आपने रिपोर्ट पढ़ी?"),
                          ("en","Did you read the report?")):
            with self.subTest(lang=lang):
                d=analyze(text,profile=lang)
                self.assertEqual((d["state"],d["native_marker"]),("review_only","praśna"))
                self.assertEqual(d["source_marks"]["marks"][-1]["span"]["text"],text[-1])
        self.assertEqual(inspect("متى، الآن؟","ar")["marks"][0]["kind"],"pause")
        self.assertEqual(analyze(f"Could you read noteA at {T}?",addressee="Sita")["native_marker"],"vinayānurodha")
        self.assertEqual(analyze(f"Could you read noteA at {T}? Have Rama read noteB at {T2}.")["state"],"clarify_source")

    def test_hindi_and_arabic_read_to_the_same_approved_workflow(self):
        samples=[("hi",f"noteA को {T} पर पढ़ें।"),("ar",f"اقرأ noteA عند {T}."),("en",f"Read noteA at {T}.")]
        rows=[]
        for lang,text in samples:
            with self.subTest(lang=lang):
                no=analyze(text,profile=lang)
                self.assertEqual((no["state"],no["reason"]),("clarify_source","addressee"))
                result=self.act(text,profile=lang,addressee="Sita")
                d=result["surface"]
                self.assertEqual(result["review"]["state"],"ready")
                for link in d["source_alignment"]:
                    s=link["original"]
                    self.assertEqual(text[s["start"]:s["end"]],s["text"])
                rows.append(result["review"]["steps"])
        self.assertEqual(rows,[rows[0]]*3)
        self.assertEqual(analyze(f"اقرأ noteA فقط عند {T}.",profile="ar")["reason"],"focus_scope")

    def test_bounded_sanskrit_analysis_keeps_force_and_focus_nonoperational(self):
        for text,axis in (("त्वम् एव पुस्तकम् पठ।","actor"),("पुस्तकम् एव पठ।","object")):
            with self.subTest(axis=axis):
                d=analyze(text,profile="sa-Deva")
                self.assertEqual(d["state"],"review_only")
                self.assertEqual(d["source_focus"]["axis"],axis)
                self.assertEqual(d["source_focus"]["span"]["text"],"एव")
                self.assertEqual(d["sanskrit_analysis"]["analyses"][0]["finite_verb"]["puruṣa"],"madhyama")
                self.assertEqual(d["candidates"],{})
        self.assertEqual(analyze("गमिष्यथ।",profile="sa-Deva")["sanskrit_analysis"]["force_classes"],["statement"])

    def test_unicode_is_not_normalized_lossily(self):
        marks=inspect("رقم 3٫14، هل قرأت؟","ar")["marks"]
        self.assertEqual([m["kind"] for m in marks],["decimal","pause","question"])
        self.assertEqual(inspect("Values 3.14 and 10 a.m. are visible.","en")["marks"][0]["kind"],"decimal")
        self.assertEqual(analyze("可以读取这个记录。",profile="zh")["state"],"requires_translation")
        self.assertEqual(inspect("श्लोकः॥","sa-Deva")["marks"][0]["kind"],"double_danda")
        for s in ('“Read noteA', 'Test ”', 'Test **bold*', 'Test \u202e data', 'Test \u200b data'):
            with self.subTest(s=s), self.assertRaises(ValueError):inspect(s,"en")
        with self.assertRaises(ValueError):inspect("x","xx")

    def test_punctuation_source_replay_not_grant_and_stale_review_fails(self):
        text=f"Have only Sita read noteA at {T}."
        chosen=self.act(text)
        report=chosen["surface"];plan=chosen["review"];task=chosen["paragraph"]
        p=Ed25519PrivateKey.generate();s=Ed25519PrivateKey.generate()
        owner={"Sita":pubkey(s)}
        proof=dict(policy=sign(p,approval("policy",plan)),actors={"Sita":sign(s,approval("actor",plan,"Sita"))})
        ev=execute(task,self.snap,{},proof,owner,pubkey(p))
        self.assertEqual(ev["events"][0]["status"],"denied")
        self.assertTrue(replay(ev,task,self.snap,{},owner,pubkey(p)))
        for altered in (text.replace(".","?"),text.replace("noteA","noteB")):
            with self.assertRaisesRegex(ValueError,"current"):
                review_discourse(altered,self.snap,selected="reading1",review_digest=report["review_digest"])
        altered=deepcopy(report); altered["source_marks"]["marks"]=[]
        self.assertFalse(verify_report(altered))

    def test_native_rules_and_focus_fail_closed_for_nonliteral_anchor(self):
        for quoted in (False,True):
            for question in (False,True):
                for unknown in (False,True):
                    self.assertEqual(rule("may_lower_discourse",quoted=quoted,information_question=question,unresolved=unknown),
                                     not (quoted or question or unknown))
        d=translate(f"Have Sita read a Document at {T}.")
        task=d["candidates"]["reading1"]["paragraph"]
        task["steps"][0]["exclusive_focus"]="object"
        with self.assertRaisesRegex(ValueError,"one explicit actor and object"):
            review(task,self.snap)

if __name__=="__main__":unittest.main()
