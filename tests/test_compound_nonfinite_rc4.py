"""Strict source, ambiguity, replay and no-effects tests for the new reviews."""
from copy import deepcopy
import unittest
from unicodedata import normalize

from grammar.causal_roles_rc4 import analyze_cause, verify_report as verify_cause
from grammar.compound_rc4 import analyze as compound, verify_report as verify_compound
from grammar.nonfinite_stems_rc4 import attach_affix
from grammar.reverse_sandhi_rc4 import analyze as reverse, verify_report as verify_reverse
from rc4_compound_nonfinite_check import run


class CompoundNonfiniteTests(unittest.TestCase):
    def test_release_evidence(self):
        self.assertEqual(run()["counts"],{"compounds":8,"reverse_sandhi":6,"nonfinite":4})

    def test_reverse_requires_declared_boundary_and_preserves_every_match(self):
        for vocab in (["rāma","rāmā","atra"],["atra","rāmā","rāma","rāma"]):
            r=reverse("rāmātra",vocab)
            self.assertEqual(r["status"],"unresolved")
            self.assertEqual({tuple(x["parts"]) for x in r["readings"]},{("rāma","atra"),("rāmā","atra")})
            self.assertTrue(verify_reverse(r))
        self.assertEqual(reverse("nīlotpala",["nīla"])["status"],"no_licensed_split")
        with self.assertRaises(ValueError):
            reverse("nīlotpala",["x"]*65)

    def test_reverse_keeps_exact_span_and_tampering_fails(self):
        text=normalize("NFD","dadhīndraḥ")
        r=reverse(text,["dadhi","indraḥ"])
        self.assertEqual(r["source_span"],{"text":text,"start":0,"end":len(text)})
        self.assertTrue(verify_reverse(r))
        forged=deepcopy(r)
        forged["readings"][0]["parts"][0]="dadhe"
        self.assertFalse(verify_reverse(forged))

    def test_compound_roles_and_inflection_do_not_invent_referents(self):
        r=compound("pītāmbaram")
        self.assertEqual(r["status"],"ambiguous")
        self.assertEqual({a["referent"]["scope"] for a in r["readings"]},{"head","external"})
        for a in r["readings"]:
            self.assertEqual(a["member_lemmas"],["pīta","ambara"])
            self.assertIsNone(a["referent"]["identity"])
        self.assertEqual(r["executable_candidates"],[])
        self.assertEqual(compound("rājapuruṣaḥ",referent_scope="external")["readings"],[])
        self.assertTrue(verify_compound(r))
        forged=deepcopy(r)
        forged["readings"].pop()
        self.assertFalse(verify_compound(forged))

    def test_prepared_bases_and_syntax_integrate_without_fact_claims(self):
        self.assertEqual(attach_affix("tumun","likhi")["surface"],"likhitum")
        self.assertEqual(attach_affix("ktvā","lekhi")["surface"],"lekhitvā")
        for surface in ("likhitum","lekhituṃ"):
            r=analyze_cause(f"rāmaḥ patraṃ {surface} na icchati")
            row,=r["readings"]
            self.assertEqual(row["relation"]["matrix_polarity"],"negated_in_text")
            self.assertEqual(row["relation"]["embedded_occurrence"],"not_established")
            self.assertEqual(row["infinitive"]["span"]["text"],surface)
            self.assertTrue(verify_cause(r))

    def test_prior_actor_and_source_exactness(self):
        text=" patraṃ  likhitvā ; rāmau gacchataḥ "
        r=analyze_cause(text)
        row,=r["readings"]
        data=row["grammatical_evidence"]
        self.assertEqual(data["kartā_shared_by_construction"]["vacana"],"dvivacana")
        for span in (data["prior"]["source_span"], data["prior"]["arguments"]["karma"]["source_span"]):
            self.assertEqual(span["text"],text[span["start"]:span["end"]])
        self.assertEqual(data["prior"]["arguments"]["karma"]["source_span"]["text"],"patraṃ")
        self.assertTrue(verify_cause(r))

    def test_unsupported_items_are_not_accepted_by_suffix_or_spelling_alone(self):
        for text in ("phalam likhitvā ; rāmaḥ gacchati","sītā patraṃ likhitvā ; rāmaḥ gacchati",
                     "pustakam kalpitvā ; rāmaḥ gacchati","rāmaḥ phalam likhitum icchati",
                     "rāmaḥ pustakam kalpitum gacchati"):
            with self.subTest(text=text),self.assertRaises(ValueError):
                analyze_cause(text)


if __name__=="__main__":
    unittest.main()
