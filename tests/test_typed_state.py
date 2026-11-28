import unittest,copy
from grammar.typed_state import derive,verify,initial,transition,StateError,DerivationState

class TypedStateTests(unittest.TestCase):
    def test_derives(self):self.assertEqual(derive()['payload']['result'],'paṭhati')
    def test_replay(self):self.assertTrue(verify(derive()))
    def test_forged_hash(self):
        c=derive();c['sha256']='0'*64;self.assertFalse(verify(c))
    def test_rehashed_forgery(self):
        from grammar.typed_state import digest
        c=derive();c['payload']['steps'][1]['after']['ending']='ta';c['sha256']=digest(c['payload']);self.assertFalse(verify(c))
    def test_invalid_state(self):
        with self.assertRaises(StateError):DerivationState('paṭh','tip',('laṭ','parasmaipada','prathama','ekavacana'),'surface')
    def test_order_enforced(self):
        with self.assertRaises(StateError):transition(initial(),'1.3.9')
    def test_unsupported_root(self):
        with self.assertRaises(StateError):derive('gam','tip')
    def test_unsupported_affix(self):
        with self.assertRaises(StateError):derive('paṭh','sip')
    def test_states(self):
        s=initial();s=transition(s,'1.3.3');self.assertEqual(s.it_markers,('p',))
        s=transition(s,'1.3.9');self.assertEqual(s.ending,'ti')
    def test_nfc(self):
        self.assertEqual(initial('pat\u0323h').dhatu,'paṭh')

if __name__=='__main__':unittest.main()
