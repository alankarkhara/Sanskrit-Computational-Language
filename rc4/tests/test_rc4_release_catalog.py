"""Use positive and refusal cases to check vocabulary without promoting it to authority."""
import json
import unittest

from core080.math_compute_rc4 import ComputeError, run, vocabulary
from grammar.clause_tam_rc4 import analyze_clause, verify_clause_analysis
from grammar.nominal_productive_rc4 import generate_nominal, nominal_analyses
from grammar.workflow_vocab_rc4 import analysis_profiles, noun_declarations, vocabulary as workflow
from morphology.engine import CASES, NUMBERS
from validation_rc4.release_preservation import audit


# Small arguments chosen to expose order, type or a tie where applicable.
ARGS = {
    "add":"2 3", "subtract":"9 4", "multiply":"2 4", "divide":"7 2",
    "power":"2 3", "gcd":"12 8", "lcm":"12 8", "modulo":"-7 3",
    "equal":"1 2", "less_than":"1 2", "less_or_equal":"2 2",
    "dot":"(sūcī 1 2) (sūcī 3 4)",
    "matrix_multiply":"(sūcī (sūcī 2)) (sūcī (sūcī 4))",
    "determinant":"(sūcī (sūcī 2 1) (sūcī 1 2))",
    "solve_linear":"(sūcī (sūcī 2)) (sūcī 1)",
    "mean":"(sūcī 1 4)", "median":"(sūcī 2 8 3)",
    "round_half_away":"(bhinnam 5 2) 0", "round_half_even":"(bhinnam 5 2) 0", "truncate":"(bhinnam -29 10) 0",
    "sequence_count":"(sūcī 1 1 2)", "sequence_sort":"(sūcī 2 1 2)",
    "sequence_index":"(sūcī 4 7) 0", "sequence_slice":"(sūcī 4 7 9) 0 2",
    "sequence_distinct":"(sūcī 2 1 2)", "sequence_range":"1 4",
    "sequence_concat":"(sūcī 2 1) (sūcī 4)",
    "set_union":"(sūcī 2 1) (sūcī 2 3)",
    "set_intersection":"(sūcī 2 1) (sūcī 2 3)",
    "set_difference":"(sūcī 2 1) (sūcī 2 3)",
    "set_contains":"(sūcī 1 2) 2", "bool_not":"satya",
    "bool_and":"satya asatya", "bool_or":"satya asatya", "bool_xor":"satya satya",
}


def block(op, args, package=""):
    """Build a single-output native block, with an explicit import if supplied."""
    imports = f"(upayoga {package})" if package else ""
    return f"(gaṇanā p {imports} (darśaya r ({op} {args})))"


class ReleaseCatalog(unittest.TestCase):
    def test_exact_historical_baselines(self):
        result = audit()
        self.assertEqual(result["RC1"]["file_count"], 357)
        self.assertEqual(result["RC2"]["manifest_verified_files"], 376)

    def test_all_math_aliases_resolve_only_in_their_package(self):
        reg = vocabulary()
        self.assertEqual(set(ARGS), set(reg["canonical_operators"]))
        for alias, canonical in reg["aliases"].items():
            with self.subTest(alias=alias, canonical=canonical):
                domain = reg["canonical_operators"][canonical]
                package = {"math": "gaṇita", "compute": "saṅgaṇana"}[domain]
                wrong = {"math": "saṅgaṇana", "compute": "gaṇita"}[domain]
                value = lambda op: run(block(op, ARGS[canonical], package))["payload"]["outputs"][0]["value"]
                self.assertEqual(json.dumps(value(alias), sort_keys=True), json.dumps(value(canonical), sort_keys=True))
                with self.assertRaises(ComputeError):
                    run(block(alias, ARGS[canonical], wrong))

    def test_all_math_reference_labels_stay_non_executable(self):
        labels = [r["term"] for r in vocabulary()["terms"] if r["status"] == "reference_only"]
        self.assertTrue(labels)
        for label in labels:
            with self.subTest(label=label), self.assertRaisesRegex(ComputeError, "unknown native operation"):
                run(block(label, "2", "gaṇita"))

    def test_each_nominal_paradigm_cell_round_trips_without_losing_syncretism(self):
        decl = noun_declarations()
        for row in workflow()["nouns"]:
            lemma = row["lemma"]
            self.assertTrue(row["source"] and row["note"])
            if row["paradigm"] is None:
                self.assertNotIn(lemma, decl)
                continue
            expected = {}
            for case in CASES:
                for number in NUMBERS:
                    result = generate_nominal(lemma, case, number, decl)
                    expected.setdefault(result["surface"], set()).add((case, number))
            for form, matches in expected.items():
                with self.subTest(lemma=lemma, form=form):
                    got = { (a["vibhakti"], a["vacana"])
                            for a in nominal_analyses(form, decl) if a["lemma"] == lemma }
                    self.assertEqual(got, matches)

    def test_all_registered_workflow_forms_are_admitted_with_their_declared_meaning(self):
        subjects = {"send":"rāmaḥ sītāyai patram", "retry":"rāmaḥ", "schedule":"rāmaḥ"}
        for tokens, profile in analysis_profiles():
            form, operation = " ".join(tokens), profile["workflow_concept"]
            prefix = ("" if profile["force"] in {"approval_report","approval_obligation"}
                      else subjects.get(operation,"rāmaḥ patram"))
            if not prefix:
                prefix = "patram"
            utterance = f"{prefix} {form}"
            with self.subTest(utterance=utterance):
                result = analyze_clause(utterance)
                self.assertTrue(verify_clause_analysis(result))
                signatures = {(row["finite_verb"]["workflow_concept"], row["finite_verb"]["force"],
                               row["finite_verb"]["execution_class"]) for row in result["analyses"]}
                self.assertEqual(signatures, {(operation, profile["force"], profile["execution_class"])})

    def test_every_native_rc4_predicate_has_a_semantic_contrast(self):
        from core080.paragraph_rc4 import library, rule
        from validation_rc4.predicate_contrasts import CASES
        definitions = library()
        self.assertEqual(set(definitions), set(CASES))
        for name, vectors in CASES.items():
            fields = [field for field, _ in definitions[name][2]]
            for inputs, expected in vectors:
                with self.subTest(rule=name, inputs=inputs):
                    actual = rule(name, **dict(zip(fields, inputs, strict=True)))
                    self.assertEqual((type(actual), actual), (type(expected), expected))

    def test_checked_in_catalog_matches_all_registries(self):
        from validation_rc4.document_catalog import DOC, render
        self.assertEqual(DOC.read_text(), render())
