import hashlib,json,subprocess,sys,unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from core080.math_compute_rc4 import ComputeError, run, verify, vocabulary

ROOT=Path(__file__).resolve().parents[1]
SAMPLE=ROOT/"rc4_examples"/"math_compute.scl"

def val(source):
    return run(source)["payload"]["outputs"][0]["value"]

class NativeMathCompute(unittest.TestCase):
    def test_release_sample(self):
        s=SAMPLE.read_text()
        r=run(s);values={x["name"]:x["value"] for x in r["payload"]["outputs"]}
        self.assertEqual(values["exact_fraction"],{"numerator":1,"denominator":2})
        self.assertEqual(values["matrix_product"],[[4,4],[10,8]])
        self.assertEqual(values["linear_solution"],[{"numerator":1,"denominator":2},{"numerator":2,"denominator":3}])
        self.assertEqual(values["set_of_indices"],[1,2,3,5])
        self.assertEqual(values["branch"],4)
        self.assertTrue(all(item["passed"] for item in r["payload"]["checks"]))
        self.assertTrue(verify(s,r))
    def test_registry_aliases_point_at_dispatched_operations(self):
        info=vocabulary()
        self.assertEqual(len(info["canonical_operators"]),35)
        self.assertEqual(info["aliases"]["yoga"],"add")
        self.assertEqual(info["aliases"]["samūhasaṃyoga"],"set_union")
        self.assertTrue(any(r["status"]=="reference_only" for r in info["terms"]))
        for operator,domain in info["canonical_operators"].items():
            self.assertIn(domain,("math","compute"))
    def test_packages_must_be_imported_and_reference_only_term_not_executable(self):
        for s,message in [
          ("(gaṇanā p (upayoga saṅgaṇana) (darśaya r (yoga 2 3)))","explicit package import"),
          ("(gaṇanā p (upayoga gaṇita) (darśaya r (derivative 2)))","unknown native operation"),
          ("(gaṇanā p (upayoga external) (darśaya r 1))","recognized"),
          ("(gaṇanā p (upayoga gaṇita) (darśaya r 1) (upayoga saṅgaṇana))","declared first"),
          ("(gaṇanā p (upayoga gaṇita) (darśaya r (yadi satya 1 (unknown_method 2))))","unknown native operation")]:
            with self.subTest(s=s),self.assertRaisesRegex(ComputeError,message):run(s)
    def test_rational_and_boolean_values_are_not_confused(self):
        q="(gaṇanā p (upayoga gaṇita) (darśaya r (divide 7 2)))"
        self.assertEqual(val(q),{"numerator":7,"denominator":2})
        for expr,msg in [("(add satya 1)","exact"),("(yadi 1 2 3)","Boolean"),
                         ("(bhinnam 1 0)","nonzero"),("(divide 1 0)","zero")]:
            with self.subTest(expr=expr),self.assertRaisesRegex(ComputeError,msg):
                run("(gaṇanā p (upayoga gaṇita) (darśaya r "+expr+"))")
        with self.assertRaisesRegex(ComputeError,"exact result check failed"):
            run("(gaṇanā p (upayoga gaṇita) (parīkṣā r 1 satya))")
    def test_functions_are_lexical_and_recursion_rejected(self):
        good="(gaṇanā p (upayoga gaṇita) (sthāna c 3) (kārya plus (x) (add x c)) (darśaya y (plus 9)))"
        self.assertEqual(val(good),12)
        for bad in (
          "(gaṇanā p (upayoga gaṇita) (kārya rec (x) (rec x)) (darśaya y (rec 1)))",
          "(gaṇanā p (upayoga gaṇita) (kārya rec (x) (add x z)) (sthāna z 3) (darśaya y (rec 1)))"):
            with self.assertRaises(ComputeError):run(bad)
    def test_input_guard_shape_and_overflow(self):
        samples=["(matrix_multiply (sūcī (sūcī 1 2)) (sūcī (sūcī 1)))",
          "(solve_linear (sūcī (sūcī 1 2) (sūcī 2 4)) (sūcī 1 2))",
          "(sequence_index (sūcī 1 2) -1)", "(sequence_range 0 257)",
          "(sequence_sort (sūcī 3 satya))", "(power 2 1000)"]
        for a in samples:
            with self.subTest(a=a),self.assertRaises(ComputeError):
                run("(gaṇanā p (upayoga gaṇita) (upayoga saṅgaṇana) (darśaya r "+a+"))")
    def test_certificate_binds_exact_source_and_result(self):
        source=SAMPLE.read_text();original=run(source)
        self.assertFalse(verify(source+"\n",original))
        tampered=deepcopy(original);tampered["payload"]["outputs"][0]["value"]=99
        tampered["sha256"]=hashlib.sha256(json.dumps(tampered["payload"],sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
        self.assertFalse(verify(source,tampered))
        self.assertFalse(verify(source.replace("(sq 5)","(sq 6)"),original))
    def test_public_cli_end_to_end(self):
        with TemporaryDirectory() as temp:
            f=Path(temp)/"result.json"
            cli=[sys.executable,"-m","core080.math_compute_rc4"]
            f.write_bytes(subprocess.check_output(cli+["certify",str(SAMPLE)],cwd=ROOT))
            got=subprocess.check_output(cli+["verify",str(SAMPLE),str(f)],cwd=ROOT)
            self.assertEqual(json.loads(got),{"verified":True})
    def test_exact_numeric_comparison_drives_boolean_branch(self):
        s="(gaṇanā p (upayoga gaṇita) (darśaya r (yadi (laghu (bhinnam 1 3) (bhinnam 2 5)) 7 0)))"
        self.assertEqual(val(s),7)
        s="(gaṇanā p (upayoga gaṇita) (darśaya r (laghu_vā_sama (bhinnam 1 3) (bhinnam 2 6))))"
        self.assertIs(val(s),True)
    def test_lilavati_worked_layout_and_ordered_subtraction(self):
        path=ROOT/"rc4_examples"/"lilavati_13.scl"
        source=path.read_text()
        report=run(source)
        self.assertEqual([x["value"] for x in report["payload"]["outputs"]],[360,9640])
        self.assertEqual([x["value"] for x in report["payload"]["checks"]],[360,9640,-9640])
        self.assertTrue(verify(source,report))
    def test_explicit_precision_aliases_and_negative_truncation(self):
        for expr,numer,denom in (
            ('(samāntanikaṭīkaraṇa (daśāṃśa "0.265") 2)',13,50),
            ('(dūrāntanikaṭīkaraṇa (daśāṃśa "0.265") 2)',27,100),
            ('(śūnyābhimukhacheda (daśāṃśa "-0.279") 2)',-27,100)):
            self.assertEqual(val("(gaṇanā p (upayoga gaṇita) (darśaya r "+expr+"))"),{"numerator":numer,"denominator":denom})
        with self.assertRaisesRegex(ComputeError,"explicit scale and tie policy"):
            run('(gaṇanā p (upayoga gaṇita) (darśaya r (round (daśāṃśa "0.265"))))')
