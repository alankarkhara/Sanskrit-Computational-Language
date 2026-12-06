"""RC4 engine and real native CLI tests; inherited suite stays untouched."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import unicodedata

import scl
from grammar.sandhi_native_rc4 import certificate, compile_source, run, verify
from grammar.sandhi_rc4 import SandhiError, derive, digest, registry


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = (
    ("dadhi", "atra", "6.1.77", "dadhyatra"),
    ("dadhi", "indraḥ", "6.1.101", "dadhīndraḥ"),
    ("rāma", "iti", "6.1.87", "rāmeti"),
    ("rāma", "eva", "6.1.88", "rāmaiva"),
)

SOURCE = "\n".join('darśaya(sandhi_pramāṇa("%s", "%s"));' % (a, b)
                   for a, b, _, _ in EXAMPLES) + "\n"


class SandhiRC4(unittest.TestCase):
    def test_four_real_examples_and_support_witnesses(self):
        for a, b, rule, result in EXAMPLES:
            with self.subTest(rule=rule):
                evidence = derive(a, b)
                self.assertEqual((evidence["rule"], evidence["output"]), (rule, result))
                self.assertEqual(evidence["registry_sha256"], digest(registry()))
                self.assertEqual(evidence["context"]["reference"], "6.1.72")

    def test_suppression_only_for_actual_competitors(self):
        overlap = derive("dadhi", "indraḥ")
        self.assertEqual({c["rule"] for c in overlap["applicable"]}, {"6.1.77", "6.1.101"})
        self.assertEqual(overlap["suppressed"], [{"rule": "6.1.77", "by": "6.1.101"}])
        no_overlap = derive("rāma", "atra")
        self.assertEqual(no_overlap["suppressed"], [])
        self.assertEqual([c["rule"] for c in no_overlap["applicable"]], ["6.1.101"])
        self.assertEqual(no_overlap["output"], "rāmātra")

    def test_finite_boundary_matrix(self):
        vowels = ("a", "ā", "i", "ī", "u", "ū", "ṛ", "ṝ", "e", "ai", "o", "au")
        # Independent grouping for the complete bounded input alphabet.
        counts = {rule: 0 for _, _, rule, _ in EXAMPLES}
        refused = 0
        pairs = {"a": "ā", "ā": "a", "i": "ī", "ī": "i",
                 "u": "ū", "ū": "u", "ṛ": "ṝ", "ṝ": "ṛ"}
        for a, b in product(vowels, repeat=2):
            same_family = a in pairs and b in (a, pairs[a])
            if same_family:
                expected = "6.1.101"
            elif a in "iīuūṛṝ":
                expected = "6.1.77"
            elif a in "aā" and b in ("e", "ai", "o", "au"):
                expected = "6.1.88"
            elif a in "aā" and b in "iīuūṛṝ":
                expected = "6.1.87"
            else:
                expected = None
            with self.subTest(left=a, right=b):
                if expected is None:
                    with self.assertRaises(SandhiError):
                        derive("r" + a, b + "ta")
                    refused += 1
                    continue
                e = derive("r" + a, b + "ta")
                self.assertEqual(e["rule"], expected)
                self.assertEqual(len(e["suppressed"]), int(same_family and a in "iīuūṛṝ"))
                self.assertTrue(all(x["rule"] in {c["rule"] for c in e["applicable"]}
                                    for x in e["suppressed"]))
                counts[expected] += 1
        self.assertEqual(counts, {"6.1.77": 60, "6.1.101": 16, "6.1.87": 12, "6.1.88": 8})
        self.assertEqual(refused, 48)

    def test_quarantine_and_fail_closed(self):
        for a, b in (("luḷ", "ḷa"), ("rāma", "ḹa"), ("uḹ", "ata")):
            with self.subTest(left=a, right=b), self.assertRaisesRegex(SandhiError, "quarantined"):
                derive(a, b)
        for a, b in (("rāma", "phalam"), ("", "iti"), ("rā ma", "iti"), ("राम", "iti")):
            with self.subTest(left=a, right=b), self.assertRaises(SandhiError):
                derive(a, b)
        with self.assertRaises(SandhiError):
            derive("rāma", "iti", samhita=False)
        self.assertEqual(derive(unicodedata.normalize("NFD", "rāma"), "iti")["output"], "rāmeti")

    def test_real_run_uses_certificate_lowered_literals(self):
        records = []
        folded = compile_source(SOURCE)
        self.assertTrue(verify(SOURCE, folded["certificate"]))
        self.assertEqual([n["analysis"]["rule"] for n in folded["certificate"]["payload"]["nodes"]],
                         [r for _, _, r, _ in EXAMPLES])
        self.assertEqual(folded["certificate"]["payload"]["rc4_executable_statements_sha256"],
                         digest(folded["statements"]))
        self.assertNotIn("sandhi_pramāṇa", repr(folded["statements"]))
        run(SOURCE, records.append, expected_certificate=folded["certificate"])
        self.assertEqual(records, [out for _, _, _, out in EXAMPLES])
        with self.assertRaises(scl.SCLError):
            scl.run('darśaya(sandhi_pramāṇa("rāma","iti"));', records.append)

    def test_certificate_binds_source_paths_and_rejects_rehashed_tamper(self):
        baseline = certificate(SOURCE)
        self.assertFalse(verify(SOURCE + "# comment\n", baseline))
        self.assertFalse(verify(SOURCE.replace("\n", "\r\n"), baseline))
        falsified = deepcopy(baseline)
        falsified["payload"]["nodes"][0]["analysis"]["output"] = "fabricated"
        falsified["sha256"] = digest(falsified["payload"])
        self.assertFalse(verify(SOURCE, falsified))
        type_swap = deepcopy(baseline)
        type_swap["payload"]["nodes"][0]["source_ast_path"][0] = False
        self.assertFalse(verify(SOURCE, type_swap))
        out = []
        with self.assertRaisesRegex(SandhiError, "mismatch"):
            run(SOURCE, out.append, expected_certificate=falsified)
        self.assertEqual(out, [])

    def test_nested_native_context_and_guard_do_not_create_external_effects(self):
        native = (
            'niyama demo prādhānya 1: 1 + 1 => 2;\n'
            'kāryam f(x: pāṭha) -> pāṭha { pratyāvartaya x + sandhi_pramāṇa("rāma", "eva"); }\n'
            'yadi satya { darśaya(f("iti ")); }'
        )
        out = []
        run(native, out.append)
        self.assertEqual(out, ["iti rāmaiva"])
        record = certificate(native)["payload"]["nodes"][0]
        self.assertEqual(record["source_ast_path"][0], 1)
        self.assertEqual(record["compiled_ast_path"][0], 0)

    def test_refuses_nonliteral_shadow_and_rewrite_calls(self):
        examples = (
            'mūlyam word = "rāma"; darśaya(sandhi_pramāṇa(word, "iti"));',
            'darśaya(sandhi_pramāṇa(left="rāma", right="iti"));',
            'kāryam sandhi_pramāṇa(x: pāṭha, y: pāṭha) -> pāṭha { pratyāvartaya x; }\n' + SOURCE,
            'niyama forged prādhānya 1: 1 => sandhi_pramāṇa("rāma","iti");\n' + SOURCE,
            'darśaya("no sandhi call");',
        )
        for source in examples:
            with self.subTest(source=source), self.assertRaises((SandhiError, scl.SCLError)):
                certificate(source)

    def test_cli_runs_verifies_fails_tampering(self):
        def invoke(*args):
            return subprocess.run([sys.executable, "-m", "grammar.sandhi_native_rc4", *args],
                                  cwd=ROOT, capture_output=True, encoding="utf-8")
        with TemporaryDirectory() as tmp:
            src, certfile = map(lambda n: Path(tmp) / n, ("example.scl", "cert.json"))
            src.write_bytes(SOURCE.replace("\n", "\r\n").encode("utf-8"))
            cert = invoke("certify", str(src))
            self.assertEqual(cert.returncode, 0, cert.stderr)
            certfile.write_text(cert.stdout, encoding="utf-8")
            result = invoke("run", str(src), "--certificate", str(certfile))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines(), [out for _, _, _, out in EXAMPLES])
            self.assertEqual(invoke("verify", str(src), str(certfile)).stdout.strip(), "VALID")
            src.write_text(SOURCE, encoding="utf-8")
            result = invoke("verify", str(src), str(certfile))
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout.strip(), "INVALID")
            self.assertEqual(invoke("run", str(src), "--certificate", str(certfile)).stdout, "")
            self.assertEqual(json.loads(invoke("derive", "rāma", "iti").stdout)["output"], "rāmeti")


if __name__ == "__main__":
    unittest.main()
