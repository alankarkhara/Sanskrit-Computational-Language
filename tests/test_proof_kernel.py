import unittest,random
from proof_kernel.numeric import Num,Bool,Unary,Binary,typeof,step,value,check_derivation,TypeErrorF0
from proof_kernel.rewrites import Var,Fun,Rule,certify,validate,successors,critical_pairs,check_path

x=Var('x')
f=lambda a: Fun('f',(a,))
g=lambda a: Fun('g',(a,))

class ProofTests(unittest.TestCase):
    def test_numeric_primitives(self):
        cases=[Binary('+',Num(5),Binary('*',Num(2),Num(3))),
               Binary('<',Num(5),Num(6)),Unary('not',Bool(False)),
               Binary('and',Bool(True),Bool(False))]
        for case in cases:self.assertIn(check_derivation(case)['type'],('Int','Bool'))
    def test_types_reject(self):
        with self.assertRaises(TypeErrorF0):typeof(Binary('+',Bool(True),Num(1)))
    def test_random_numeric_derivations(self):
        rng=random.Random(20261014)
        def gen(depth):
            if depth==0:return Num(rng.randint(-30,30))
            return Binary(rng.choice(['+','-','*']),gen(depth-1),gen(depth-1))
        for _ in range(250):check_derivation(gen(rng.randint(0,5)))
    def test_nontrivial_joinable_overlap(self):
        rules=[Rule('outer',f(g(x)),g(x)),Rule('collapse',g(g(x)),g(x))]
        c=certify(rules)
        self.assertTrue(c['termination_certified'])
        self.assertTrue(c['confluence_certified'])
        self.assertTrue(c['critical_pairs'])
        self.assertTrue(all(check_path(rec['left_path'],rules) for rec in c['critical_pairs']))
    def test_nonconfluent(self):
        a=Fun('a');b=Fun('b');c=Fun('c')
        rules=[Rule('one',f(g(x)),a),Rule('two',f(g(x)),b)]
        cert=certify(rules)
        self.assertFalse(cert['confluence_certified'])
    def test_reject_unsafe_termination(self):
        with self.assertRaises(ValueError):validate([Rule('grow',f(x),f(g(x)))])
        with self.assertRaises(ValueError):validate([Rule('dup',f(x),Fun('pair',(x,x)))])
        with self.assertRaises(ValueError):validate([Rule('nonlinear',Fun('pair',(x,x)),x)])
    def test_disjoint(self):
        c=certify([Rule('one',f(x),x),Rule('two',g(x),x)])
        self.assertTrue(c['confluence_certified'])

if __name__=='__main__':unittest.main()
