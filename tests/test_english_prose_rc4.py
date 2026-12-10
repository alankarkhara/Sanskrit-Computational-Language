"""Bounded English lowering: semantic contrasts, refusal, and signed integration."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import unittest

from core080.english_prose_rc4 import translate, verify_translation, review_english
from core080.grounded089 import Ed25519PrivateKey, pubkey, sign
from core080.paragraph_rc4 import approval, execute, parse_paragraph, replay

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/"rc4_examples"
OPS={"observe":"read","share":"give","transfer":"transfer"}
TIME="2026-12-07T18:05:00Z"
READ=f"Have Sita read noteA at {TIME}."
SHARE=f"Have Sita share noteB with Rama at {TIME}."
BOTH=(EX/"english_prose.txt").read_text()

class EnglishRC4(unittest.TestCase):
    def setUp(self):
        self.snap=json.loads((EX/"snapshot.json").read_text())
        self.snap["grants"].append(["Sita","read","noteA",None])
    def tr(self,source,**kwargs):
        return translate(source,operations=OPS,**kwargs)
    def selected(self,source,reading=1,answers=None,**kwargs):
        t=self.tr(source,**kwargs)
        return review_english(source,self.snap,operations=OPS,selected=f"reading{reading}",
                              translation_digest=t["translation_digest"],answers=answers,**kwargs)
    def test_golden_native_slots_and_actual_parse(self):
        d=self.tr(SHARE); self.assertEqual(d["state"],"review_translation")
        a,=d["candidates"].values()
        self.assertEqual(a["native"],f'(pariccheda english_workflow\n (pada step1 (kartā Sita) (kriyā give) (kriyāphala share) (karma noteB) (kāla "{TIME}") (sampradāna Rama))\n)')
        self.assertEqual(a["paragraph"],parse_paragraph(a["native"]))
        roles=[w["role_definition"]["sutra"] for w in a["steps"][0]["witnesses"] if "role_definition" in w]
        self.assertEqual(roles,["1.4.54","1.4.49","1.4.32"])
    def test_reference_ambiguity_separate_from_grants_and_order(self):
        src=READ+" "+SHARE+f" Then have Sita read it at 2026-12-07T18:08:00Z."
        d=self.tr(src); one,two=d["candidates"].values()
        self.assertEqual([q["kind"] for q in d["ambiguities"]],["reference"])
        self.assertEqual([x["paragraph"]["steps"][2]["object"] for x in (one,two)],
                         [{"same_as":"step1"},{"same_as":"step2"}])
        for index, c in enumerate((one,two)):
            w=c["steps"][2]["witnesses"][2]
            self.assertEqual(w["source_span"]["text"],"it")
            self.assertEqual(w["antecedent_span"]["text"],("noteA","noteB")[index])
            self.assertEqual(c["paragraph"]["steps"][2]["after"],["step2"])
        self.snap["grants"]=[]
        self.assertEqual(review_english(src,self.snap,operations=OPS),d)
    def test_duplicate_named_mentions_do_not_create_reference_ambiguity(self):
        d=self.tr(READ+f" Then have Sita read noteA at 2026-12-07T18:08:00Z. Then have Sita read it at 2026-12-07T18:09:00Z.")
        self.assertEqual(len(d["candidates"]),1)
    def test_distinct_indefinites_do_not_collapse(self):
        d=self.tr(f"Have Sita read a Document at {TIME}. Have Sita read a Document at {TIME}. Then have Sita read it at 2026-12-07T18:09:00Z.")
        self.assertEqual(len(d["candidates"]),2)
    def test_type_choice_is_not_eligibility(self):
        src=f"Have Sita share a Document with Rama at {TIME}."
        r=self.selected(src)["review"]
        self.assertEqual((r["state"],r["candidates"]),("clarifying",["noteA","noteB"]))
    def test_send_preserves_share_and_transfer(self):
        src=f"Have Sita send noteB to Rama at {TIME}."
        self.assertEqual([q["kind"] for q in self.tr(src)["ambiguities"]],["operation"])
        self.assertEqual([v["paragraph"]["steps"][0]["expected_effect"] for v in self.tr(src)["candidates"].values()],
                         ["share","transfer"])
        self.assertEqual(self.selected(src,1)["review"]["steps"][0]["effect"],"share")
        with self.assertRaisesRegex(ValueError,"verb unavailable"):
            self.selected(src,2)
        del self.snap["types"]["Document"]["operations"]["give"]
        self.snap["types"]["Document"]["operations"]["transfer"]={"effect":"transfer","evidence":[]}
        self.snap["grants"].remove(["Sita","give","noteB","Rama"])
        self.assertEqual(self.selected(src,2)["review"]["steps"][0]["effect"],"transfer")
    def test_condition_attachment_keeps_both_readings(self):
        t=self.tr(BOTH)
        self.assertEqual([q["kind"] for q in t["ambiguities"]],["scope"])
        self.assertEqual([x["paragraph"]["scopes"][0]["targets"] for x in t["candidates"].values()],
                         [["step1"],["step1","step2"]])
        for j, after_guard in ((1,"pass"),(2,"skip")):
            self.snap["facts"]["supervisor_confirmed"]=False
            row=self.selected(BOTH,j)["review"]["steps"][1]
            self.assertEqual(row["needs"],["step1"])
            self.assertEqual(row["guard"],after_guard)
    def test_missing_guard_fact_remains_unknown(self):
        self.snap["facts"]={}
        r=self.selected(BOTH)["review"]
        self.assertEqual((r["state"],r["kind"]),("clarifying","state"))
    def test_conditions_do_not_cross_an_independent_sentence(self):
        src=f"If supervisor_confirmed is false, then have Sita share noteB with Rama at {TIME}. {READ}"
        d=self.tr(src); a,=d["candidates"].values()
        self.assertEqual(a["paragraph"]["scopes"][0]["set"],{"guard":{"fact":"supervisor_confirmed","is":False}})
        self.assertEqual(a["paragraph"]["scopes"][0]["targets"],["step1"])
    def test_scheduled_anchor_does_not_mean_success(self):
        src=SHARE+" Then have Rama read it 5 minutes after the scheduled time of step 1."
        x=self.selected(src)["review"]["steps"]
        self.assertEqual(x[1]["at"]-x[0]["at"],300)
        self.assertEqual((x[1]["after"],x[1]["needs"]),(["step1"],[]))
    def test_observed_event_and_elapsed_units(self):
        source="Have Sita read noteA 2 hours after event review_complete."
        self.snap["events"]={"review_complete":"2026-12-07T16:05:00Z"}
        v=self.selected(source)["review"]["steps"][0]
        self.assertEqual(v["at"],self.selected(READ)["review"]["steps"][0]["at"])
    def test_local_time_reaches_existing_dst_clarification(self):
        self.snap.update(reference="2026-11-01T05:00:00Z",valid_until="2026-11-01T10:00:00Z")
        result=self.selected("Have Sita read noteA at 2026-11-01T01:30:00 in America/New_York.")["review"]
        self.assertEqual(result["key"],"step.step1.at.fold")
        self.assertEqual(len(result["candidates"]),2)
    def test_participant_shifts_without_guessing(self):
        src=f"Please read noteA at {TIME}."
        self.assertEqual(self.tr(src)["code"],"addressee")
        report=self.tr(src,addressee="Sita")
        self.assertEqual(report["candidates"]["reading1"]["paragraph"]["steps"][0]["actor"],"Sita")
        self.assertEqual(self.selected(src,addressee="Sita")["review"]["state"],"ready")
        with self.assertRaisesRegex(ValueError,"participant registry"):
            self.selected(src,addressee="Unknown")
    def test_out_of_scope_is_whole_paragraph_no_dropped_tail(self):
        for suffix in (" Do not read it.", " Send it after review.", " Is the draft ready?",
                       " She already sent it.", " Please send the draft urgently.",
                       " Have Rama read it tomorrow.", " Tell Rama you approved it.",
                       " If supervisor_confirmed is true, have Rama read it.",
                       f" Have Rama read it at {TIME} unless overridden.",
                       f" Have Rama read it at {TIME} and also publish it."):
            with self.subTest(suffix=suffix):
                d=self.tr(READ+suffix)
                self.assertEqual((d["state"],d["candidates"]),("unsupported",{}))
    def test_no_unicode_or_punctuation_cleanup_changes_meaning(self):
        for prefix in ("\ufeff","\u202e","\u00a0","“"):
            self.assertEqual(self.tr(prefix+READ)["code"],"unsupported_character")
        for suffix in (";;"," # alias","!"):
            self.assertEqual(self.tr(READ+suffix)["state"],"unsupported")
    def test_underspecified_reference_never_gets_nearest_or_permission(self):
        for obj,code in (("it","antecedent"),("the Document","definite_reference")):
            val=self.tr(f"Have Sita read {obj} at {TIME}.")
            self.assertEqual((val["state"],val["code"],val["candidates"]),("clarify_source",code,{}))
    def test_bounded_alternatives_produce_no_truncated_list(self):
        src=" ".join(f"Have Sita send note{i} to Rama at {TIME}." for i in range(5))
        self.assertEqual(self.tr(src)["code"],"reading_budget")
        self.assertEqual(self.tr(" ".join([READ]*9))["code"],"clause_budget")
    def test_no_self_or_forward_dependencies_accepted(self):
        self.assertEqual(self.tr(READ[:-1]+" after step 1 succeeds.")["code"],"forward_success_dependency")
        self.assertEqual(self.tr("Have Sita read noteA 5 seconds after the scheduled time of step 2.")["code"],
                         "forward_time_anchor")
    def test_effect_drift_cannot_change_share_into_transfer(self):
        self.snap["types"]["Document"]["operations"]["give"]["effect"]="transfer"
        with self.assertRaisesRegex(ValueError,"catalog effect differs"):
            self.selected(SHARE)
    def test_source_and_reading_fingerprint_are_required_even_for_one(self):
        d=self.tr(READ)
        self.assertNotIn("review",review_english(READ,self.snap,operations=OPS))
        for source,fp in ((READ,None),(READ.replace("noteA","noteB"),d["translation_digest"])):
            with self.assertRaisesRegex(ValueError,"Translation changed"):
                review_english(source,self.snap,operations=OPS,selected="reading1",translation_digest=fp)
        with self.assertRaisesRegex(ValueError,"Confirm a translation"):
            review_english(READ,self.snap,operations=OPS,answers={"x":True})
    def test_source_span_roundtrip_and_tamper(self):
        src="\r\nHave  Sita\tread noteA at "+TIME+".\r\n"
        d=self.tr(src)
        self.assertEqual(d["source_sha256"],sha256(src.encode()).hexdigest())
        self.assertTrue(verify_translation(d))
        witness=d["candidates"]["reading1"]["steps"][0]["witnesses"][2]["source_span"]
        self.assertEqual(src[witness["start"]:witness["end"]],"noteA")
        altered=deepcopy(d)
        altered["candidates"]["reading1"]["native"]=altered["candidates"]["reading1"]["native"].replace("noteA","noteB")
        self.assertFalse(verify_translation(altered))
    def test_signed_replay_and_no_permission_from_confirmed_translation(self):
        keys={a:Ed25519PrivateKey.generate() for a in ("Sita","Rama","policy")}
        owner={a:pubkey(keys[a]) for a in ("Sita","Rama")}
        policy=pubkey(keys["policy"])
        def proofs(plan):
            return dict(policy=sign(keys["policy"],approval("policy",plan)),
                        actors={a:sign(keys[a],approval("actor",plan,a)) for a in ("Sita","Rama")})
        chosen=self.selected(BOTH)
        self.assertEqual(chosen["paragraph"]["provenance"]["alternatives_digest"],chosen["translation"]["translation_digest"])
        with self.assertRaisesRegex(ValueError,"invalid policy"):
            execute(chosen["paragraph"],self.snap,{},dict(policy="",actors={k:"" for k in owner}),owner,policy)
        for permitted in (True,False):
            if not permitted:
                self.snap["grants"].remove(["Rama","read","noteB",None])
            got=self.selected(BOTH)
            record=execute(got["paragraph"],self.snap,{},proofs(got["review"]),owner,policy)
            self.assertEqual([x["status"] for x in record["events"]],["completed","completed" if permitted else "denied"])
            self.assertTrue(replay(record,got["paragraph"],self.snap,{},owner,policy))
            altered=deepcopy(got["paragraph"])
            altered["provenance"]["alternatives_digest"]="0"*64
            self.assertFalse(replay(record,altered,self.snap,{},owner,policy))
    def test_cli_review_is_a_separate_call(self):
        argv=[sys.executable,"-m","core080.english_prose_rc4","rc4_examples/english_prose.txt",
              "--operations","rc4_examples/english_operations.json"]
        a=subprocess.run(argv,cwd=ROOT,capture_output=True,text=True,check=True)
        t=json.loads(a.stdout)
        self.assertEqual(t["state"],"review_translation")
        b=subprocess.run(argv+["--select","reading2","--translation-digest",t["translation_digest"],
                    "--snapshot","rc4_examples/snapshot.json"],cwd=ROOT,capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(b.stdout)["review"]["state"],"ready")

if __name__=="__main__":
    unittest.main()
