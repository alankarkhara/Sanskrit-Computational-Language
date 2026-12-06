from copy import deepcopy
from hashlib import sha256
from unicodedata import normalize

import unittest

from grammar.prior_clause_rc4 import (
    PriorClauseError, analyze_prior_clause, verify_prior_clause_report,
)


class PriorClauseTest(unittest.TestCase):
    def test_finite_and_absolutive_have_shared_actor_and_relative_order(self):
        report = analyze_prior_clause("pustakam paṭhitvā ; rāmaḥ gacchati")
        assert report["status"] == "single"
        row, = report["analyses"]
        assert report["rule"]["sutra"] == "3.4.21"
        assert report["rule"]["inherited_affix"]["from"] == "3.4.18"
        assert row["kartā_shared_by_construction"]["surface"] == "rāmaḥ"
        assert row["prior"]["position"] == 1
        assert row["prior"]["arguments"]["karma"]["surface"] == "pustakam"
        assert row["prior"]["arguments"]["karma"]["position"] == 0
        assert row["prior"]["independent_tense"] is None
        assert row["relation"] == "prior_event_before_main_event"
        assert verify_prior_clause_report(report)

    def test_shared_actor_keeps_number_and_identity(self):
        for source, number in [
            ("gatvā ; rāmau pustakam paṭhataḥ", "dvivacana"),
            ("pustakam paṭhitvā ; rāmāḥ gacchanti", "bahuvacana"),
            ("gatvā ; sītā pustakam paṭhati", "ekavacana"),
        ]:
            with self.subTest(source=source):
                row, = analyze_prior_clause(source)["analyses"]
                assert row["kartā_shared_by_construction"]["vacana"] == number

    def test_prior_is_not_absolute_past_even_when_main_is_future(self):
        row, = analyze_prior_clause("pustakam paṭhitvā ; rāmaḥ gamiṣyati")["analyses"]
        assert row["main"]["finite_verb"]["tense"] == "future"
        assert row["prior"]["independent_tense"] is None

    def test_unsupported_and_unsafe_to_interpret_inputs_are_rejected(self):
        for source in [
            "sītā pustakam paṭhitvā ; rāmaḥ gacchati",
            "rāmaḥ pustakam paṭhitvā ; rāmaḥ gacchati",
            "paṭhitvā ; rāmaḥ gacchati",
            "pustakam kṛtvā ; rāmaḥ gacchati",
            "gatvā ; gacchasi",
            "gatvā ; tvam gacchasi",
            "gatvā ;",
            "gatvā ; gatvā ; rāmaḥ gacchati",
            "pustakam paṭhitvā rāmaḥ gacchati",
            "pustakam paṭhitvā ; rāmaḥ gacchati" + (" " * 513),
            "rāmaḥ gacchati ; pustakam paṭhitvā",
            "gatvā ; rāmāḥ gacchati",
        ]:
            with self.subTest(source=source), self.assertRaises(PriorClauseError):
                analyze_prior_clause(source)

    def test_nfc_analysis_exact_input_hash_and_replay(self):
        source = normalize("NFD", "pustakam paṭhitvā ; rāmaḥ gacchati")
        report = analyze_prior_clause(source)
        assert report["input"] == source
        assert report["input_sha256"] == sha256(source.encode()).hexdigest()
        assert report["analyses"][0]["kartā_shared_by_construction"]["surface"] == "rāmaḥ"
        assert verify_prior_clause_report(report)
        for edit in ("input", "input_sha256", "rule", "boundary", "analyses"):
            tampered = deepcopy(report)
            tampered[edit] = "forged"
            assert not verify_prior_clause_report(tampered)
