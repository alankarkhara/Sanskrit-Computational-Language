import unittest
from grammar.sentence import parse_sentence, verify_sentence_certificate, SentenceError

class SentenceTests(unittest.TestCase):
    def test_simple(self):
        c=parse_sentence('rāmaḥ phalam paṭhati')
        self.assertTrue(verify_sentence_certificate(c))
        self.assertEqual([d['role'] for d in c['payload']['analyses'][0]['dependencies']], ['kartā','karma'])
    def test_dual(self):
        self.assertEqual(parse_sentence('rāmau phale paṭhataḥ')['payload']['finite_verb']['vacana'],'dvivacana')
    def test_plural(self):
        self.assertEqual(parse_sentence('rāmāḥ phalāni paṭhanti')['payload']['finite_verb']['vacana'],'bahuvacana')
    def test_agreement_rejected(self):
        with self.assertRaises(SentenceError):parse_sentence('rāmau gacchati')
    def test_case_not_role(self):
        with self.assertRaises(SentenceError):parse_sentence('rāmeṇa phalam paṭhati')
    def test_missing_agent(self):
        with self.assertRaises(SentenceError):parse_sentence('rāmam paṭhati')
    def test_intransitive_rejected_object(self):
        with self.assertRaises(SentenceError):parse_sentence('rāmaḥ phalam gacchati')
    def test_intransitive(self):
        self.assertEqual(len(parse_sentence('rāmaḥ gacchati')['payload']['analyses']),1)
    def test_role_reordering(self):
        a=parse_sentence('rāmaḥ phalam paṭhati')
        b=parse_sentence('phalam rāmaḥ paṭhati')
        self.assertEqual(set(x['role'] for x in a['payload']['analyses'][0]['nominals']),set(x['role'] for x in b['payload']['analyses'][0]['nominals']))
    def test_unknown(self):
        with self.assertRaises(SentenceError):parse_sentence('rāmaḥ phalam bhavati')
    def test_corrupt_certificate(self):
        c=parse_sentence('rāmaḥ gacchati');c['sha256']='0'
        self.assertFalse(verify_sentence_certificate(c))
    def test_dative(self):
        a=parse_sentence('rāmaḥ devāya phalam dadāti')
        self.assertEqual({d['role'] for d in a['payload']['analyses'][0]['dependencies']},{'kartā','karma','sampradāna'})
if __name__=='__main__':unittest.main()

class AmbiguityTests(unittest.TestCase):
    def test_order_is_not_subject(self):
        result=parse_sentence('rāmau phalam paṭhati')
        roles=[(x['surface'],x['role']) for x in result['payload']['analyses'][0]['nominals']]
        self.assertEqual(roles,[('rāmau','karma'),('phalam','kartā')])
    def test_neuter_syncretism_preserved(self):
        x=parse_sentence('phalam rāmam paṭhati')
        self.assertEqual(x['payload']['analyses'][0]['nominals'][0]['role'],'kartā')
    def test_number_mismatch(self):
        with self.assertRaises(SentenceError):parse_sentence('rāmāḥ gacchati')
