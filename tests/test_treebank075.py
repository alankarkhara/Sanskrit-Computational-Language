import itertools
import tempfile
import unittest
from pathlib import Path
from grammar.sentence import parse_sentence, verify_sentence_certificate, SentenceError
from grammar.ambiguity069 import nominal_candidates, resolve_nominal
from benchmarks.treebank075 import load_conllu, evaluate, CorpusError

class ExternalHarnessTests(unittest.TestCase):
    def test_conllu_filters_multiword_and_empty_nodes(self):
        data="# sent_id = example\n# text = rāmaḥ gacchati\n1\trāmaḥ\t_\tNOUN\t_\t_\t2\tnsubj\t_\t_\n1-2\tignored\t_\t_\t_\t_\t_\t_\t_\t_\n2\tgacchati\t_\tVERB\t_\t_\t0\troot\t_\t_\n2.1\textra\t_\t_\t_\t_\t_\t_\t_\t_\n"
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.conllu";p.write_text(data)
            items=list(load_conllu(p));self.assertEqual(items[0]["tokens"],["rāmaḥ","gacchati"])
            result=evaluate(p);self.assertEqual(result["sentences"],1);self.assertIsNone(result["UD_LAS"])

    def test_parser_rejects_malformed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.conllu";p.write_text("1\tx\ty\n")
            with self.assertRaises(CorpusError):list(load_conllu(p))

    def test_parser_rejects_empty(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.conllu";p.write_text("")
            with self.assertRaises(CorpusError):list(load_conllu(p))

    def test_sentence_permutation_invariance(self):
        # Canonical roles and surfaces must agree when the subject and object swap positions.
        nominals=["rāmaḥ","phalam"]
        reference=None
        for arrangement in itertools.permutations(nominals):
            c=parse_sentence(" ".join(arrangement+("paṭhati",)))
            meanings={ (a["surface"],a["role"]) for a in c["payload"]["analyses"][0]["nominals"] }
            if reference is None:reference=meanings
            self.assertEqual(meanings,reference)
            self.assertTrue(verify_sentence_certificate(c))

    def test_sentence_tamper_rejected(self):
        c=parse_sentence("rāmaḥ gacchati")
        c["payload"]["analyses"][0]["dependencies"][0]["role"]="karma"
        self.assertFalse(verify_sentence_certificate(c))

    def test_budget_fail_closed(self):
        with self.assertRaises(SentenceError):parse_sentence("rāmaḥ gacchati",max_analyses=0)

    def test_nominal_constraint_monotonicity(self):
        for word in ("rāmābhyām","rāmeṇa","phalam","rāmaḥ"):
            base=resolve_nominal(word,require_unique=False)
            for a in nominal_candidates(word):
                for key in ("lemma","vibhakti","vacana","liṅga"):
                    sub=resolve_nominal(word,{key:a[key]},require_unique=False)
                    self.assertLessEqual(sub["remaining_count"],base["remaining_count"])

    def test_ineligible_treebank_sentence_abstains(self):
        data="1\tunknown\t_\tNOUN\t_\t_\t2\tnsubj\t_\t_\n2\tverb\t_\tVERB\t_\t_\t0\troot\t_\t_\n"
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"tiny.conllu";p.write_text(data)
            r=evaluate(p);self.assertEqual(r["coverage"],0);self.assertEqual(r["observations"][0]["status"],"abstain")
