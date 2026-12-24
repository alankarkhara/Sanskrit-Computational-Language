"""Unified gateway controls; developer-designed, not independent accuracy tests."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from rc5 import runtime as old
from rc6 import runtime as new
from rc6.test_cert48 import EN_DOC
from rc5.test_integrated import packet as legacy_packet

def packet(source, context=None):
    return dict(language='english', source=source, context=context or {})

class Cert94(unittest.TestCase):
    def test_inherited_api_identity(self):
        for name in old.__all__:
            self.assertIs(getattr(old,name),getattr(new,name))
    def test_native_full_no_callback(self):
        p=legacy_packet('Have Rama read book at 2027-01-02T10:00:00Z.')
        r=new.interpret_unified_prose(p,lambda *a:self.fail('unexpected call'))
        self.assertEqual(r['report']['rc5_report'],old.analyze_prose(p))
        self.assertEqual(r['report']['route'],'legacy_full_scl')
        self.assertFalse(r['backend_called'])
        self.assertFalse(r['report']['execution_eligible'])
    def test_new_bounded_whole_source(self):
        for s in ('Maya reads the packet.','Maya asks Jon to read the packet.'):
            p=packet(s); r=new.interpret_unified_prose(p,lambda *a:self.fail('unexpected call'),**EN_DOC)
            self.assertEqual(r['report']['route'],'rc6_bounded_review')
            self.assertTrue(r['report']['wire'])
            self.assertIsNotNone(new.verify_document_v2(r['report']['wire'],p,**EN_DOC))
            for k in ('authorized','executed','execution_eligible'):
                self.assertFalse(r['report'][k])
    def test_exact_fallback_transport(self):
        for p in [packet('  Unrestricted thought—नमस्ते 🌱\n\n  '),packet(''),packet('x'*16385),
                  packet('Maya asks Jon to read the packet.',{'unknown':True}),
                  legacy_packet('Have Rama read book at 2027-01-02T10:00:00Z. Discuss art.')]:
            a=[];b=[];before=deepcopy(p)
            x=old.interpret_prose(p,lambda *args:a.append(args) or 'ok')
            y=new.interpret_unified_prose(p,lambda *args:b.append(args) or 'ok',**EN_DOC)
            self.assertEqual(p,before)
            self.assertEqual(a,b);self.assertEqual(b[0][0],p['source'])
            self.assertEqual(x['report'],y['report']['rc5_report'])
            self.assertEqual(x['advisory'],y['advisory'])
            self.assertIsNone(y['report']['wire'])
    def test_conflicting_meaning_not_promoted(self):
        p=packet('Maya says that Jon reads the packet.')
        r=new.interpret_unified_prose(p,lambda *a:'advisory',**EN_DOC)
        self.assertTrue(r['backend_called'])
        self.assertIsNone(r['report']['wire'])
        self.assertTrue(r['report']['document_review']['construction_review']['candidates'])
    def test_failed_verification_fallback(self):
        with patch('rc6.unified_prose.verify_document_v2',return_value=None):
            r=new.interpret_unified_prose(packet('Maya reads the packet.'),lambda *a:'ok',**EN_DOC)
        self.assertTrue(r['backend_called']);self.assertIsNone(r['report']['wire'])
        self.assertEqual(r['report']['review_status'],'wire_replay_failed')
    def test_optional_analyzer_failure(self):
        p=packet('Unrestricted prose.')
        with patch('rc6.unified_prose.compile_document_v2',side_effect=ValueError('rejected')):
            r=new.interpret_unified_prose(p,lambda *a:a)
        self.assertTrue(r['backend_called'])
        self.assertEqual(r['advisory'][0],p['source'])
        self.assertEqual(r['report']['review_status'],'rc6_review_unavailable')
    def test_backend_failure(self):
        def fail(*a):raise RuntimeError('offline')
        r=new.interpret_unified_prose(packet('Unrestricted prose.'),fail)
        self.assertTrue(r['backend_called'])
        self.assertEqual(r['advisory_status'],'unavailable')
        self.assertFalse(r['report']['authorized'])
