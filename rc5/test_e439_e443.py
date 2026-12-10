import unittest,json,tempfile
from pathlib import Path
from copy import deepcopy
from itertools import permutations,product
from rc5.test_e420_productive import sample,KEY,PUB
from rc5.e439_comparator import solve
from rc5.e440_review import review,issue,verify
from rc5.e441_dialogue import plan,resume,confirm
from rc5.e436_semantics import digest,canonical
from rc5.e46_certificate import digest as edigest
from rc5.e442_runner import project,run,validate
from rc5.e442_lab import execute,adapter_digest
from rc5.e433_certification_intake import freeze,ARMS

class Tests(unittest.TestCase):
    def fixture(self,source):
        x=sample();x['source']=source;x['metadata']={};return x
    def test_historical_comparison(self):
        cases=json.loads(Path('rc5/e430_manifest.json').read_text())
        for case in cases:
            x=case['input'];self.assertEqual(solve(x),project(review(x)),case['id'])
    def test_extended_comparator(self):
        for n in (3,4,8,16,32):
            x=self.fixture('e1: rāmaḥ sītāyai pustakam dadāti.\n'+'\n'.join(f'e{i}: sā tat paṭhati.' for i in range(2,n+1)))
            self.assertEqual(solve(x),project(review(x)));self.assertEqual(len(solve(x)[0]),n)
        for words in permutations(['śiṣyaḥ','śubham','patram','racayati']):
            x=self.fixture('e1: '+' '.join(words)+'.\ne2: saḥ tat racayati.');self.assertEqual(solve(x),project(review(x)))
        for k,noun,verb,pron in [(1,'rāmaḥ','paṭhati','saḥ'),(2,'rāmau','paṭhataḥ','tau'),(3,'rāmāḥ','paṭhanti','te')]:
            x=self.fixture(f'e1: {noun} pustakam {verb}.\ne2: {pron} tat {verb}.')
            x['entities'] += [dict(x['entities'][0],id='additional'+str(i)) for i in range(3)]
            self.assertEqual(solve(x),project(review(x)));self.assertTrue(solve(x));self.assertTrue(all(len(c[0]['roles']['actor'])>=k for c in solve(x)))
    def test_temporal_date(self):
        x=self.fixture('e1: rāmaḥ sītāyai pustakam dadāti.\ne2: yadā e1 sampanna tadā sā tat paṭhati yāvat d.')
        x['deadlines']={'d':dict(precision='date',value='2026-11-01',zone='America/Vancouver',scope=['e2'])}; x['now']='2026-11-02T06:59:59+00:00'
        a,b=review(x)['candidates'][0]['events'];x['receipts']={edigest(a):{'completed':True},edigest(b):{'permission':True}}
        self.assertEqual(review(x)['candidates'][0]['reviews'][1]['disposition'],'review_ready');self.assertEqual(solve(x),project(review(x)))
        x['now']='2026-11-02T07:00:00+00:00';self.assertIn('deadline_expired',review(x)['candidates'][0]['reviews'][1]['blockers'])
        x['now']=None;self.assertIn('clock_unknown',review(x)['candidates'][0]['reviews'][1]['blockers'])
        x['deadlines']['d']['zone']=None;self.assertIn('calendar_zone_unknown',review(x)['candidates'][0]['reviews'][1]['blockers'])
        x['deadlines']['d']['scope']=['e1','e2'];r=review(x);self.assertEqual(len(r['candidates']),1);self.assertIn('deadline_scope_conflict',r['candidates'][0]['reviews'][1]['blockers'])
    def test_review_legacy_equivalence(self):
        from rc5.e420_productive import ProductiveGraph
        x=self.fixture('e1: rāmaḥ sītāyai pustakam dadāti.\ne2: sā tat paṭhitvā gacchati.')
        r=ProductiveGraph().evaluate(x);new=review(x)
        for c in new['candidates']:
            for q in c['reviews']:q.pop('temporal')
        self.assertEqual(new['candidates'],r['candidates'])
        rec=issue(x,'s','h',KEY);self.assertTrue(verify(rec,x,'s','h',PUB));self.assertFalse(verify(rec,x,'s','h2',PUB))
    def test_signed_dialogue(self):
        x=self.fixture('e1: rāmaḥ sītāyai pustakam dadāti.\ne2: tat paṭhati.')
        x['entities'].append(dict(x['entities'][2],version='2'));q=resume(x,'s',[],digest([]),PUB);self.assertEqual(q['questions'],2)
        histories=[[]];finished=[]
        while histories:
            h=histories.pop();q=resume(x,'s',h,digest(h),PUB)
            if q['status']=='unique_candidate':finished.append(h);continue
            self.assertEqual(q['status'],'question')
            for opt in q['options']:histories.append(h+[confirm(x,'s',h,digest(h),PUB,opt['answer'],KEY)])
        self.assertEqual(len(finished),4)
        for h in finished:
            original=resume(x,'s',h,digest(h),PUB)['candidate']['events'];y=deepcopy(x);y['receipts']={edigest(original[-1]):{'permission':True}};q=resume(y,'s',h,digest(h),PUB);self.assertEqual(q['candidate']['events'],original);self.assertEqual(q['candidate']['reviews'][-1]['disposition'],'review_ready')
            y['entities'][-1]['version']='3'
            with self.assertRaises(ValueError):resume(y,'s',h,digest(h),PUB)
            with self.assertRaises(ValueError):resume(x,'s',h,digest([]),PUB)
            with self.assertRaises(ValueError):resume(x,'s',h[::-1],digest(h[::-1]),PUB)
    def test_model_contracts(self):
        x=self.fixture('e1: rāmaḥ sītāyai pustakam dadāti.\ne2: tat paṭhati.');s=x.pop('source');p=dict(id='blind',source=s,context=x,question_budget=1,token_budget=1000);gold=solve(dict(x,source=s));prompts=[]
        def backend(prompt,budget):prompts.append(json.loads(prompt));return dict(text=canonical(gold),input_tokens=20,output_tokens=10)
        for arm in ARMS:
            r=run(arm,p,backend,lambda field,opts:opts[0]);self.assertEqual(r['status'],'valid',r);self.assertEqual(len(r['projection']),1);self.assertEqual(len(r['questions']),1);self.assertFalse(r['authorized']);self.assertEqual(r['initial_projection'],gold)
        self.assertTrue(all(q['packet']==p for q in prompts));self.assertIsNone(prompts[0]['computational_candidates']);self.assertEqual(prompts[2],prompts[3])
        r=run('typed_json',p,lambda *_:dict(text='bad',input_tokens=1,output_tokens=1),lambda *_:None);self.assertEqual(r['status'],'invalid')
        r=run('native_scl',p,lambda *_:dict(text='bad',input_tokens=1,output_tokens=1),lambda *_:None);self.assertEqual(r['status'],'valid');self.assertIsNone(r['raw_proposal']);self.assertEqual(len(r['projection']),2)
        r=run('typed_json',p,lambda *_:dict(text='[]',input_tokens=1000,output_tokens=1),lambda *_:None);self.assertEqual(r['status'],'unavailable')
    def test_frozen_runner(self):
        x=self.fixture('e1: rāmaḥ sītāyai pustakam dadāti.\ne2: tat paṭhati.');source=x.pop('source');gold=solve(dict(x,source=source));seen=[]
        class FixtureBackend:
            revision='fixture-not-inference'
            def __call__(self,prompt,budget):
                seen.append(prompt);return dict(text=canonical(gold),input_tokens=20,output_tokens=10,fixture=True)
        settings=dict(seed=3,question_budget=1,token_budget=1000,model_revision=FixtureBackend.revision,adapter_hashes={a:adapter_digest() for a in ARMS},rubric_hash='0'*64)
        case=dict(id='private-case',category='reference',source=source,context=x,author_group='a',template_group='t',origin='ai',consent_ref=None,reference={'secret':'HIDDEN_GOLD'},answers={'e2.role.actor':[['s','1']]})
        frozen=freeze([case],settings,[])
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'rows.jsonl';rows=execute(frozen,FixtureBackend(),out);self.assertEqual(len(rows),4);self.assertEqual(len(out.read_text().splitlines()),4)
        self.assertTrue(all(r['status']=='valid' for r in rows));self.assertTrue(all('HIDDEN_GOLD' not in p and 'private-case' not in p for p in seen))
    def test_unsupported_comparator(self):
        x=self.fixture('e1: rāmaḥ sītāyai pustakam dadāti.\ne2: sā tat paṭhitum gacchati.')
        self.assertTrue(review(x)['candidates']);
        with self.assertRaises(ValueError):solve(x)
