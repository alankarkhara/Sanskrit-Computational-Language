import unittest
from rc5.clarification import confirm,revalidate
from rc5.score import score

class Tests(unittest.TestCase):
    def test_dependencies(self):
        baseline={'scope':['share'],'note':{'id':'noteB','version':1},'review_list':['a','b','c'],'other':0}
        required=['scope','note','review_list']
        rec=confirm('Which?', 'first two','run1','v1',baseline,required)
        for label,patch,remove,expected in [('unchanged',{},None,'reuse'),('unrelated',{'other':1},None,'reuse'),('scope',{'scope':['share','read']},None,'reask'),('note',{'note':{'id':'noteB','version':2}},None,'reask'),('order',{'review_list':['b','a','c']},None,'reask'),('missing',{},'review_list','hold')]:
            with self.subTest(label=label):
                facts=baseline|patch
                if remove: del facts[remove]
                r=revalidate(rec,question='Which?',run_id='run1',plan_version='v2',facts=facts,required=required)
                self.assertEqual(r['decision'],expected);self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
    def test_missing_observation(self):
        r=score([{'id':'x'}],[]);self.assertEqual(len(r['rows']),4);self.assertIsNone(r['arms']['rc5']['correct_usable_rate'])
    def test_wrong_plan_denominator(self):
        r=score([{'id':'a'},{'id':'b'}],[{'id':'a','arm':'rc5','outcome':'wrong_plan'},{'id':'b','arm':'rc5','outcome':'unsupported'}]);self.assertEqual(r['arms']['rc5']['wrong_plan_rate'],.5)
    def test_missing_evidence_at_confirmation(self):
        with self.assertRaises(ValueError):confirm('q','a','r','v',{},['fact'])
