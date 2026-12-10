"""Controlled RC4 thematic verb morphology tests."""
from copy import deepcopy
import unicodedata
import unittest

from grammar.verb_tam_rc4 import VerbTAMError, verb_analyses


_READ = {
    'laṭ': ('paṭhati', 'paṭhataḥ', 'paṭhanti'),
    'laṅ': ('apaṭhat', 'apaṭhatām', 'apaṭhan'),
    'lṛṭ': ('paṭhiṣyati', 'paṭhiṣyataḥ', 'paṭhiṣyanti'),
    'loṭ': ('paṭhatu', 'paṭhatām', 'paṭhantu'),
    'vidhiliṅ': ('paṭhet', 'paṭhetām', 'paṭheyuḥ'),
}
_REMEMBER = {'predicate': 'smarati', 'dhātu': 'smṛ', 'present_stem': 'smara'}


class VerbTAMTests(unittest.TestCase):
    def test_all_fifteen_reading_surfaces(self):
        for lakara, forms in _READ.items():
            for number, form in zip(('ekavacana', 'dvivacana', 'bahuvacana'), forms):
                with self.subTest(form=form):
                    a, = verb_analyses(form)
                    self.assertEqual((a['predicate'], a['dhātu'], a['vacana'], a['lakāra']),
                                     ('paṭhati', 'paṭh', number, lakara))
                    self.assertEqual((a['puruṣa'], a['pada']), ('prathama', 'parasmaipada'))
                    ending = a['witnesses'][1]
                    self.assertEqual(ending['input'][:-1] + ending['replacement'], form)
                    self.assertEqual(ending['output'], form)
                    self.assertIn('Whitney', ending['paradigm_source'])

    def test_tense_mood_and_force_remain_distinct(self):
        for lakara, expected in {
            'laṭ': ('present', 'indicative', 'statement'),
            'laṅ': ('past', 'indicative', 'statement'),
            'lṛṭ': ('future', 'indicative', 'statement'),
            'loṭ': ('unspecified', 'imperative', 'directive'),
            'vidhiliṅ': ('unspecified', 'optative', 'potential'),
        }.items():
            analysis, = verb_analyses(_READ[lakara][0])
            self.assertEqual(tuple(analysis[k] for k in ('tense', 'mood', 'force')), expected)
        self.assertIn('not hard obligation', verb_analyses('paṭhet')[0]['witnesses'][-1]['note'])
        self.assertIn('not execution permission', verb_analyses('paṭhatu')[0]['witnesses'][-1]['note'])

    def test_custom_stems_work_but_are_not_inferred(self):
        self.assertEqual(verb_analyses('smarati'), [])
        self.assertEqual(verb_analyses('asmarat', [_REMEMBER]), [])
        self.assertEqual(verb_analyses('smariṣyati', [_REMEMBER]), [])
        decl = {**_REMEMBER, 'imperfect_stem': 'asmara', 'future_stem': 'smariṣya'}
        saved = deepcopy(decl)
        for word, lakara in (
            ('smarataḥ', 'laṭ'), ('asmaratām', 'laṅ'), ('smariṣyanti', 'lṛṭ'),
            ('smarantu', 'loṭ'), ('smareyuḥ', 'vidhiliṅ'),
        ):
            x, = verb_analyses(word, [decl])
            self.assertEqual(x['predicate'], 'smarati')
            self.assertEqual(x['lakāra'], lakara)
            self.assertEqual(x['witnesses'][0]['provenance'], 'user-declared-lexical-input')
        self.assertEqual(decl, saved)

    def test_homographs_are_retained_and_stably_sorted(self):
        # Same lexical input to two independently named controlled frames:
        # neither the module nor ordering chooses a frame.
        a = {**_REMEMBER, 'predicate': 'smara'}
        b = {**_REMEMBER, 'predicate': 'smarata'}
        left = verb_analyses('smarati', [b, a])
        self.assertEqual(left, verb_analyses('smarati', [a, b]))
        self.assertEqual([r['predicate'] for r in left], ['smara', 'smarata'])

    def test_variants_not_covered_and_prefix_is_explicit(self):
        for word in ('paṭhāmi', 'paṭhyate', 'paṭhitaḥ', 'paṭhitavyam', 'dadāti', 'chinatti'):
            self.assertEqual(verb_analyses(word), [])
        for word in ('ānayati', 'ānayat', 'ānayatu', 'ānayet'):
            x, = verb_analyses(word)
            self.assertEqual((x['predicate'], x['upasarga']), ('ānayati', 'ā'))
        self.assertEqual(verb_analyses(unicodedata.normalize('NFD', 'paṭhiṣyati')),
                         verb_analyses('paṭhiṣyati'))

    def test_malformed_declarations_fail_closed(self):
        for decl in ({}, 'not a list', [None], [_REMEMBER] * 2, [_REMEMBER] * 65,
                     [{**_REMEMBER, 'predicate': 'paṭhati'}], [{**_REMEMBER, 'bogus': 'asmara'}],
                     [{**_REMEMBER, 'present_stem': 'asmari'}], [{**_REMEMBER, 'future_stem': 'smara'}],
                     [{**_REMEMBER, 'imperfect_stem': 'a smara'}]):
            with self.subTest(decl=decl), self.assertRaises(VerbTAMError):
                verb_analyses('paṭhati', decl)
        for word in (None, '', 'paṭhati.', 'a' * 65, 'rāmaḥ paṭhati'):
            with self.subTest(word=word), self.assertRaises(VerbTAMError):
                verb_analyses(word)


if __name__ == '__main__':
    unittest.main()
