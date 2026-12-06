import json
import unittest
from pathlib import Path
from demo_sequence import DOCS, SOURCE, POLICY, compile_sequence, record, replay, Ed25519PrivateKey

class SequenceTests(unittest.TestCase):
    def evidence(self, oid):
        return json.loads((Path(__file__).resolve().parents[1]/"sequence_evidence"/(oid+".json")).read_text())

    def test_paired_replay(self):
        a,b = (self.evidence(i) for i in DOCS)
        self.assertEqual(a["documents"], b["documents"])
        self.assertEqual(len(set(a["documents"].values())), 1)
        for key in ("policy","owner_keys","authority","pending"):
            self.assertEqual(a[key], b[key])
        for oid, e in zip(DOCS,(a,b)):
            self.assertTrue(replay(e))
            self.assertEqual(e["result"]["give"]["status"], "completed")
            self.assertEqual(e["result"]["mailbox"]["delivery"]["document"], oid)
            self.assertEqual(e["result"]["read"]["document"], oid)
        self.assertEqual(a["result"]["read"]["text"], DOCS["letterA"])
        self.assertEqual(b["result"]["read"], dict(document="letterB",reader="Rama",status="denied"))

    def test_failed_delivery_blocks_read(self):
        keys = [Ed25519PrivateKey.generate() for _ in range(2)]
        e = record("letterA", *keys, policy=dict(deliver=[],read=POLICY["read"]))
        self.assertTrue(replay(e))
        self.assertEqual(e["result"]["give"]["status"], "failed")
        self.assertEqual(e["result"]["read"], {"status":"blocked"})
        self.assertEqual(e["result"]["mailbox"], {})

    def test_clarification_and_reader(self):
        p = compile_sequence(SOURCE,DOCS,"delivery")
        self.assertEqual(p["give"]["state"], "clarifying")
        self.assertIsNone(p["read"]["object_id"])
        with self.assertRaises(ValueError):
            compile_sequence(SOURCE.replace("rāmaḥ","sītā"),DOCS,"delivery","letterA")

    def test_substitution(self):
        e = self.evidence("letterB")
        e["plan"]["read"]["object_id"] = "letterA"
        with self.assertRaises(ValueError):
            replay(e)
        e = self.evidence("letterB")
        e["policy"]["read"].append(["Rama","letterB"])
        with self.assertRaises(ValueError):
            replay(e)
        e = self.evidence("letterB")
        e["result"]["read"]["status"] = "completed"
        self.assertFalse(replay(e))
