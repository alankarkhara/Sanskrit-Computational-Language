import unittest,copy
from pathlib import Path
from core080.tasks087 import compile_tasks, verify_tasks, TaskError

ROOT=Path(__file__).resolve().parents[1]
class Tasks087Tests(unittest.TestCase):
    def load(self,name):return (ROOT/'core080/examples'/name).read_text()
    def test_user_to_agent(self):
        c=compile_tasks(self.load('task_user_agent_087.scl'))
        self.assertEqual(c['states']['report1']['status'],'accepted')
        self.assertTrue(verify_tasks(self.load('task_user_agent_087.scl'),c))
    def test_agent_to_agent(self):
        c=compile_tasks(self.load('task_agent_agent_087.scl'))
        self.assertTrue(c['states']['inspect7']['approval'])
        self.assertEqual([m['kind'] for m in c['messages']],['request','clarify','answer','approve','accept_task'])
    def test_tamper_rejected(self):
        s=self.load('task_user_agent_087.scl'); c=compile_tasks(s);c['messages'][0]['target']='other_document'
        self.assertFalse(verify_tasks(s,c))
    def test_unknown_action_rejected(self):
        with self.assertRaises(TaskError):compile_tasks(self.load('task_user_agent_087.scl').replace('saṃkṣip','execute_money_transfer'))
    def test_duplicate_role_rejected(self):
        s=self.load('task_user_agent_087.scl').replace('(lakṣya document42)','(lakṣya document42) (lakṣya other)')
        with self.assertRaises(TaskError):compile_tasks(s)
    def test_missing_field_rejected(self):
        s=self.load('task_user_agent_087.scl').replace('(pariṇāma five_bullets)','')
        with self.assertRaises(TaskError):compile_tasks(s)
    def test_unknown_target_rejected(self):
        s=self.load('task_user_agent_087.scl').replace('(lakṣya document42)','(lakṣya anirdiṣṭa)')
        with self.assertRaises(TaskError):compile_tasks(s)
    def test_wrong_assignee_rejected(self):
        s=self.load('task_user_agent_087.scl').replace('(pratigraha (kartṛ AgentA)','(pratigraha (kartṛ User)')
        with self.assertRaises(TaskError):compile_tasks(s)
    def test_no_approval_rejected(self):
        s=self.load('task_agent_agent_087.scl').replace('  (anumodana (kartṛ AgentA) (pratigrahītṛ AgentB) (viṣaya inspect7))','')
        with self.assertRaises(TaskError):compile_tasks(s)
    def test_no_unanswered_clarifications(self):
        s=self.load('task_agent_agent_087.scl').replace('  (uttara (kartṛ AgentA) (pratigrahītṛ AgentB)\n    (viṣaya inspect7) (kṣetra maryādā) (mūlya do_not_modify_source))','')
        with self.assertRaises(TaskError):compile_tasks(s)
    def test_decline_valid(self):
        s=self.load('task_user_agent_087.scl').replace('  (pratigraha (kartṛ AgentA) (pratigrahītṛ User) (viṣaya report1))','  (nirākaraṇa (kartṛ AgentA) (pratigrahītṛ User) (viṣaya report1) (kāraṇa insufficient_information))')
        self.assertEqual(compile_tasks(s)['states']['report1']['status'],'declined')
    def test_ambiguous_constraints_rejected(self):
        s=self.load('task_user_agent_087.scl').replace('(maryādā source_only)','(maryādā anirdiṣṭa)')
        with self.assertRaises(TaskError):compile_tasks(s)
if __name__=='__main__':unittest.main()
