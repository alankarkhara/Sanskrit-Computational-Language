"""Source-aligned paraphrases, anti-loss mutations, and time conversion."""
from copy import deepcopy
from datetime import datetime
from pathlib import Path
import json
import unittest

from core080.english_prose_rc4 import review_english, translate, verify_translation

ROOT=Path(__file__).resolve().parents[1]
TZ="America/Vancouver"
ISO="2026-12-07T18:40:00Z"
NEXT="2026-12-07T18:45:00Z"
READ=f"Have Sita read noteA at {ISO}"
OPS={"observe":"read","share":"give","transfer":"transfer"}

def parts(text,**kw):
    result=translate(text,**kw)
    return result, [x["paragraph"] for x in result["candidates"].values()]

class EnglishSurface(unittest.TestCase):
    def test_paraphrase_template_cross_product(self):
        for actor in ("Sita","Rama","Nora"):
            for obj in ("noteA","packet_9","case37"):
                for instant in (ISO,NEXT):
                    form=f"Have {actor} read {obj} at {instant}."
                    gold=parts(form)[1]
                    for text in (f"At {instant}, have {actor} read {obj}.",
                                 f"At {instant} {actor} is to read {obj}.",
                                 f"Please get {actor} to read {obj} at {instant}.",
                                 f"Could you read {obj} at {instant}?"):
                        with self.subTest(text=text):
                            got,p=parts(text,addressee=actor)
                            self.assertEqual(p,gold)
                            self.assertTrue(verify_translation(got))
                            self.assertNotEqual(got["source_sha256"],translate(form)["source_sha256"])
                            w=got["candidates"]["reading1"]["steps"][0]
                            self.assertTrue(w["normalizations"])
                            for v in w["witnesses"]:
                                span=v["source_span"]
                                self.assertEqual(text[span["start"]:span["end"]],span["text"])

    def test_fronted_time_cannot_erase_conflicting_clocks_or_negation(self):
        for text in (
            f"At {ISO}, do not have Sita read noteA.",
            f"At {ISO}, have Sita read noteA at {NEXT}.",
            f"At {ISO}, get Sita to read noteA unless Sita objects.",
            f"At {ISO}, have Sita read noteA; then send Rama the raw data.",
            f"At {ISO}, have Sita read noteA only if release_ok is true and payroll_ok is false.",
            f"Could you not read noteA at {ISO}?",
        ):
            with self.subTest(text=text):
                r,p=parts(text,addressee="Sita")
                self.assertEqual((r["state"],p),("unsupported",[]))

    def test_modal_and_unresolved_person_do_not_create_candidates(self):
        variants=(
            (f"Sita should transfer custody of noteA to Rama at {ISO}.","directive_force"),
            (f"{READ}; Then have Rama read noteB at {NEXT}; Then have her read it at 2026-12-07T19:05:00Z.","participant_reference"),
            (f"Have Sita send noteA to her at {ISO}.","participant_reference"),
            ("Have Sita send the final document to her before end of day.","reference_and_time"),
            ("Have Sita read noteA tomorrow at 9:15.","time_zone"),
        )
        for text,code in variants:
            with self.subTest(code=code):
                r,p=parts(text)
                self.assertEqual((r["state"],r["code"],p),("clarify_source",code,[]))

    def test_single_actor_and_same_object_have_distinct_span_witnesses(self):
        text=READ+f", then have her read that same memo again at {NEXT}."
        r,p=parts(text)
        step=p[0]["steps"][1]
        self.assertEqual((step["actor"],step["object"],step["after"]),("Sita",{"same_as":"step1"},["step1"]))
        w=r["candidates"]["reading1"]["steps"][1]["witnesses"]
        self.assertEqual((w[0]["source_span"]["text"],w[0]["antecedent_span"]["text"]),("her","Sita"))
        self.assertEqual((w[2]["source_span"]["text"],w[2]["antecedent_span"]["text"]),("that same memo again","noteA"))
        altered=deepcopy(r)
        altered["candidates"]["reading1"]["steps"][1]["witnesses"][0]["antecedent_span"]["text"]="Rama"
        self.assertFalse(verify_translation(altered))

    def test_suffix_guard_matches_prefix_but_retains_chain_attachment(self):
        text=READ+" only if supervisor_confirmed is true."
        prefix=f"If supervisor_confirmed is true, {READ}."
        self.assertEqual(parts(text)[1],parts(prefix)[1])
        suffix=f" Then have Rama read noteB at {NEXT}."
        a,list_=parts(text+suffix)
        self.assertEqual([p["scopes"][0]["targets"] for p in list_],[["step1"],["step1","step2"]])
        self.assertEqual(a["ambiguities"][0]["kind"],"scope")
        self.assertEqual(parts(text+suffix)[1],parts(prefix+suffix)[1])

    def test_dates_clock_offsets_and_trusted_civil_day(self):
        sample=json.loads((ROOT/"rc4_examples"/"snapshot.json").read_text())
        cases=(
            ("December 7, 2026 at 11","Have Sita read noteA at 11:40 a.m. Vancouver time on December 7, 2026.",ISO),
            ("short month","At 11:40 A.M. Vancouver time on Dec 7, 2026, have Sita read noteA.",ISO),
            ("future calendar","Tomorrow at 11:40 a.m. Vancouver time, have Sita read noteA.","2026-12-08T18:40:00Z"),
            ("current calendar","Have Sita read noteA today at 11:40 a.m. Vancouver time.",ISO),
            ("elapsed distinct","Once the inspection event has occurred, give it 40 minutes and have Sita read noteA.",ISO),
        )
        sample["valid_until"]="2026-12-09T00:00:00Z"
        sample["events"]["inspection"]="2026-12-07T18:00:00Z"
        for name,text,at in cases:
            with self.subTest(name=name):
                t=translate(text,operations=OPS)
                p=review_english(text,sample,operations=OPS,selected="reading1",translation_digest=t["translation_digest"])["review"]
                self.assertEqual(p["steps"][0]["at"],int(datetime.fromisoformat(at).timestamp()))

    def test_impossible_clock_and_generic_zone_never_fall_back(self):
        for text,state,code in (
            ("Have Sita read noteA at 12:20 p.m. Vancouver time on Feb 30, 2027.","unsupported","invalid_calendar_time"),
            ("Have Sita read noteA at 13:20 p.m. Vancouver time on Feb 28, 2027.","unsupported","invalid_calendar_time"),
            ("Have Sita read noteA at 1:20 p.m. Lunar time on Feb 28, 2027.","unsupported","unsupported_time_zone"),
            ("Have Sita read noteA today at 1:20 p.m. Pacific time.","clarify_source","time_zone"),
        ):
            with self.subTest(code=code):
                r,p=parts(text)
                self.assertEqual((r["state"],r["code"],p),(state,code,[]))
