"""Productive RC4 patterns, all-slot round trips and source-scope controls."""
import json
import unicodedata
import unittest

from grammar.nominal_productive_rc4 import (
    DEFAULT_DECLARATIONS, NominalProductiveError, generate_nominal, nominal_analyses,
)
from morphology import MorphologyEngine
from morphology.engine import CASES, NUMBERS


SG, DU, PL = NUMBERS
EXPLICIT = {"nara": "a_m", "kamala": "a_n", "senā": "ā_f", "ratha": "a_m"}


class ProductiveNominalRC4Tests(unittest.TestCase):
    def test_reviewed_cells_in_three_newly_declared_paradigms(self):
        rows = (
            ("nara", "prathamā", SG, "naraḥ"), ("nara", "dvitīyā", DU, "narau"),
            ("nara", "tṛtīyā", SG, "nareṇa"), ("nara", "dvitīyā", PL, "narān"),
            ("nara", "ṣaṣṭhī", PL, "narāṇām"), ("nara", "caturthī", SG, "narāya"),
            ("nara", "saptamī", PL, "nareṣu"), ("kamala", "prathamā", SG, "kamalam"),
            ("kamala", "dvitīyā", DU, "kamale"), ("kamala", "prathamā", PL, "kamalāni"),
            ("kamala", "ṣaṣṭhī", DU, "kamalayoḥ"), ("kamala", "pañcamī", SG, "kamalāt"),
            ("senā", "prathamā", SG, "senā"), ("senā", "dvitīyā", SG, "senām"),
            ("senā", "tṛtīyā", SG, "senayā"), ("senā", "caturthī", SG, "senāyai"),
            ("senā", "ṣaṣṭhī", DU, "senayoḥ"), ("senā", "tṛtīyā", PL, "senābhiḥ"),
            ("senā", "saptamī", PL, "senāsu"), ("senā", "sambodhana", SG, "sene"),
        )
        for lemma, case, number, expected in rows:
            with self.subTest(lemma=lemma, case=case, number=number):
                a = generate_nominal(lemma, case, number, EXPLICIT)
                self.assertEqual(a["surface"], expected)
                self.assertEqual(a["lexical_class_source"], "explicit declaration")
                self.assertIsNone(a["semantic_karaka"])
                self.assertIn(a, nominal_analyses(expected, EXPLICIT))

    def test_no_undeclared_lexical_class_guesses(self):
        self.assertEqual(nominal_analyses("nareṇa"), [])
        self.assertEqual(nominal_analyses("kamalāni"), [])
        with self.assertRaisesRegex(NominalProductiveError, "undeclared"):
            generate_nominal("nara", "prathamā", SG)
        # Explicitly declaring an IAST-shaped test stem is a lexical premise,
        # not a claim that the word is attested or that its class was inferred.
        self.assertEqual(generate_nominal("vadata", "prathamā", SG, {"vadata": "a_m"})["surface"], "vadataḥ")

    def test_retains_nominal_syncretism_and_lexical_collision(self):
        keys = lambda surf, decl: {
            (x["lemma"], x["vibhakti"], x["vacana"]) for x in nominal_analyses(surf, decl)
        }
        self.assertEqual(keys("kamalam", EXPLICIT),
                         {("kamala", "prathamā", SG), ("kamala", "dvitīyā", SG), ("kamala", "sambodhana", SG)})
        self.assertEqual(keys("senābhyām", EXPLICIT),
                         {("senā", case, DU) for case in ("tṛtīyā", "caturthī", "pañcamī")})
        mixed = keys("vane", {"vanā": "ā_f"})
        self.assertIn(("vana", "saptamī", SG), mixed)
        self.assertIn(("vanā", "prathamā", DU), mixed)
        self.assertIn(("vanā", "sambodhana", SG), mixed)

    def test_natva_targets_suffix_and_preserves_final_n(self):
        a = generate_nominal("nara", "tṛtīyā", SG, EXPLICIT)
        self.assertEqual([x["output"] for x in a["derivation"]], ["narena", "nareṇa"])
        self.assertEqual(a["derivation"][-1]["suffix_n_index"], 4)
        self.assertEqual(a["derivation"][-1]["classical_references"], ["8.4.1", "8.4.2"])
        final = generate_nominal("rāma", "dvitīyā", PL)
        self.assertEqual(final["surface"], "rāmān")
        self.assertIn("8.4.37", final["derivation"][-1]["classical_references"])
        d = generate_nominal("rāma", "ṣaṣṭhī", PL)
        self.assertEqual(d["surface"], "rāmāṇām")
        self.assertEqual(MorphologyEngine().generate("rāma", "ṣaṣṭhī", PL).surface, "rāmānām")
        self.assertEqual(nominal_analyses("rāmānām"), [])
        self.assertEqual(generate_nominal("gṛha", "tṛtīyā", SG)["surface"], "gṛheṇa")
        self.assertEqual(generate_nominal("gṛha", "prathamā", PL)["surface"], "gṛhāṇi")
        self.assertEqual(generate_nominal("ratha", "tṛtīyā", SG, EXPLICIT)["surface"], "rathena")
        self.assertEqual(len(generate_nominal("ratha", "tṛtīyā", SG, EXPLICIT)["derivation"]), 1)

    def test_all_cells_round_trip_and_are_json_safe(self):
        for lemma in [*DEFAULT_DECLARATIONS, *EXPLICIT]:
            for case in CASES:
                for number in NUMBERS:
                    a = generate_nominal(lemma, case, number, EXPLICIT)
                    with self.subTest(lemma=lemma, case=case, number=number):
                        b = nominal_analyses(a["surface"], EXPLICIT)
                        self.assertIn(a, b)
                        self.assertEqual(json.loads(json.dumps(b, ensure_ascii=False)), b)
                        self.assertEqual(a["derivation"][-1]["output"], a["surface"])
        # Mutation of a returned trace must not become evidence for the next call.
        x = nominal_analyses("nareṇa", EXPLICIT)
        x[0]["derivation"][-1]["trigger"] = "tampered"
        self.assertEqual(nominal_analyses("nareṇa", EXPLICIT)[0]["derivation"][-1]["trigger"], "r")

    def test_bad_declarations_fail_closed_and_nfc_is_deterministic(self):
        for decl in ({"nara": "ā_f"}, {"nara": []}, {"rāma": "a_n"}, {"ma nu": "a_m"},
                     {"rāma": "a_m", "ra\u0304ma": "a_m"}, {3: "a_m"}, ["nara"]):
            with self.subTest(declarations=decl), self.assertRaises(NominalProductiveError):
                nominal_analyses("nareṇa", decl)
        self.assertEqual(
            nominal_analyses(unicodedata.normalize("NFD", "rāmeṇa")), nominal_analyses("rāmeṇa"),
        )
        self.assertEqual(nominal_analyses("devaḥ", {"rāma": "a_m"}), nominal_analyses("devaḥ"))
        for token in ("dev aḥ", "रामः", "DEVA", "a" * 65):
            with self.subTest(token=token), self.assertRaises(NominalProductiveError):
                nominal_analyses(token)


if __name__ == "__main__":
    unittest.main()
