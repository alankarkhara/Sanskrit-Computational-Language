import copy, unittest
from core080.rules081 import compile_081, execute_081, certify_081, verify_081, _options, _optimize
from core080 import SclError
SRC='''(krama
 (kārya calc ((kartṛ Int)) Int (yoga kartṛ 0))
 (darśaya (āhvāna calc (kartṛ (guṇana 1 7))))
 (darśaya (yadi satya (yoga 4 0) (bhāga 1 0)))
)'''
class TestRule081(unittest.TestCase):
 def test_output(self): self.assertEqual(execute_081(SRC),[7,4])
 def test_effective_rewrites(self):
  c=compile_081(SRC); self.assertGreaterEqual(len(c['steps']),3)
 def test_scope_protect(self):
  c=compile_081(SRC,{'scopes':{'function:calc':[]}})
  self.assertFalse(any(x['scope']=='function:calc' for x in c['steps']))
 def test_disabled(self):self.assertEqual(compile_081(SRC,{'inherited':{'enabled':False}})['steps'],[])
 def test_exception(self):
  s='(krama (darśaya (yoga 0 0)))'
  c=compile_081(s,{'exceptions':{'add-zero-left':['add-zero-right']}})
  self.assertIn('add-zero-right',c['steps'][0]['suppressed'])
 def test_visibility(self):
  c=compile_081(SRC,{'visibility':{'add-zero-right':'simplified'}})
  self.assertTrue(any(t['phase']=='simplified' and t['applied']=='add-zero-right' for t in c['steps']))
 def test_convergence(self):
  c=compile_081('(krama (darśaya (yoga 0 0)))')
  self.assertEqual(len(c['steps']),1)
 def test_certificate(self):
  c=certify_081(SRC);self.assertTrue(verify_081(SRC,c))
  c['compiled']['steps'][0]['after']=['int',100];self.assertFalse(verify_081(SRC,c))
 def test_source_binding(self): self.assertFalse(verify_081(SRC+' ',certify_081(SRC)))
 def test_unknown_rule(self):
  with self.assertRaises(SclError):compile_081(SRC,{'rules':['fake']})
 def test_no_arbitrary_transform(self):
  with self.assertRaises(SclError):compile_081(SRC,{'rules':['mul-zero-left']})
 def test_invalid_visibility(self):
  with self.assertRaises(SclError):compile_081(SRC,{'visibility':{'add-zero-left':'future'}})
 def test_reject_duplicate(self):
  with self.assertRaises(SclError):compile_081(SRC,{'rules':['add-zero-left','add-zero-left']})
 def test_strict_errors(self):
  bad='(krama (darśaya (yoga 0 (bhāga 1 0))))'
  with self.assertRaises(SclError):execute_081(bad)
 def test_legacy_ir_unchanged(self):
  from core080 import compile_program
  self.assertEqual(compile_program(SRC)['version'],'0.8.0')
if __name__=='__main__':unittest.main()

class TestDifferential081(unittest.TestCase):
 def test_bounded_exhaustive_arithmetic(self):
  from core080 import execute
  for a in range(-5,6):
   for b in range(-5,6):
    for op in ('yoga','vyavakalana','guṇana'):
     for left,right in ((a,b),(0,a),(a,0),(1,b),(a,1)):
      s=f'(krama (darśaya ({op} {left} {right})))'
      self.assertEqual(execute_081(s),execute(s))
 def test_if_lazy_failures(self):
  from core080 import execute
  for flag in ('satya','asatya'):
   s=f'(krama (darśaya (yadi {flag} (yoga 9 0) (guṇana 2 1))))'
   self.assertEqual(execute_081(s),execute(s))
 def test_exceptions_requiring_active_winner(self):
  s='(krama (darśaya (yoga 0 0)))'
  cfg={'exceptions':{'add-zero-left':['add-zero-right'],'add-zero-right':['add-zero-left']}}
  with self.assertRaises(SclError):compile_081(s,cfg)
 def test_certified_custom_config(self):
  s='(krama (darśaya (yoga 0 4)))'
  cfg={'rules':['add-zero-left'],'inherited':{'phases':['initial','simplified']}}
  self.assertTrue(verify_081(s,certify_081(s,cfg)))
