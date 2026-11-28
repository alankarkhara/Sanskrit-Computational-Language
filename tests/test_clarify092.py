import unittest
from core080.clarify092 import Session,ClarificationError,verify_certificate

class ClarificationTests(unittest.TestCase):
    def fresh(self):return Session({'User':'human','AgentB':'agent'},{'doc42':'UTF8Document'},'task42',owner='User',contract={'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān','object_id':'doc42'})
    def complete(self):
        s=self.fresh();s.ask('AgentB');s.answer('User',{'object_type':'UTF8Document','result_type':'Int64','effect':'śuddha','constraints':['source_only','no_modify'],'permission':'internal'});return s
    def test_missing_questions(self):self.assertEqual({v['field'] for v in self.fresh().ask('AgentB')},{'object_type','result_type','effect','constraints','permission'})
    def test_approval(self):
        s=self.complete();s.propose();self.assertTrue(verify_certificate(s.approve('User')))
    def test_no_approval_execution(self):
        with self.assertRaises(ClarificationError):self.complete().approve('AgentB')
    def test_invalid_actor(self):
        s=self.fresh();s.ask('AgentB')
        with self.assertRaises(ClarificationError):s.answer('AgentB',{'permission':'internal'})
    def test_unrequested_field(self):
        s=self.fresh();s.ask('AgentB')
        with self.assertRaises(ClarificationError):s.answer('User',{'operation':'yoga'})
    def test_wrong_type(self):
        s=self.fresh();s.ask('AgentB');p=s.answer('User',{'object_type':'Int64'})
        self.assertTrue(any(x['field']=='object_type' for x in p))
    def test_wrong_operation(self):
        s=self.fresh();s.contract['operation']='unknown';self.assertTrue(any(x['field']=='operation' for x in s.ask('AgentB')))
    def test_determinism(self):
        a=self.complete();b=self.complete();a.propose();b.propose();self.assertEqual(a.approve('User'),b.approve('User'))
    def test_tamper(self):
        c=self.complete();c.propose();cert=c.approve('User');cert['contract']['permission']='external_requires_approval';self.assertFalse(verify_certificate(cert))
    def test_no_drop_constraints(self):
        s=self.complete();s.contract['effect']='bāhya';s.ask('AgentB')
        with self.assertRaises(ClarificationError):s.answer('User',{'constraints':[]})
    def test_rejected(self):
        s=self.fresh();s.reject('User','not_authorized')
        with self.assertRaises(ClarificationError):s.propose()
    def test_unknown_object(self):
        s=self.fresh();s.contract['object_id']='missing';self.assertTrue(any(p['reason']=='unknown_object' for p in s.ask('AgentB')))
