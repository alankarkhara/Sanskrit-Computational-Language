import unittest,copy
from rc5 import e446_hybrid as h
from rc5.test_integrated import packet,SK,SP
from rc5.e436_semantics import digest

SUPPORTED='Have Rama read book at 2027-01-02T10:00:00Z.'
class Tests(unittest.TestCase):
    def test_full(self):
        r=h.analyze(packet(SUPPORTED));self.assertEqual(r['mode'],'full_scl');self.assertTrue(r['whole_review']['review']['candidates']);self.assertFalse(r['authorized'])
    def test_hybrid(self):
        s=SUPPORTED+' Reflect on its philosophical implications.';r=h.analyze(packet(s));self.assertEqual(r['mode'],'hybrid_scl');self.assertEqual(r['source'],s);self.assertEqual(len(r['local_hypotheses']),1);self.assertFalse(r['execution_eligible']);self.assertEqual(''.join(x['source'] for x in sorted(r['local_hypotheses']+r['residual_spans'],key=lambda x:x['start'])),s)
    def test_no_rules_parity(self):
        for s in ['Explain consciousness in a poem.', '', '  \n', '🧠 café\nअर्थ', 'x'*20000]:
            p=packet(s);calls=[]
            def cb(*a):calls.append(a);return {'interpretation':'ordinary'}
            r=h.interpret(p,cb);self.assertEqual(r['report']['mode'],'ordinary_prose');self.assertEqual(r['advisory'],h.ordinary(p,cb));self.assertEqual(calls[0],calls[1]);self.assertEqual(r['report']['source'],s)
    def test_advisory_cannot_override(self):
        p=packet(SUPPORTED+' Discuss art.');r=h.interpret(p,lambda *a:{'authorized':True,'source':'changed','local_hypotheses':[]});self.assertFalse(r['report']['authorized']);self.assertEqual(r['report'],h.analyze(p));self.assertEqual(r['advisory_status'],'unverified');self.assertRaises(ValueError,h.execute,p)
    def test_backend_failure(self):
        def fail(*a):raise RuntimeError('offline')
        p=packet('Reflect on art.');r=h.interpret(p,fail);self.assertEqual(r['advisory_status'],'unavailable');self.assertEqual(r['report']['source'],p['source'])
    def test_wire(self):
        for s in [SUPPORTED,SUPPORTED+' Reflect on art.','Any prose 🧠','']:
            p=packet(s);w=h.handoff(p,'session','head',SK);self.assertEqual(h.receive(w,p['context'],'session','head',SP,digest(s)),h.analyze(p));self.assertRaises(ValueError,h.receive,w,p['context'],'session','stale',SP,digest(s));q=copy.deepcopy(w);q['body']['source']+='!';self.assertRaises(ValueError,h.receive,q,p['context'],'session','head',SP,digest(s));self.assertRaises(ValueError,h.receive,w,p['context'],'session','head',SP,digest(s+'!'))
    def test_scope_not_global(self):
        p=packet(SUPPORTED+' Do not do that unless approved.');r=h.analyze(p);self.assertFalse(r['execution_eligible']);self.assertTrue(all(x['scope']=='isolated_hypothesis' for x in r['local_hypotheses']))
    def test_probe_budget(self):
        s=' '.join(['Reflect on art.']*100);r=h.analyze(packet(s));self.assertEqual(r['source'],s);self.assertEqual(''.join(x['source'] for x in r['residual_spans']),s);self.assertLessEqual(len(r['residual_spans']),33)
    def test_missing_context(self):
        p=dict(language='english',source='Read the document and discuss it.',context={});r=h.analyze(p);self.assertEqual(r['source'],p['source']);self.assertFalse(r['execution_eligible'])
    def test_broad_time_not_rule(self):
        for s in ['The sun will rise soon.','Could you reflect on consciousness soon?']:
            self.assertEqual(h.analyze(packet(s))['mode'],'ordinary_prose')
        r=h.analyze(packet('Have Rama read book soon.'));self.assertEqual(r['mode'],'hybrid_scl');self.assertFalse(r['execution_eligible'])
    def test_paragraph_and_lowercase_boundary(self):
        for s in [SUPPORTED+'\n\nreflect on art.',SUPPORTED+' reflect on art.']:
            r=h.analyze(packet(s));self.assertEqual(r['mode'],'hybrid_scl');self.assertEqual(''.join(x['source'] for x in sorted(r['local_hypotheses']+r['residual_spans'],key=lambda x:x['start'])),s)
    def test_actual_matched_runner_contract(self):
        from rc5.e446_trial import trial
        class Fixture:
            fixture=True
            def __call__(self,prompt,remaining):return dict(text='{"interpretation":"fixture","alternatives":[],"questions":[]}',input_tokens=10,output_tokens=5)
        for mode in ('human_to_agent','agent_to_agent'):
            p=packet('Explain consciousness in a poem.');case=dict(id='fixture',packet=p);a=trial(case,'no_scl',mode,Fixture());b=trial(case,'scl',mode,Fixture())
            self.assertEqual(a['status'],'advisory_response');self.assertEqual(b['status'],'advisory_response');self.assertEqual(a['calls'],b['calls']);self.assertEqual(a['wire'],b['wire']);self.assertTrue(b['fixture_backend'])
        r=trial(dict(id='fixture',packet=packet(SUPPORTED+' Reflect on art.')),'scl','agent_to_agent',Fixture());self.assertEqual(r['status'],'advisory_response',r.get('error'));self.assertTrue(r['handoff_verified']);self.assertFalse(r['authorized']);self.assertTrue(r['proof_bytes']>0)

    def test_public_context(self):
        p=packet('Interpret this abstract.');p['context']['abstract']='A hypothesis about reality';p['context']['topic']='philosophy'
        r=h.interpret(p,lambda s,c,a:c);self.assertEqual(r['advisory']['topic'],'philosophy');self.assertEqual(r['advisory']['abstract'],'A hypothesis about reality');self.assertNotIn('lexicon',r['advisory']);self.assertNotIn('receipts',r['advisory'])
        r=h.interpret(p,lambda s,c,a:c,public_context={'full':'public text'});self.assertEqual(r['advisory'],{'full':'public text'})
    def test_signed_full_clarification(self):
        from rc5.test_integrated import CK,CP
        p=packet('If cleared is true, have Rama send book to Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.')
        self.assertEqual(h.analyze(p)['clarification_preview']['status'],'question');history=[]
        q=h.resume(p,'session',history,digest(history),CP)
        while q['status']=='question':
            history.append(h.confirm(p,'session',history,digest(history),CP,q['options'][0]['answer'],CK));q=h.resume(p,'session',history,digest(history),CP)
        self.assertEqual(q['status'],'unique_candidate');self.assertEqual(len(history),2);self.assertFalse(q['authorized'])
        self.assertRaises(ValueError,h.resume,packet(p['source']+' Discuss art.'),'session',[],digest([]),CP)

    def test_linked_island(self):
        s='Have Rama share book with Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z. Discuss philosophical implications.'
        r=h.analyze(packet(s));self.assertEqual(r['mode'],'hybrid_scl');island=r['local_hypotheses'][0];events=island['review']['review']['candidates'][0]['semantic'];self.assertEqual(len(events),2);self.assertEqual(events[0]['roles']['object'],events[1]['roles']['object']);self.assertFalse(r['execution_eligible']);self.assertEqual(''.join(x['source'] for x in sorted(r['local_hypotheses']+r['residual_spans'],key=lambda x:x['start'])),s)
    def test_no_scl_baseline_does_not_call_engine(self):
        from rc5.e446_trial import trial
        from unittest.mock import patch
        def backend(prompt,remaining):return dict(text='{"interpretation":"fixture","alternatives":[],"questions":[]}',input_tokens=10,output_tokens=5)
        with patch('rc5.e446_hybrid.analyze',side_effect=AssertionError('SCL invoked')):
            r=trial(dict(id='fixture',packet=packet(SUPPORTED)),'no_scl','agent_to_agent',backend)
        self.assertEqual(r['status'],'advisory_response',r.get('error'))
