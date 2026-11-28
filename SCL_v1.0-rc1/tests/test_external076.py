import unittest
from pathlib import Path
from benchmarks.external076 import audit
ROOT=Path(__file__).resolve().parents[1]
class ExternalSampleTests(unittest.TestCase):
 def test_published_excerpt_counts(self):
  x=audit(ROOT/'external'/'ufal_published_excerpt_076.conllu')
  self.assertEqual(x['counts']['sentences'],3)
  self.assertEqual(x['counts']['syntactic_words'],13)
  self.assertEqual(x['counts']['multiword_tokens_excluded'],2)
 def test_metrics_not_invented(self):
  x=audit(ROOT/'external'/'ufal_published_excerpt_076.conllu')
  self.assertIsNone(x['UD_LAS']);self.assertIsNone(x['UD_UAS']);self.assertIsNone(x['observed_accuracy'])
 def test_no_unsupported_prediction_counted_correct(self):
  x=audit(ROOT/'external'/'ufal_published_excerpt_076.conllu')
  self.assertLessEqual(x['restricted_analyses'],3)
