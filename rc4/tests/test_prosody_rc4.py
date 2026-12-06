"""Regression fixtures for review-only English audio evidence."""
from io import BytesIO
from pathlib import Path
from subprocess import run
import json
import sys
import unittest
import wave

from core080.prosody_rc4 import analyze, verify_report
from rc4_examples.prosody_generate import fixture

EXAMPLES=Path(__file__).resolve().parent.parent/"rc4_examples"


class Prosody(unittest.TestCase):
    def test_same_text_different_prominence(self):
        reports=[analyze(*fixture((index,))) for index in (1,4)]
        self.assertEqual(reports[0]["source_text"],reports[1]["source_text"])
        self.assertNotEqual(reports[0]["audio_sha256"],reports[1]["audio_sha256"])
        self.assertEqual([r["possible_prominence"][0]["span"]["text"] for r in reports],["Maya","report"])
        for report in reports:
            self.assertEqual(report["state"],"review_only")
            self.assertEqual(report["decision"],"contrast_candidate")
            self.assertFalse(report["exclusive"])
            top=report["possible_prominence"][0]
            self.assertGreaterEqual(len(top["supporting_cues"]),2)
            a,b=top["span"]["start"],top["span"]["end"]
            self.assertEqual(report["source_text"][a:b],top["span"]["text"])
            self.assertNotIn("paragraph",report)
            self.assertNotIn("approval",report)

    def test_neutral_tie_noise_silence(self):
        cases=[(fixture(),"abstain"),(fixture((1,4)),"ambiguous"),
               (fixture((1,),mode="noise"),"abstain"),(fixture((1,),mode="silence"),"abstain")]
        for inputs, expected in cases:
            with self.subTest(decision=expected):
                r=analyze(*inputs)
                self.assertEqual(r["decision"],expected)
                self.assertFalse(r["exclusive"])
                if expected=="ambiguous":
                    self.assertEqual({p["span"]["text"] for p in r["possible_prominence"]},{"Maya","report"})
                else:
                    self.assertEqual(r["possible_prominence"],[])

    def test_gain_and_sample_rate_controls(self):
        for rate in (8000,16000,44100):
            with self.subTest(rate=rate):
                r=analyze(*fixture((1,), rate=rate,gain=0.5))
                self.assertEqual(r["possible_prominence"][0]["span"]["text"],"Maya")
                f=r["word_evidence"][1]["acoustics"]
                self.assertAlmostEqual(f["pitch_hz"],192,delta=2.5)

    def test_bad_alignment_wav_and_language_are_rejected(self):
        for field,new_value in (("start",1),("start_ms",17),("end_ms",90_000),("end",1)):
            wav, t=fixture((1,))
            t["words"][1][field]=new_value
            with self.subTest(field=field),self.assertRaises(ValueError):
                analyze(wav,t)
        wav,t=fixture()
        with self.assertRaises(ValueError):analyze(wav[:-20],t)
        t["language"]="hi"
        with self.assertRaisesRegex(ValueError,"English"):analyze(wav,t)
        wav,t=fixture()
        t["text"]+=" Hidden"
        with self.assertRaisesRegex(ValueError,"every word"):analyze(wav,t)

    def test_reject_stereo_and_empty(self):
        f=BytesIO()
        with wave.open(f,"wb") as w:
            w.setparams((2,2,8000,0,"NONE","not compressed"))
            w.writeframes(bytes(800))
        _,t=fixture()
        with self.assertRaisesRegex(ValueError,"mono"):analyze(f.getvalue(),t)
        with self.assertRaises(ValueError):analyze(b"",t)

    def test_replay_checks_audio_alignment_and_all_report_fields(self):
        wav,t=fixture((1,))
        report=analyze(wav,t)
        self.assertTrue(verify_report(report,wav,t))
        self.assertFalse(verify_report(report,*fixture((4,))))
        self.assertFalse(verify_report({**report,"exclusive":0},wav,t))
        self.assertFalse(verify_report({**report,"report_digest":"forged"},wav,t))

    def test_bundled_cli(self):
        p=run([sys.executable,"-m","core080.prosody_rc4",str(EXAMPLES/"prosody_actor.wav"),
               str(EXAMPLES/"prosody_actor.json")],check=True,capture_output=True,text=True)
        r=json.loads(p.stdout)
        self.assertEqual(r["possible_prominence"][0]["span"]["text"],"Maya")
