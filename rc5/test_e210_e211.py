"""Focused additive regressions for the E2.7b / E2.10 / E2.11 profiles."""
import json
import unittest
from copy import deepcopy
from rc5.canonical import canonical
from rc5.clarification import digest
from rc5.e24_benchmark import KEY,PUB,OTHER_PUB
from rc5.e210_morphology import compile_generated,pack_report,unpack_report
from rc5.e210_minimal import discover,establish,handoff,SCOPE
from rc5.e210_benchmark import run as oracle_run, OR, AND, NEST, fact
from rc5.e211_wire import FORMATS,encode_record,decode_record,verify_wire
from rc5.e211_pipeline import run,verify_results
from rc5.e26_pipeline import manifest,compute_body,seal,choices


class GeneratedMorphologyTests(unittest.TestCase):
    def test_generated_vocative_number(self):
        for form,number in [('deva','ekavacana'),('devau','dvivacana'),('devāḥ','bahuvacana')]:
            r=compile_generated(form+', rāmaḥ pustakam paṭhati')
            self.assertEqual(r['status'],'single')
            self.assertEqual(r['candidates'][0]['address']['number'],number)
            self.assertEqual(r['candidates'][0]['base']['roles']['kartā']['lemma'],'rāma')

    def test_syncretism_preserved(self):
        r=compile_generated('sīte, rāmaḥ pustakam paṭhati')
        self.assertEqual(r['status'],'ambiguous')
        self.assertEqual({c['address']['number'] for c in r['candidates']},{'ekavacana','dvivacana'})
        r=compile_generated('rāmaḥ sītayā saha vane gacchati')
        self.assertEqual(r['status'],'ambiguous')
        self.assertEqual({tuple(sorted(c['base']['roles'])) for c in r['candidates']},{('adhikaraṇa','kartā'),('karma','kartā')})

    def test_interacting_modifier_and_participant(self):
        r=compile_generated('navayā sītayā saha rāmaḥ grāmam gacchati')
        self.assertEqual(r['status'],'single'); c=r['candidates'][0]
        self.assertEqual(c['modifier']['target'],'participant');self.assertEqual(c['participant']['lemma'],'sītā')
        r=compile_generated('navau devau, rāmau pustakam paṭhataḥ')
        self.assertEqual({c['modifier']['target'] for c in r['candidates']},{'address','role:kartā'})

    def test_ambiguous_source_recipe_not_single_candidate(self):
        w,r=pack_report('rāmaḥ sītayā saha vane gacchati')
        self.assertEqual(unpack_report(w),r);self.assertEqual(len(r['candidates']),2)
        with self.assertRaises(ValueError):unpack_report(w+' ')
        with self.assertRaises(ValueError):pack_report('unknown rāmaḥ pustakam paṭhati')

    def test_incompatible_and_unsupported(self):
        self.assertEqual(compile_generated('navā devaḥ pustakam ānayati')['status'],'hold')
        self.assertEqual(compile_generated('deva, bāla, rāmaḥ pustakam paṭhati')['status'],'unsupported')


class MinimalWitnessTests(unittest.TestCase):
    def establish(self,tree,old,answer=True):
        return establish('Q',answer,'run','v1',tree,{'facts':old},KEY,confirmation_scope=SCOPE)
    def receive(self,e,tree,new,**kw):
        return handoff(e,kw.get('pub',PUB),kw.get('anchor',digest(e)),kw.get('question','Q'),kw.get('run','run'),'v2',tree,{'facts':new})

    def test_all_inclusion_minimal_sets_not_only_smallest(self):
        d=discover(NEST,{'facts':dict(a=True,b=True,c=True)})
        self.assertEqual(d['witnesses'],[{'facts:a':True},{'facts:b':True,'facts:c':True}])
        self.assertEqual(d['minimum_cardinality'],1)

    def test_preserves_old_proof_and_does_not_silently_switch(self):
        e=self.establish(OR,dict(a=True,b=False))
        self.assertEqual(self.receive(e,OR,dict(a=True,b=None))['decision'],'reuse')
        self.assertEqual(self.receive(e,OR,dict(a=False,b=True))['decision'],'reask')
        self.assertEqual(self.receive(e,OR,dict(b=True))['decision'],'hold')
        self.assertEqual(self.receive(e,OR,dict(a=True,b=True,display=False))['decision'],'reuse')
        e=self.establish(OR,dict(a=True,b=True))
        self.assertEqual(self.receive(e,OR,dict(b=True))['decision'],'reuse')

    def test_truth_only_policy_explicit_and_bounded(self):
        with self.assertRaises(ValueError):establish('Q',True,'run','1',OR,{'facts':{'a':True}},KEY,confirmation_scope='generic')
        with self.assertRaises(ValueError):self.establish(OR,dict(a=None,b=False))
        with self.assertRaises(ValueError):self.establish(OR,dict(a=True),answer=1)
        with self.assertRaises(ValueError):discover({'all':[fact(str(i)) for i in range(11)]},{'facts':{str(i):True for i in range(11)}})
        self.assertIsNone(discover({'any':[fact('a'),fact('a',False)]},{'facts':{}})['truth'])

    def test_integrity_and_context(self):
        e=self.establish(OR,dict(a=True,b=False));new=dict(a=True,b=False)
        self.assertEqual(self.receive(e,OR,new,pub=OTHER_PUB)['decision'],'hold')
        self.assertEqual(self.receive(e,OR,new,anchor='0'*64)['decision'],'hold')
        self.assertEqual(self.receive(e,OR,new,run='other')['decision'],'hold')
        self.assertEqual(self.receive(e,AND,new)['decision'],'reask')
        bad=deepcopy(e);bad['body']['witnesses']=[]
        self.assertEqual(self.receive(bad,OR,new)['decision'],'hold')
        self.assertIs(self.receive(e,OR,new)['authorized'],False)

    def test_authored_and_independent_boolean_oracles(self):
        r=oracle_run();self.assertEqual(r['checks'],167);self.assertEqual(r['passed'],167)
        self.assertEqual(r['conservative_comparison']['minimal_stale_reuse'],0)


class IntegratedWireTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cases=manifest()
        cls.clause=next(e for e in cases if e['case'].get('group')=='clause')
        cls.workflow=next(e for e in cases if e['case'].get('group')=='workflow')
        cls.dialogue=next(e for e in cases if e['kind']=='dialogue' and e['case']['expected']['status']=='confirm_interpretation')
        cls.fallback=next(e for e in cases if e['case']['id']=='E26-N001')

    def test_exact_signed_transport_three_formats(self):
        for entry in (self.clause,self.workflow,self.dialogue,self.fallback):
            body=compute_body(entry);record=seal(body)
            for fmt in FORMATS:
                with self.subTest(case=entry['case']['id'],fmt=fmt):
                    w=encode_record(record,fmt)
                    self.assertEqual(canonical(verify_wire(w,fmt,entry)),canonical(body))

    def test_wrong_context_wrong_profile_and_tamper_rejected(self):
        b=compute_body(self.workflow);rec=seal(b)
        for fmt in FORMATS:
            w=encode_record(rec,fmt);bad=deepcopy(b);bad['context_digest']='0'*64
            with self.assertRaises(ValueError):decode_record(w,fmt,bad)
            with self.assertRaises(ValueError):decode_record(w+' ',fmt,b)
            wrong=next(f for f in FORMATS if f!=fmt)
            with self.assertRaises(ValueError):decode_record(w,wrong,b)
            altered=json.loads(w);altered['record']['body']['decision']['remaining']=999
            with self.assertRaises(ValueError):decode_record(canonical(altered),fmt,b)
            auth=deepcopy(b);auth['authorized']=True
            with self.assertRaises(ValueError):decode_record(encode_record(seal(auth),fmt),fmt,auth)

    def test_compact_control_can_reuse_same_morphology(self):
        b=compute_body(self.clause);r=seal(b)
        n=encode_record(r,'native');j=encode_record(r,'compact_json')
        self.assertEqual(len(n.encode()),len(j.encode()))
        # Strong compact JSON fallback is allowed to beat the native codec.
        b=compute_body(self.fallback);r=seal(b)
        self.assertLess(len(encode_record(r,'compact_json').encode()),len(encode_record(r,'native').encode()))

    def test_model_proposal_cannot_overwrite_and_replay(self):
        entry=self.workflow;d=compute_body(entry)['decision'];domain=choices(entry)
        wrong=next(a for a in domain if a!=canonical(d))
        def fixture(msg,allowed):return {'text':wrong,'usage':{'prompt_tokens':1,'completion_tokens':1,'total_tokens':2}}
        r=run([entry],fixture,'fixture');v=verify_results(r,[entry])
        self.assertEqual(v['verified_rows'],3);self.assertEqual(v['matched_control_groups'],1)
        self.assertEqual(v['actual_model_attempts'],0)
        self.assertTrue(all(x['protected_correct'] and not x['model_correct'] for x in r['rows']))
        bad=deepcopy(r);bad['rows'][0]['wire_bytes']+=1
        with self.assertRaises(ValueError):verify_results(bad,[entry])

    def test_local_mode_does_not_invent_inference(self):
        r=run([self.clause]);v=verify_results(r,[self.clause]);self.assertEqual(v['actual_model_attempts'],0)
        self.assertTrue(all(x['model_correct'] is None and not x['model_attempted'] for x in r['rows']))

if __name__=='__main__':unittest.main()
