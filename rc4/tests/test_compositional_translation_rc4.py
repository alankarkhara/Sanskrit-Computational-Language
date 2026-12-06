"""Composition beyond one simple directive and the integrated audio boundary."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from core080.discourse_surface_rc4 import review_spoken, verify_spoken
from core080.english_prose_rc4 import translate, verify_translation, review_english
from core080.paragraph_rc4 import parse_paragraph

T="2026-12-07T18:05:00Z"
U="2026-12-07T18:15:00Z"
S=f"Have Sita read noteA at {T}"
B=f"have Sita read noteB at {U}"
ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/"rc4_examples"

class CompositionTests(unittest.TestCase):
    def setUp(self):
        self.snap=json.loads((EX/"snapshot.json").read_text())
    def lower(self,text,choice=1,answers=None):
        t=translate(text)
        return review_english(text,self.snap,selected=f"reading{choice}",translation_digest=t["translation_digest"],answers=answers)
    def test_and_or_and_unless_use_native_logic(self):
        for prefix, want in (
            ("If cleared is true and blocked is false",{"all":[{"fact":"cleared","is":True},{"fact":"blocked","is":False}]}),
            ("If cleared is true or blocked is false",{"any":[{"fact":"cleared","is":True},{"fact":"blocked","is":False}]}),
            ("Unless cleared is true and blocked is false",{"not":{"all":[{"fact":"cleared","is":True},{"fact":"blocked","is":False}]}}),
        ):
            with self.subTest(prefix=prefix):
                d=translate(f"{prefix}, {S}.")
                c,=d["candidates"].values()
                self.assertEqual(c["paragraph"],parse_paragraph(c["native"]))
                self.assertEqual(c["paragraph"]["scopes"][0]["set"]["guard"],want)
                self.assertEqual(c["scope_witnesses"][0]["source_span"]["text"],prefix)
                self.assertTrue(verify_translation(d))

    def test_unless_unknown_is_not_assumed_false(self):
        text=f"Unless hold is true, {S}."
        state=self.lower(text)["review"]
        self.assertEqual((state["state"],state["kind"]),("clarifying","state"))
        for v,expected in ((True,"skip"),(False,"pass")):
            self.snap["facts"]["hold"]=v
            self.assertEqual(self.lower(text)["review"]["steps"][0]["guard"],expected)

    def test_short_circuit_respects_three_valued_facts(self):
        expected=(
            ("and",False,"skip"),
            ("or",True,"pass"),
            ("and",True,"clarification"),
            ("or",False,"clarification"),
        )
        for join,v,result in expected:
            self.snap["facts"]["approved"]=v
            d=self.lower(f"If approved is true {join} missing_stamp is true, {S}.")["review"]
            self.assertEqual(d["kind"] if d["state"]=="clarifying" else d["steps"][0]["guard"],
                             "state" if result=="clarification" else result)

    def test_coordination_without_order_vs_then_and_inherited_guard_ambiguity(self):
        for conjunction,order in (("and",[]),("and then",["step1"])):
            src=f"If ready is true and cancelled is false, {S} {conjunction} {B}."
            d=translate(src)
            self.assertEqual([q["kind"] for q in d["ambiguities"]],["scope"])
            self.assertEqual(d["ambiguities"][0]["options"],[["step1"],["step1","step2"]])
            for c in d["candidates"].values():
                self.assertEqual(c["paragraph"]["steps"][1].get("after",[]),order)
                self.assertNotIn("needs",c["paragraph"]["steps"][1])
                w=next(w for w in c["steps"][1]["witnesses"] if w["rule_id"]=="SCL-EN-COORDINATION")
                self.assertEqual(w["source_span"]["text"],"and")

    def test_group_mentions_offer_both_referents_across_paragraphs(self):
        for terminator in ("","."):
            txt=f"Have Sita read noteA and noteB at {T}{terminator}\r\n\r\nThen have Sita read it at {U}."
            d=translate(txt)
            self.assertEqual([q["kind"] for q in d["ambiguities"]],["reference"])
            self.assertEqual([x["text"] for x in d["ambiguities"][0]["options"]],["noteA","noteB"])
            self.assertEqual([c["paragraph"]["steps"][1]["object"] for c in d["candidates"].values()],["noteA","noteB"])
            for c in d["candidates"].values():
                self.assertEqual(c["paragraph"]["steps"][0]["object"],{"group":["noteA","noteB"]})
                self.assertEqual(c["steps"][1]["paragraph"],2)
                w=c["steps"][1]["witnesses"][2]["antecedent_span"]
                self.assertEqual(txt[w["start"]:w["end"]],w["text"])

    def test_group_materializes_exactly_two_separate_observations(self):
        r=self.lower(f"Have Sita read noteA and noteB at {T}.")
        self.assertEqual([(x["object"],x["effect"]) for x in r["review"]["steps"]],
                         [("noteA","observe"),("noteB","observe")])

    def test_mixed_scope_repeats_and_unsupported_qualifiers_are_not_dropped(self):
        for text,state,code in (
            (f"If ready is true or cancelled is false and compliance is true, {S}.","clarify_source","mixed_condition_scope"),
            (f"Have Sita read noteA and noteA at {T}.","clarify_source","coordination_binding"),
            (f"Have Sita transfer noteA and noteB to Rama at {T}.","clarify_source","coordination_binding"),
            (f"{S} and have Rama grant everybody access.","unsupported","unsupported_clause"),
            (f"{S} and have Sita read noteB at {U} unless the policy forbids it.","unsupported","unsupported_clause"),
        ):
            with self.subTest(code=code):
                d=translate(text)
                self.assertEqual((d["state"],d["code"],d["candidates"]),(state,code,{}))

    def test_revising_a_conjoined_scope_invalidates_old_confirmation(self):
        src=f"If ready is true and cancelled is false, {S}."
        t=translate(src)
        changed=src.replace("and","or")
        with self.assertRaisesRegex(ValueError,"changed"):
            review_english(changed,self.snap,selected="reading1",translation_digest=t["translation_digest"])

    def test_spoken_evidence_attaches_but_never_produces_candidates(self):
        for slug,word in (("actor","Maya"),("object","report")):
            with self.subTest(slug=slug):
                wav=(EX/f"prosody_{slug}.wav").read_bytes()
                align=json.loads((EX/f"prosody_{slug}.json").read_text())
                d=review_spoken(wav,align)
                self.assertEqual((d["state"],d["candidates"]),("review_only",{}))
                self.assertEqual(d["source_marks"]["emphasis"][0]["content"]["text"],word)
                self.assertFalse(d["acoustic_evidence"]["exclusive"])
                self.assertTrue(verify_spoken(d,wav,align))
                forged=deepcopy(d);forged["source_marks"]["emphasis"][0]["content"]["text"]="approved"
                self.assertFalse(verify_spoken(forged,wav,align))

if __name__=="__main__":unittest.main()
