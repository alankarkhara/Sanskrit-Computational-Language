"""Executable witnesses for the finite clause fragment."""
from copy import deepcopy
from itertools import permutations
import unicodedata
import unittest

from grammar.clause_roles_rc4 import ClauseRoleError, analyze_clause, verify_clause_analysis


def witnesses(report):
    return {role: (entry['lemma'], entry['vibhakti'], entry['role_definition_sutra'])
            for role, entry in report['analyses'][0]['bindings'].items()}


class ClauseRolesTests(unittest.TestCase):
    def test_clauses_cover_all_six_roles(self):
        clauses = {
            'rāmaḥ sītāyai phalam dadāti': {
                'kartā': ('rāma', 'prathamā', '1.4.54'),
                'karma': ('phala', 'dvitīyā', '1.4.49'),
                'sampradāna': ('sītā', 'caturthī', '1.4.32'),
            },
            'rāmaḥ dīpena gṛhe pustakam paṭhati': {
                'kartā': ('rāma', 'prathamā', '1.4.54'),
                'karma': ('pustaka', 'dvitīyā', '1.4.49'),
                'karaṇa': ('dīpa', 'tṛtīyā', '1.4.42'),
                'adhikaraṇa': ('gṛha', 'saptamī', '1.4.45'),
            },
            'rāmaḥ vṛkṣāt phalam chinatti': {
                'kartā': ('rāma', 'prathamā', '1.4.54'),
                'karma': ('phala', 'dvitīyā', '1.4.49'),
                'apādāna': ('vṛkṣa', 'pañcamī', '1.4.24'),
            },
        }
        for clause, expected in clauses.items():
            with self.subTest(clause=clause):
                report = analyze_clause(clause)
                self.assertEqual(report['status'], 'single')
                self.assertEqual(witnesses(report), expected)
                self.assertTrue(verify_clause_analysis(report))
                for entry in report['analyses'][0]['bindings'].values():
                    self.assertEqual(entry['morphology_trace'][0]['output'], entry['surface'])
                    self.assertTrue(entry['morphology_trace'][0]['rule_id'].startswith('NOM-'))

    def test_bringing_source_and_local_dative_recipient(self):
        bare = analyze_clause('rāmaḥ grāmāt phalam ānayati')
        self.assertEqual(bare['status'], 'single')
        self.assertEqual(witnesses(bare)['apādāna'], ('grāma', 'pañcamī', '1.4.24'))
        self.assertEqual(bare['finite_verb']['predicate'], 'ānayati')
        self.assertEqual(bare['finite_verb']['upasarga'], 'ā')
        self.assertEqual(bare['finite_verb']['vacana'], 'ekavacana')
        full = analyze_clause('rāmaḥ grāmāt sītāyai phalam ānayati')
        self.assertEqual(full['status'], 'single')
        self.assertEqual(witnesses(full)['sampradāna'], ('sītā', 'caturthī', '1.4.32'))
        self.assertTrue(verify_clause_analysis(full))
        with self.assertRaises(ClauseRoleError):
            analyze_clause('rāmaḥ grāmāt sītāyai ānayati')

    def test_predicate_and_nominal_word_order(self):
        tokens = 'rāmaḥ dīpena gṛhe pustakam paṭhati'.split()
        original = witnesses(analyze_clause(' '.join(tokens)))
        for order in permutations(tokens):
            with self.subTest(order=order):
                report = analyze_clause(' '.join(order))
                self.assertEqual(report['finite_verb']['position'], order.index('paṭhati'))
                self.assertEqual(witnesses(report), original)
                for entry in report['analyses'][0]['bindings'].values():
                    self.assertEqual(order[entry['position']], entry['surface'])

    def test_syncretic_form_is_not_guessed(self):
        for text in ('rāmaḥ vane gacchati', 'gacchati vane rāmaḥ'):
            report = analyze_clause(text)
            self.assertEqual(report['status'], 'ambiguous')
            options = {r: (entry['vibhakti'], entry['vacana'], entry['sense'])
                       for option in report['analyses'] for r, entry in option['bindings'].items()
                       if r != 'kartā'}
            self.assertEqual(options, {
                'karma': ('dvitīyā', 'dvivacana', 'motion-goal'),
                'adhikaraṇa': ('saptamī', 'ekavacana', 'adhikaraṇa'),
            })

    def test_nfc_unambiguous_instrument_and_overt_plural_agreement(self):
        phrase = 'rāmaḥ cakreṇa ghaṭam karoti'
        self.assertEqual(analyze_clause(unicodedata.normalize('NFD', phrase)), analyze_clause(phrase))
        self.assertEqual(witnesses(analyze_clause(phrase))['karaṇa'][0], 'cakra')
        report = analyze_clause('rāmāḥ pustakam paṭhanti')
        self.assertEqual(report['analyses'][0]['bindings']['kartā']['vacana'], 'bahuvacana')

    def test_unsupported_constructions_and_missing_or_duplicate_roles(self):
        for clause in (
            None, 'a'*513, 'rāmaḥ dīpena gacchati', 'rāmaḥ grāmāt phalam dadāti',
            'rāmaḥ pustakam paṭhanti', 'pustakam paṭhati', 'rāmaḥ paṭhati',
            'rāmaḥ sītāyai dadāti', 'rāmaḥ devaḥ pustakam paṭhati',
            'rāmaḥ pustakam paṭhati dadāti', 'rāmaḥ paṭhyate', 'rāmaḥ pustakaṃ paṭhati',
            'rāmaḥ pustakam ca paṭhati', 'rāmaḥ pustakam paṭhati.',
        ):
            with self.subTest(clause=clause), self.assertRaises(ClauseRoleError):
                analyze_clause(clause)

    def test_replay_rejects_forged_or_partial_candidate_set(self):
        report = analyze_clause('rāmaḥ vane gacchati')
        forged = deepcopy(report)
        forged['analyses'].pop()
        forged['status'] = 'single'
        self.assertFalse(verify_clause_analysis(forged))
        self.assertFalse(verify_clause_analysis({'input': None}))


if __name__ == '__main__':
    unittest.main()
