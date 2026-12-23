"""Compatibility and lossless integration tests; developer-designed diagnostics."""
import copy, json, unittest, importlib.util
from pathlib import Path
from unittest.mock import patch
from rc5 import runtime as rc5
from rc6 import runtime as rc6
from rc6.alankar44 import PREFIX
from rc5.test_integrated import packet, CK, CP
from rc5.e436_semantics import digest
from rc5 import test_e445_gateway as gateway_tests
from rc5.test_e421_compute import fixture
from rc5.test_e428_operations import fixture as opfixture
from rc6.test_cert42 import CTX,A,B

CTX2=dict(session='s',snapshot='v',entities=CTX['entities'])
def plain(s):return dict(language='english',source=s,context={})
class Cert44(unittest.TestCase):
    def test_exports(self):
        for name in rc5.__all__:
            self.assertIn(name,rc6.__all__)
            self.assertIs(getattr(rc5,name),getattr(rc6,name))
    def test_legacy_composition(self):
        for s in ['Have Rama read book at 2027-01-02T10:00:00Z.',
          'Rama gives book to Sita. She reads it.',
          'Rama reads the new book.',
          'Did Rama read book at 2027-01-02T10:00:00Z?',
          'Have Rama share book with Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.']:
            p=packet(s);r=rc6.compile_document(p,**CTX2)
            self.assertEqual(r['status'],'compiled_bounded_review',s)
            self.assertEqual(r['route'],'legacy')
            self.assertEqual(r['legacy']['legacy_report'],rc5.analyze_prose(p))
            v=rc6.verify_legacy_document(r['wire'],p,session='s',snapshot='v')
            self.assertEqual(v['candidate'],r['legacy']['legacy_report']['whole_review']['review']['candidates'][0])
            self.assertIsNotNone(rc6.verify_document(r['wire'],p,**CTX2))
            self.assertFalse(r['authorized']);self.assertFalse(r['execution_eligible'])
    def test_extended(self):
        for s in [A+'.','Every person reads the packet.','Not ('+A+' and '+B+').']:
            p=plain(s);r=rc6.compile_document(p,**CTX2)
            self.assertEqual(r['route'],'extended',s)
            self.assertTrue(r['wire'].startswith('SCL-D1 '))
            self.assertIsNotNone(rc6.verify_document(r['wire'],p,**CTX2))
        self.assertIsNone(rc6.compile_document(plain('Every person reads some document.'),**CTX2)['wire'])
    def test_hybrid(self):
        p=packet('Have Rama read book at 2027-01-02T10:00:00Z. Discuss art.')
        r=rc6.compile_document(p,**CTX2)
        self.assertEqual(r['legacy']['legacy_report']['mode'],'hybrid_scl')
        self.assertIsNone(r['wire']);self.assertEqual(r['source'],p['source'])
        self.assertFalse(r['authorized'])
    def test_context(self):
        p=plain(A+'.');p['context']={'facts':{'unknown':True}}
        self.assertIsNone(rc6.compile_document(p,**CTX2)['wire'])
    def test_workflow(self):
        p=plain('Send the packet to Jon.')
        r=rc6.compile_document(p,**CTX2);self.assertIsNone(r['wire'])
        self.assertIn('workflow',r);self.assertFalse(r['execution_eligible'])
    def test_cross_profile(self):
        p=packet('Have Rama read book at 2027-01-02T10:00:00Z.')
        fake=dict(wire='SCL-D1 test',review=dict(sentences=[],candidates=[{}],questions=[]))
        with patch('rc6.alankar44.extended.compile_prose',return_value=fake):
            r=rc6.compile_document(p,**CTX2)
            self.assertIsNone(r['wire']);self.assertEqual(r['questions'][0]['kind'],'cross_profile')
            self.assertIsNotNone(r['legacy']['wire'])
    def test_native_operation(self):
        for x,s in [(fixture(),'Have Student calculate Computation task: divide 7 and 5.'),(opfixture('read'),'Have Sita read Letter now.')]:
            p=gateway_tests.Tests().packet(x,s);r=rc6.compile_legacy_document(p,session='s',snapshot='v')
            self.assertEqual(r['status'],'compiled_legacy_review',s)
            wire=rc6.verify_legacy_document(r['wire'],p,session='s',snapshot='v')
            self.assertIsNotNone(wire['native_input']);self.assertFalse(r['execution_eligible'])
    def test_missing_permission(self):
        p=gateway_tests.Tests().packet(fixture(),'Have Student calculate Computation task: add 1 and 2.')
        p['context']['receipts']={}
        self.assertIsNone(rc6.compile_legacy_document(p,session='s',snapshot='v')['wire'])
    def test_signed_dialogue(self):
        p=packet('If cleared is true, have Rama send book to Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.')
        h=[];q=rc6.resume_prose(p,'s',h,digest(h),CP)
        self.assertIsNone(rc6.compile_document(p,**CTX2)['wire'])
        while q['status']=='question':
            h.append(rc6.confirm_prose(p,'s',h,digest(h),CP,q['options'][0]['answer'],CK))
            q=rc6.resume_prose(p,'s',h,digest(h),CP)
        k=dict(session='s',snapshot='v',history=h,anchor=digest(h),controller_pub=CP)
        r=rc6.compile_document(p,**dict(CTX2,**k))
        self.assertEqual(r['route'],'legacy')
        self.assertEqual(rc6.verify_legacy_document(r['wire'],p,**k)['candidate'],q['candidate'])
        self.assertIsNone(rc6.verify_legacy_document(r['wire'],p,session='s',snapshot='v'))
        self.assertIsNone(rc6.verify_legacy_document(r['wire'],p,**dict(k,anchor=digest([]))))
        bad=copy.deepcopy(h);bad[0]['signature']='bad'
        self.assertIsNone(rc6.verify_legacy_document(r['wire'],p,**dict(k,history=bad)))
    def test_tamper(self):
        p=packet('Have Rama read book at 2027-01-02T10:00:00Z.')
        r=rc6.compile_document(p,**CTX2);w=r['wire']
        q=json.loads(w[len(PREFIX):]);q['purpose']='execute'
        self.assertIsNone(rc6.verify_document(PREFIX+json.dumps(q,sort_keys=True,separators=(',',':')),p,**CTX2))
        self.assertIsNone(rc6.verify_document(w+' ',p,**CTX2))
        self.assertIsNone(rc6.verify_document(w,p,**dict(CTX2,snapshot='new')))
        p['context']['facts']={'cleared':True};self.assertIsNone(rc6.verify_document(w,p,**CTX2))
    def test_arbitrary_unicode_lossless(self):
        for s in ('','🧠 café\nअर्थ','x'*20000,'Explain consciousness in a poem.'):
            p=plain(s);r=rc6.compile_document(p,**CTX2)
            self.assertEqual(r['source'],s);self.assertEqual(r['compatibility']['source'],s)
            self.assertIsNone(r['wire'])
    def test_registry(self):
        p=Path(__file__).resolve().parents[1]/'research/rc6/cert44/build_register.py'
        spec=importlib.util.spec_from_file_location('reg44',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        r=m.build();f=json.loads(p.with_name('ALANKAR_CONSOLIDATED_REGISTER.json').read_text())
        self.assertEqual(r,f)
        self.assertEqual(r['counts']['inherited_rows'],128)
        self.assertEqual(r['counts']['new_rc6_rows'],28)
        self.assertEqual(len(r['entries']),156)
        for x in m.read(m.OLD):self.assertEqual(r['aliases'][x['identifier']],[m.legacy_id(x['identifier'])])
        self.assertEqual(len(r['aliases']['INT-CLARIFY-01']),3)

if __name__=='__main__':unittest.main()
