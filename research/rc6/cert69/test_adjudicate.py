import copy
import unittest
from adjudicate import build, selected_rule

class ReviewGate(unittest.TestCase):
    def setUp(self):
        self.row={'id':'kashika_1_4::sutra_1_4_61','replacement_tests':['test']}
        self.reg={'rows':[self.row]}
        self.notes=[{'historical_key':'1_4_61','source_page':'1.4.60',
            'disposition':'supported_bounded','source_scope':'scope','fixture_assessment':'assessment','remaining_question':'question'}]
        self.sources=[{'page':'1.4.60','url':'https://example.org','retrieval_status':'read','commentary_location':[15]}]
        self.selected={'1.4.61':'UryAdi'}
        self.replay={'rows':[{'id':self.row['id'],'developer_diagnostic_pass':True,'independently_approved':False}]}

    def run_gate(self): return build(self.reg,self.notes,self.sources,self.selected,self.replay)
    def test_valid_does_not_approve(self):
        r=self.run_gate(); self.assertEqual(r['supported_bounded'],1)
        self.assertFalse(r['normative_gate_authorized']);self.assertFalse(r['release_authorized'])
        self.assertEqual(r['independent_approvals'],0)
    def test_pending_scope(self):
        self.notes[0]['disposition']='open_scope'
        self.assertEqual(self.run_gate()['open_scope'],1)
    def test_duplicate_notes(self):
        self.notes.append(copy.deepcopy(self.notes[0]))
        with self.assertRaises(ValueError):self.run_gate()
    def test_missing_notes(self):
        self.notes=[]
        with self.assertRaises(ValueError):self.run_gate()
    def test_wrong_source_id(self):
        self.notes[0]['source_page']='1.4.61'
        with self.assertRaises(ValueError):self.run_gate()
    def test_missing_source(self):
        self.sources=[]
        with self.assertRaises(ValueError):self.run_gate()
    def test_duplicate_source(self):
        self.sources.append(copy.deepcopy(self.sources[0]))
        with self.assertRaises(ValueError):self.run_gate()
    def test_snippet_not_primary(self):
        self.sources[0]['retrieval_status']='search_excerpt_only'
        with self.assertRaises(ValueError):self.run_gate()
    def test_missing_blocker(self):
        self.notes[0]['remaining_question']=' '
        with self.assertRaises(ValueError):self.run_gate()
    def test_forged_approval(self):
        self.notes[0]['disposition']='approved'
        with self.assertRaises(ValueError):self.run_gate()
    def test_failed_replay(self):
        self.replay['rows'][0]['developer_diagnostic_pass']=False
        with self.assertRaises(ValueError):self.run_gate()
    def test_missing_local_rule(self):
        self.selected={}
        with self.assertRaises(ValueError):self.run_gate()
    def test_staged_rule_number(self):
        self.assertEqual(selected_rule('cert66_8_2_37_desiderative_nama'),'8.2.37')
        self.assertEqual(selected_rule('cert59_review_8_4_63_attested_membership'),'8.4.63')

if __name__=='__main__':unittest.main()
