import unittest
from pathlib import Path
from core080.native093 import compile_dialogue,verify_dialogue,NativeDialogueError
SRC=Path('core080/examples/native_clarification_093.scl').read_text(encoding='utf-8')
class Native093Tests(unittest.TestCase):
 def test_execute_and_verify(self):
  c=compile_dialogue(SRC);self.assertEqual(c['clarification']['state'],'approved');self.assertTrue(verify_dialogue(SRC,c))
 def test_missing_answer(self):
  with self.assertRaises(ValueError):compile_dialogue(SRC.replace('(uttara (kartṛ User) (kṣetra permission) (mūlya internal))',''))
 def test_wrong_actor(self):
  with self.assertRaises(ValueError):compile_dialogue(SRC.replace('(anumodana (kartṛ User))','(anumodana (kartṛ AgentB))'))
 def test_tampered(self):
  c=compile_dialogue(SRC);c['clarification']['contract']['permission']='external_requires_approval';self.assertFalse(verify_dialogue(SRC,c))
 def test_ambiguous_duplicate(self):
  with self.assertRaises(ValueError):compile_dialogue(SRC.replace('(owner User)','(owner User) (owner User)'))
 def test_determinism(self):self.assertEqual(compile_dialogue(SRC),compile_dialogue(SRC))
 def test_bad_object(self):
  with self.assertRaises(ValueError):compile_dialogue(SRC.replace('(object_id doc42)','(object_id missing)'))
 def test_unapproved(self):
  c=compile_dialogue(SRC.replace('(anumodana (kartṛ User))',''));self.assertEqual(c['clarification']['state'],'pending_approval')
