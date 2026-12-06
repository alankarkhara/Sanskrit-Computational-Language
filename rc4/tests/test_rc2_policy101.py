import unittest,copy
from pathlib import Path
from core080.policy091 import compile_policy,PolicyError,verify_policy
from core080.unified094 import Kernel,KernelError
from core080.clarify092 import ClarificationError
from core080.bridge097 import translate,BridgeError
from core080.grounded088 import digest
from core080.agents084 import sha

BASE=(Path(__file__).resolve().parents[1]/'core080/examples/paninian_policy_091.scl').read_text()
PARENT_ACCEPT='(pratigraha (viṣaya parent) (kartṛ AgentA))'
CHILD_ACCEPT='(pratigraha (viṣaya child) (kartṛ AgentB))'
INHERIT='(anuvṛtti (mūla parent) (śiṣya child))'
NO_MOD='(maryādā (viṣaya parent) (niyama no_modify))'
EXC='(apavāda (viṣaya child) (niyama no_modify) (kartṛ User))'

class Policy101Tests(unittest.TestCase):
    def late(self):return BASE.replace(PARENT_ACCEPT,'').replace(NO_MOD,'').replace(CHILD_ACCEPT,NO_MOD+' '+PARENT_ACCEPT+' '+CHILD_ACCEPT)
    def test_late_inheritance(self):
        c=compile_policy(self.late());self.assertEqual(c['tasks']['child']['constraints'],['no_modify','source_only']);self.assertTrue(verify_policy(self.late(),c))
    def test_late_exception(self):
        with self.assertRaises(PolicyError):compile_policy(BASE.replace(CHILD_ACCEPT,CHILD_ACCEPT+' '+EXC))
    def test_preaccept_exception(self):self.assertEqual(compile_policy(BASE.replace(CHILD_ACCEPT,EXC+' '+CHILD_ACCEPT))['tasks']['child']['constraints'],['source_only'])
    def test_local_constraint_cannot_be_waived_by_parent(self):
        local='(maryādā (viṣaya child) (niyama no_modify))'
        s=BASE.replace(CHILD_ACCEPT,local+' '+EXC+' '+CHILD_ACCEPT)
        self.assertIn('no_modify',compile_policy(s)['tasks']['child']['constraints'])
    def test_late_attachment_of_accepted_child(self):
        with self.assertRaises(PolicyError):compile_policy(BASE.replace(INHERIT,'').replace(CHILD_ACCEPT,CHILD_ACCEPT+' '+INHERIT))
    def test_late_competition_of_accepted_task(self):
        other='(ādeśa (id other) (kartṛ AgentA) (pratigrahītṛ AgentB) (kriyā saṃkṣip) (lakṣya doc42) (prakāra UTF8Document) (pariṇāma Text) (prabhāva śuddha))'
        conflict='(vipratiṣedha (prathama child) (dvitīya other))'
        with self.assertRaises(PolicyError):compile_policy(BASE.replace(CHILD_ACCEPT,CHILD_ACCEPT+' '+other+' '+conflict))
    def test_grandchild_late_propagation(self):
        s=self.late().replace('(bhāgī AgentB abhikartṛ)','(bhāgī AgentB abhikartṛ) (bhāgī AgentC abhikartṛ)')
        grant='(adhikāra (kartṛ AgentC) (kriyā saṃkṣip) (prabhāva śuddha))'
        third='(ādeśa (id grandchild) (kartṛ AgentB) (pratigrahītṛ AgentC) (kriyā saṃkṣip) (lakṣya doc42) (prakāra UTF8Document) (pariṇāma Text) (prabhāva śuddha))'
        link='(anuvṛtti (mūla child) (śiṣya grandchild))';accept='(pratigraha (viṣaya grandchild) (kartṛ AgentC))'
        s=s.replace(INHERIT,INHERIT+' '+grant+' '+third+' '+link).replace(CHILD_ACCEPT,CHILD_ACCEPT+' '+accept)
        self.assertEqual(compile_policy(s)['tasks']['grandchild']['constraints'],['no_modify','source_only'])
    def test_late_no_external_blocks_descendant(self):
        s=self.late().replace(NO_MOD,'(maryādā (viṣaya parent) (niyama no_external))')
        s=s.replace('(kartṛ AgentB) (kriyā saṃkṣip) (prabhāva śuddha)','(kartṛ AgentB) (kriyā prakāśaya) (prabhāva bāhya)').replace('(pratigrahītṛ AgentB) (kriyā saṃkṣip) (lakṣya doc42) (prakāra UTF8Document) (pariṇāma Text) (prabhāva śuddha)','(pratigrahītṛ AgentB) (kriyā prakāśaya) (lakṣya doc42) (prakāra UTF8Document) (pariṇāma DeliveryReceipt) (prabhāva bāhya)')
        with self.assertRaises(PolicyError):compile_policy(s)
    def test_external_approval_invalidated_by_constraint(self):
        s='''(nīti_saṃvāda (bhāgī User manuṣya) (bhāgī AgentA abhikartṛ)
        (vastu (id doc) (prakāra UTF8Document)) (adhikāra (kartṛ AgentA) (kriyā prakāśaya) (prabhāva bāhya))
        (ādeśa (id t) (kartṛ User) (pratigrahītṛ AgentA) (kriyā prakāśaya) (lakṣya doc) (prakāra UTF8Document) (pariṇāma DeliveryReceipt) (prabhāva bāhya))
        (anumodana (viṣaya t) (kartṛ User)) (maryādā (viṣaya t) (niyama source_only)) (pratigraha (viṣaya t) (kartṛ AgentA)))'''
        with self.assertRaises(PolicyError):compile_policy(s)

class ContractPinTests(unittest.TestCase):
    def kernel(self):
        c={'requester':'User','executor':'AgentB','operation':'gaṇaya_śabdān','object_id':'doc42','object_type':'UTF8Document','result_type':'Int64','effect':'śuddha','permission':'internal','constraints':['no_modify']}
        return Kernel('task42','User',{'User':'manuṣya','AgentB':'abhikartṛ'},{'doc42':'UTF8Document','doc43':'UTF8Document'},c)
    def test_change_after_proposal(self):
        k=self.kernel();k.propose();k.session.contract['object_id']='doc43'
        with self.assertRaises(ClarificationError):k.approve('User')
    def test_change_after_approval(self):
        k=self.kernel();k.propose();k.approve('User');k.session.contract['object_id']='doc43'
        o={'type':'UTF8Document','value':'one two'};o['sha256']=digest(o)
        with self.assertRaises(BridgeError):translate(k,{'doc43':o})
    def test_change_after_approval_kernel(self):
        k=self.kernel();k.propose();k.approve('User');k.session.contract['object_id']='doc43'
        with self.assertRaises(KernelError):k.begin('AgentB',{'authorized':True,'executor':'AgentB','allowed_effect':'śuddha','contract_hash':sha(k.session.contract)})
    def test_change_during_execution(self):
        k=self.kernel();k.propose();k.approve('User');k.begin('AgentB',{'authorized':True,'executor':'AgentB','allowed_effect':'śuddha','contract_hash':sha(k.session.contract)})
        k.session.contract['object_id']='doc43'
        with self.assertRaises(KernelError):k.finish('AgentB',{'status':'success'},{'verified':True,'contract_hash':sha(k.session.contract)})
