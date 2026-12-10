import unittest
from copy import deepcopy
from rc5.e246_cases import dialogue_cases
from rc5.e24_benchmark import (KEY,PUB,args,choose,establish,build_dialogue_inputs,
    build_selection_inputs,run as run24,paragraph_projection,expected_paragraph)
from rc5.e24_dialogue import start,replay,advance,head,selection_handoff
from rc5.e25_ablation import run as run25
from rc5.e26_pipeline import (manifest,compute_body,prepare,choices,prompt,make_row,run,verify_results,verify_wire,ARMS,canonical,strict_json)

class E246Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dialog=run24();cls.cases=manifest()

    def test_dialogue_mutations_and_selection(self):
        self.assertEqual(len(self.dialog['rows']),88)
        self.assertTrue(all(r['correct'] and not r['report']['authorized'] and not r['report']['executed'] for r in self.dialog['rows']))
        self.assertTrue(all(r['correct'] and r['candidate_counts']==[4,2,1] for r in self.dialog['establishment']))

    def test_pending_reply_evidence_binding(self):
        c=dialogue_cases()[0];env=start(c['source'],c['run_id'],'v1',KEY);a=head(env)
        r=replay(env,PUB,a,**args(c));reply=choose(r,c['author_answers'][0]);snap=deepcopy(c['snapshot'])
        snap['review_context']['deadline_scope.deadline1']=['step1','step2']
        new=replay(env,PUB,a,**args(c,'v2',snap))
        self.assertEqual(r['dialogue']['question']['id'],new['dialogue']['question']['id'])
        self.assertNotEqual(r['challenge_id'],new['challenge_id'])
        with self.assertRaises(ValueError):advance(env,PUB,a,**args(c,'v2',snap),reply=reply,key=KEY)
        # Unrelated display changes do not invalidate the pending challenge.
        snap=deepcopy(c['snapshot']);snap['display']['theme']='dark'
        self.assertEqual(r['challenge_id'],replay(env,PUB,a,**args(c,'v2',snap))['challenge_id'])
        advance(env,PUB,a,**args(c,'v2',snap),reply=reply,key=KEY)

    def test_reanswer_preserves_valid_prefix(self):
        c=dialogue_cases()[0];est=establish(c);inp=build_dialogue_inputs(c,est,'trigger_changed')
        r=replay(**inp);self.assertEqual((r['status'],r['valid_prefix']),('reask',1))
        # A new explicitly confirmed value, not a model-selected option.
        reply=choose(r,['step1']);new=advance(**inp,reply=reply,key=KEY)
        self.assertEqual(new['body']['records'][0],inp['envelope']['body']['records'][0])
        self.assertEqual(new['body']['previous_head'],inp['trusted_head'])
        cur=dict(inp,envelope=new,trusted_head=head(new));final=replay(**cur)
        self.assertEqual((final['status'],final['valid_prefix']),('confirm_interpretation',2))
        self.assertEqual(paragraph_projection(final)['trigger'],['step1'])
        self.assertEqual(replay(**dict(cur,envelope=inp['envelope']))['status'],'hold')

    def test_missing_evidence_blocks_answer(self):
        c=dialogue_cases()[0];est=establish(c);inp=build_dialogue_inputs(c,est,'version_missing')
        self.assertEqual(replay(**inp)['status'],'hold')
        with self.assertRaises(ValueError):advance(**inp,reply=est['replies'][0],key=KEY)

    def test_signature_not_just_digest(self):
        c=dialogue_cases()[0];est=establish(c);inp=build_dialogue_inputs(c,est,'tampered_answer')
        inp['trusted_head']=head(inp['envelope']) # attacker cannot produce trusted signature
        self.assertEqual(replay(**inp)['status'],'hold')

    def test_selection_missing_review_and_reorder(self):
        for mutation,status in [('suffix_reordered','reuse'),('selected_reordered','reask'),('missing_review_record','hold'),('selected_version_missing','hold')]:
            with self.subTest(mutation=mutation):self.assertEqual(selection_handoff(**build_selection_inputs(mutation))['status'],status)

    def test_ablation(self):
        r=run25(self.dialog)['totals']
        self.assertEqual((r['clause']['initial_candidates'],r['clause']['final_candidates'],r['clause']['with_agreement_correct']),(16,7,8))
        self.assertEqual(r['dependencies']['selective_premises']['exact'],48)
        self.assertEqual(r['dependencies']['wording_only']['stale_reuse'],36)
        self.assertEqual(r['dependencies']['full_snapshot']['unnecessary_invalidation'],8)
        self.assertEqual(r['quantity']['three_valued_correct'],5)

    def test_no_gold_in_protected_record_or_prompt(self):
        for e in [self.cases[0],self.cases[140],self.cases[168],self.cases[-1]]:
            wrong=deepcopy(e);wrong['case']['expected']={'fabricated':'gold'};wrong['case']['expected_paragraph']={'fabricated':'gold'}
            self.assertEqual(compute_body(e),compute_body(wrong))
            self.assertEqual(choices(e),choices(wrong))
            self.assertEqual(prompt(e,compute_body(e)['decision']),prompt(wrong,compute_body(wrong)['decision']))

    def test_morphology_and_explicit_fallback(self):
        for e in (self.cases[0],self.cases[140]):
            p,_=prepare(e,ARMS[0]);q,_=prepare(e,ARMS[1]);self.assertEqual(p['protected_body'],q['protected_body']);self.assertEqual(p['messages'],q['messages'])
        ambiguous,_=prepare(self.cases[140],ARMS[0]);payload=strict_json(ambiguous['wire'])['record']['body']['analysis']['candidates']
        self.assertEqual(len(payload),2);self.assertTrue(all(x.startswith('X5|') for x in payload))

    def test_tampered_or_stale_wire_rejected(self):
        e=self.cases[0];p,_=prepare(e,ARMS[0]);w=strict_json(p['wire']);w['record']['body']['decision']['status']='hold'
        with self.assertRaises(ValueError):verify_wire(canonical(w),ARMS[0],e)
        with self.assertRaises(ValueError):verify_wire(p['wire'],ARMS[0],self.cases[1])

    def test_model_conflict_diagnostic_only(self):
        e=self.cases[0];expected=canonical(e['case']['expected'])
        def wrong(msg,allowed):return dict(text=next(x for x in allowed if x!=expected),usage=dict(prompt_tokens=3,completion_tokens=2,total_tokens=5))
        row=make_row(e,ARMS[0],wrong);self.assertTrue(row['protected_correct']);self.assertEqual(row['model_outcome'],'wrong_proposal');self.assertFalse(row['model_matches_protected'])

    def test_model_errors_are_distinguished(self):
        e=self.cases[0]
        bad=make_row(e,ARMS[0],lambda m,a:dict(text='{}',usage=dict(prompt_tokens=2,completion_tokens=1,total_tokens=3)))
        self.assertEqual(bad['model_outcome'],'output_representation_failure');self.assertTrue(bad['protected_correct'])
        def crash(m,a):raise RuntimeError('fixture failure')
        failed=make_row(e,ARMS[0],crash);self.assertEqual(failed['model_outcome'],'inference_error');self.assertTrue(failed['protected_correct'])

    def test_replay_and_missing_model_attempt(self):
        cases=[self.cases[0],self.cases[168]]
        def fixture(m,a):return dict(text=a[0],usage=dict(prompt_tokens=3,completion_tokens=2,total_tokens=5))
        r=run(cases,fixture,'fixture');self.assertEqual(verify_results(r,cases)['matched_control_pairs'],2)
        altered=deepcopy(r);altered['rows'][0]['wire_bytes']+=1
        with self.assertRaises(ValueError):verify_results(altered,cases)
        local=run(cases);local['mode']='fixture'
        with self.assertRaises(ValueError):verify_results(local,cases)
