import unittest
from scl import (SCLError, run, compile_source, expression_effects,
                 grammatical_evidence, validate_contextual_karaka,
                 rule_confluence_report)

class FormalTests(unittest.TestCase):
    def output(self, src, policy='formal'):
        rows=[]; run(src, output=lambda *a:rows.append(' '.join(map(str,a))),rewrite_policy=policy)
        return rows
    def test_ground_equality(self):
        src='niyama n prādhānya 2: x+0=>x; darśaya(3+0);'
        self.assertEqual(self.output(src),['3'])
        self.assertEqual(compile_source(src,rewrite_policy='formal')['rewrite_count'],1)
    def test_invalid_rewrite_rejected(self):
        src='niyama n prādhānya 2: x+0=>7; darśaya(3+0);'
        self.assertEqual(self.output(src),['3'])
        self.assertEqual(compile_source(src,rewrite_policy='formal')['rewrite_count'],0)
    def test_division_not_erased(self):
        src='niyama n prādhānya 2: x*0=>0; darśaya((1/0)*0);'
        with self.assertRaises(SCLError): self.output(src)
    def test_io_effect(self):
        node=('call',('name','darśaya'),[('literal',1)],{})
        self.assertIn('io',expression_effects(node))
    def test_read_effect(self):
        self.assertIn('read',expression_effects(('name','a')))
    def test_effect_report(self):
        ir=compile_source('darśaya(2);',rewrite_policy='formal')
        self.assertIn('io',ir['formal']['effects_before'][0]['effects'])
    def test_case_not_role(self):
        evidence=grammatical_evidence('rāmeṇa')
        self.assertEqual(evidence['vibhakti'],'tṛtīyā')
        self.assertIsNone(evidence['semantic_role'])
        self.assertTrue(validate_contextual_karaka(evidence,'karaṇa'))
        self.assertTrue(validate_contextual_karaka(evidence,'kartā'))
    def test_case_mismatch(self):
        with self.assertRaisesRegex(SCLError,'Grammatical role mismatch'):
            validate_contextual_karaka(grammatical_evidence('rāmam'),'karaṇa')
    def test_confluence_not_overclaimed(self):
        rules=[('rule','a',1,('binary','+',('name','x'),('literal',0)),('name','x'))]
        self.assertFalse(rule_confluence_report(rules)['globally_certified'])
        self.assertTrue(rule_confluence_report([])['globally_certified'])
    def test_ir_schema_stable(self):
        ir=compile_source('darśaya(1);')
        self.assertEqual(ir['ir_schema'],{'major':0,'minor':4,'patch':1})
        self.assertEqual(ir['formal']['analysis_schema'],'SCL-Formal/0.4.2')
    def test_prior_mode_still_works(self):
        self.assertEqual(self.output('darśaya(8+1);','legacy'),['9'])
    def test_variable_rewrite_not_certified(self):
        src='niyama n prādhānya 2: x*0=>0; mūlyam x=8; darśaya(x*0);'
        self.assertEqual(compile_source(src,rewrite_policy='formal')['rewrite_count'],0)

if __name__=='__main__':unittest.main()

class TypedJudgments(unittest.TestCase):
    def test_integer_judgment(self):
        from scl import StaticChecker, typed_expression_judgment
        j=typed_expression_judgment(StaticChecker(),('binary','+',('literal',2),('literal',3)))
        self.assertEqual(j['type'],'saṅkhyā')
        self.assertIn('raise',j['effects'])
    def test_bad_type_rejected(self):
        from scl import StaticChecker, typed_expression_judgment
        with self.assertRaises(SCLError):
            typed_expression_judgment(StaticChecker(),('binary','-',('literal','a'),('literal',2)))
