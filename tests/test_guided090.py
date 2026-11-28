import unittest
from guided090.interface import draft,confirm,ClarificationRequired
class GuidedTests(unittest.TestCase):
    def setUp(self):self.docs={'document42':b'alpha beta\ngamma'}
    def test_valid(self):
        d=draft('Count tokens in document42',self.docs)
        self.assertEqual(d['status'],'needs_approval')
        self.assertEqual(d['contract']['object']['id'],'document42')
    def test_approval(self):self.assertEqual(confirm(draft('Count tokens in document42',self.docs),True)['status'],'approved_contract')
    def test_no_implicit_consent(self):
        with self.assertRaises(ClarificationRequired):confirm(draft('Count tokens in document42',self.docs),False)
    def test_no_words_default(self):
        with self.assertRaises(ClarificationRequired):draft('Count words in document42',self.docs)
    def test_no_unregistered(self):
        with self.assertRaises(ClarificationRequired):draft('Count tokens in document43',self.docs)
    def test_no_other_action(self):
        with self.assertRaises(ClarificationRequired):draft('Send document42 to the client',self.docs)
    def test_no_vague(self):
        with self.assertRaises(ClarificationRequired):draft('Do this please',self.docs)
    def test_no_binary(self):
        with self.assertRaises(ClarificationRequired):draft('Count tokens in document42',{'document42':b'\xff'})
    def test_digest_changes(self):
        a=draft('Count tokens in document42',self.docs)
        b=draft('Count tokens in document42',{'document42':b'alpha beta'})
        self.assertNotEqual(a['preview']['sha256'],b['preview']['sha256'])
