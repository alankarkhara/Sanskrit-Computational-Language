"""Fresh integration regression tests. Model callbacks are artificial fixtures."""
import unittest,json,copy,tempfile
from pathlib import Path
from itertools import product
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from core080.grounded089 import pubkey,sign
from rc5 import integrated as g
from rc5.test_e420_productive import sample
from rc5 import no_scl_model as raw
from rc5 import no_scl_trial as trial

CK=Ed25519PrivateKey.from_private_bytes(bytes(range(32)));CP=pubkey(CK)
SK=Ed25519PrivateKey.from_private_bytes(bytes(range(1,33)));SP=pubkey(SK)

def context():
    x=sample();x.pop('source');x.pop('deadlines');x.pop('metadata');x['calendar_zone']='America/Vancouver';x['now']='2026-12-09T12:00:00Z';return x

def packet(source,ctx=None):return dict(source=source,language='english',context=copy.deepcopy(ctx if ctx is not None else context()))

def wire(p,am=(),cf=()):return g.handoff(p,'session','head',list(am),g.digest(list(am)),list(cf),g.digest(list(cf)),CP,SK)
def receive(p,w,am=(),cf=()):return g.receive(w,p['context'],'session','head',g.digest(list(am)),g.digest(list(cf)),CP,SP,g.digest(p['source']))

class Integration(unittest.TestCase):
    def test_legacy_to_latest(self):
        p=packet('If cleared is true, have Rama send book to Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.')
        r=g.evaluate(p);self.assertEqual(r['status'],'ambiguous',r.get('reason'));self.assertEqual(len(r['candidates']),4)
        self.assertEqual({(row['semantic'][0]['predicate'],tuple(s['label'] for s in row['semantic'] if s['guard'])) for row in r['candidates']},{(a,b) for a,b in product(('share','transfer'),(('step1',),('step1','step2')))})
        for c in r['candidates']:
            a,b=c['native_events'];self.assertEqual(a['roles']['object'],b['roles']['object']);self.assertEqual(a['roles']['recipient'],b['roles']['actor']);self.assertTrue(a['grammar']['base']['roles']);self.assertTrue(c['source_derivation'])
            self.assertFalse(c['authorized']);self.assertFalse(c['executed'])
    def test_versions_and_same_actor(self):
        p=packet('Have Rama share book with Sita at 2027-01-02T10:00:00Z. Then have the same actor read it at 2027-01-02T11:00:00Z.')
        x=p['context'];x['entities'].append(dict(x['entities'][0],version='2'));x['entities'].append(dict(x['entities'][2],version='2'))
        r=g.evaluate(p);self.assertEqual(len(r['candidates']),4,r.get('reason'))
        for c in r['candidates']:
            a,b=c['semantic'];self.assertEqual(a['roles']['actor'],b['roles']['actor']);self.assertEqual(a['roles']['object'],b['roles']['object'])
    def test_literal_schedule_scope(self):
        p=packet('Have Rama share book with Sita at 2027-01-02T10:00:00Z before 2027-01-02T11:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.')
        r=g.evaluate(p);self.assertEqual(len(r['candidates']),2)
        both=next(c for c in r['candidates'] if c['semantic'][1]['deadline'] is not None)
        local=next(c for c in r['candidates'] if c['semantic'][1]['deadline'] is None)
        self.assertIn('scheduled_time_conflicts_with_deadline',both['reviews'][1]['blockers']);self.assertNotIn('scheduled_time_conflicts_with_deadline',local['reviews'][1]['blockers'])
    def test_time_order_and_force(self):
        p=packet('At 2027-01-02T10:00:00Z, Rama must read book.');r=g.evaluate(p);self.assertEqual(r['candidates'][0]['semantic'][0]['directive_force'],'mandatory')
        q=packet('Have Rama share book with Sita at 2027-01-02T11:00:00Z. Then have Sita read it at 2027-01-02T10:00:00Z.')
        r=g.evaluate(q);self.assertIn('scheduled_order_conflict',r['candidates'][0]['reviews'][1]['blockers'])
    def test_receipt_binding(self):
        p=packet('Have Rama share book with Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z after the share succeeds.')
        r=g.evaluate(p);a,b=r['candidates'][0]['reviews'];p['context']['receipts']={a['receipt_key']:{'completed':True},b['receipt_key']:{'permission':True}}
        r=g.evaluate(p);self.assertEqual(r['candidates'][0]['reviews'][1]['guard_truth'],True);self.assertEqual(r['candidates'][0]['reviews'][1]['disposition'],'review_ready')
        p['source']=p['source'].replace('11:00:00Z','12:00:00Z');r=g.evaluate(p);self.assertIsNone(r['candidates'][0]['reviews'][1]['guard_truth']);self.assertEqual(r['candidates'][0]['reviews'][1]['disposition'],'hold')
    def test_status_query(self):
        p=packet('Did Rama read book at 2027-01-02T10:00:00Z?');r=g.evaluate(p);c=r['candidates'][0];self.assertEqual(c['semantic'][0]['intent'],'status_query');self.assertEqual(c['reviews'][0]['disposition'],'status_unknown')
        p['context']['receipts']={c['reviews'][0]['receipt_key']:{'completed':False}};r=g.evaluate(p);self.assertEqual(r['candidates'][0]['reviews'][0]['disposition'],'status_known');self.assertIs(r['candidates'][0]['reviews'][0]['query_completion'],False)
        p['source']=p['source'].replace('10:00:00Z','11:00:00Z');self.assertEqual(g.evaluate(p)['candidates'][0]['reviews'][0]['disposition'],'status_unknown')
    def test_date_only_and_signed_amendment(self):
        x=context();x['calendar_zone']=None;p=packet('Have Rama read book by 2027-01-02.',x);r=g.evaluate(p);self.assertEqual(r['issue']['code'],'calendar_zone_required');self.assertEqual(r['candidates'][0]['semantic'][0]['deadline']['precision'],'date')
        a=g.amend(p,'session',g.digest([]),{'calendar_zone':'America/Vancouver'},CK);q=g.replay_amendments(p,'session',[a],g.digest([a]),CP);self.assertIsNone(g.evaluate(q)['issue']);w=wire(p,[a]);self.assertEqual(receive(p,w,[a])['packet'],q)
        bad=copy.deepcopy(a);bad['body']['change']['calendar_zone']='Asia/Kolkata'
        with self.assertRaises(ValueError):g.replay_amendments(p,'session',[bad],g.digest([bad]),CP)
    def test_pinned_vancouver_boundary(self):
        # Pinned tzdata 2026.6, not the older system zone database.
        p=packet('Have Rama read book by 2026-11-01.');p['context']['now']='2026-11-02T06:59:59Z';r=g.evaluate(p);self.assertEqual(r['candidates'][0]['reviews'][0]['temporal']['status'],'within_deadline')
        p['context']['now']='2026-11-02T07:00:00Z';r=g.evaluate(p);self.assertIn('deadline_expired',r['candidates'][0]['reviews'][0]['blockers'])
    def test_signed_minimax(self):
        p=packet('If cleared is true, have Rama send book to Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.')
        histories=[[]];finished=[]
        while histories:
            h=histories.pop();q=g.resume(p,'session',h,g.digest(h),CP)
            if q['status']=='unique_candidate':finished.append(h);continue
            self.assertEqual(q['status'],'question')
            for o in q['options']:histories.append(h+[g.confirm(p,'session',h,g.digest(h),CP,o['answer'],CK)])
        self.assertEqual(len(finished),4)
        for h in finished:
            original=g.resume(p,'session',h,g.digest(h),CP)['candidate']['semantic'];q=copy.deepcopy(p);q['context']['facts']={'cleared':True}
            self.assertEqual(g.resume(q,'session',h,g.digest(h),CP)['candidate']['semantic'],original)
            self.assertEqual(receive(q,wire(q,cf=h),cf=h)['dialogue']['candidate']['semantic'],original)
            q['context']['entities'][2]['version']='2'
            with self.assertRaises(ValueError):g.resume(q,'session',h,g.digest(h),CP)
            with self.assertRaises(ValueError):g.resume(p,'session',h[::-1],g.digest(h[::-1]),CP)
    def test_signed_wire_tamper(self):
        p=packet('Have Rama read book at 2027-01-02T10:00:00Z.');w=wire(p);self.assertTrue(receive(p,w)['review']['candidates'])
        z=json.loads(w);z['body']['review_digest']='0'*64;z['signature']=sign(SK,z['body'])
        with self.assertRaises(ValueError):receive(p,g.canonical(z))
        with self.assertRaises(ValueError):g.receive(w,p['context'],'session','wrong',g.digest([]),g.digest([]),CP,SP)
        p['context']['now']='2027-01-02T12:00:00Z'
        with self.assertRaises(ValueError):receive(p,w)
    def test_declarative_templates(self):
        tests=[('Rama gives book to Sita. She reads it.',1),('Rama gives book to Sita. Then goes.',2),('Rama gives book to Sita. Sita goes to read it.',1),('Rama gives book to Sita. After reading it, Sita goes.',1),('Rama reads the new book.',1),('If ready is true, Rama reads book.',1),('Student composes Letter.',1)]
        for s,n in tests:
            p=packet(s);r=g.evaluate(p);self.assertEqual(len(r['candidates']),n,(s,r.get('reason')));self.assertEqual(r['translation']['state'],'native_template');self.assertTrue(receive(p,wire(p))['review']['candidates']);self.assertTrue(all(e['intent']=='statement_in_text' for c in r['candidates'] for e in c['semantic']))
        p=packet('Rama gives book to Sita. Sita goes to read it.');r=g.evaluate(p);self.assertEqual(r['candidates'][0]['semantic'][1]['subordinate_actions'][0]['relation'],'purpose_in_text')
        p=packet('Rama reads the new book.');r=g.evaluate(p);self.assertEqual(r['candidates'][0]['semantic'][0]['modifiers'][0]['target'],'role:karma')
    def test_native_route(self):
        x=sample();x['source']='e1: rāmaḥ sītāyai pustakam dadāti.\ne2: sā tat paṭhitvā gacchati.';s=x.pop('source');p=dict(source=s,language='native',context=x);r=g.evaluate(p);self.assertEqual(len(r['candidates']),1,r.get('reason'));self.assertEqual(r['candidates'][0]['native_events'][1]['subordinate_actions'][0]['relation'],'prior_action_in_text');self.assertTrue(receive(p,wire(p))['review']['candidates'])
    def test_native_quantified_route(self):
        x=sample();x['entities'] += [dict(x['entities'][0],id='r2'),dict(x['entities'][0],id='r3')];s='e1: yadi sarve kartā ready tarhi rāmau pustakam paṭhataḥ.';x.pop('source');r=g.evaluate(dict(source=s,language='native',context=x));self.assertEqual(len(r['candidates']),3,r.get('reason'));self.assertTrue(all(len(c['semantic'][0]['roles']['actor'])==2 for c in r['candidates']))
    def test_unsupported_preserved(self):
        for s in ('Perform a task that is not declared.','Have Rama read nonexistent at 2027-01-02T10:00:00Z.'):
            r=g.evaluate(packet(s));self.assertFalse(r['candidates']);self.assertIn(r['status'],('unsupported','clarify_source','hold'))
        x=context();x['entities'][1]['lemma']='rāma';r=g.evaluate(packet('Rama gives book to Sita. She reads it.',x));self.assertFalse(r['candidates']);self.assertEqual(r['status'],'hold')

class FixtureBackend:
    fixture=True;revision='explicit-fixture-not-inference'
    def __init__(self,value):self.value=value;self.prompts=[]
    def __call__(self,prompt,budget):self.prompts.append(prompt);return dict(text=raw.dump(self.value),input_tokens=1,output_tokens=1,fixture=True)
    def count_wire(self,wire):return None

class ComparisonContract(unittest.TestCase):
    def test_two_arms_two_modes(self):
        p=packet('Have Rama read book at 2027-01-02T10:00:00Z.');
        # Independent explicitly written fixture, not model-generated evidence.
        ev=dict(step='step1',operation='read',roles={'actor':[['r','1']],'object':[['b','1']]},intent='directive',force='directive',at='2027-01-02T10:00:00Z',after=[],needs=[],condition=None,deadline=None,mode=None,modifiers=[],subordinates=[])
        f=dict(status='candidate_set',candidates=[[ev]],question=None);case=dict(id='fixture',packet=p,answers={'private_unasked':'PRIVATE_NEVER_SEND'})
        for mode,arm in product(trial.MODES,trial.ARMS):
            backend=FixtureBackend(f);r=trial.trial(case,arm,mode,backend);self.assertEqual(r['status'],'candidate_set',r.get('error'));self.assertTrue(r['fixture_backend']);self.assertFalse(r['authorized']);self.assertTrue(all('PRIVATE_NEVER_SEND' not in prompt for prompt in backend.prompts))
            if arm=='no_scl_json':
                self.assertIsNone(r['protected']);self.assertTrue(all('verified_semantic_review' not in prompt and 'vibhajati' not in prompt and 'lexicon' not in prompt for prompt in backend.prompts));self.assertEqual(r['model_calls'],2 if mode=='agent_to_agent' else 1)
            else:
                self.assertEqual(trial.keyset(r['protected']['candidates']),trial.keyset(f['candidates']));self.assertEqual(r['model_calls'],1)
                if mode=='agent_to_agent':self.assertTrue(r['handoff_verified'])
    def test_unavailable_and_invalid_denominator(self):
        class Bad(FixtureBackend):
            def __call__(self,prompt,budget):return dict(text='not json',input_tokens=1,output_tokens=1,fixture=True)
        p=packet('Have Rama read book at 2027-01-02T10:00:00Z.');r=trial.trial({'id':'fixture','packet':p},'no_scl_json','human_to_agent',Bad(None));self.assertEqual(r['status'],'invalid')
        s=trial.score([r],[{'id':'fixture','status':'candidate_set','candidates':[]}],['fixture']);self.assertEqual(len(s),4);self.assertEqual(s[0]['outcome'],'invalid');self.assertEqual(sum(x['outcome']=='missing' for x in s),3)
    def test_clarification_budget(self):
        p=packet('Have Rama read book on 2027-01-02.',dict(context(),calendar_zone=None));s=trial.scl_dialogue(p,'fixture',lambda field,text:(field=='calendar_zone','America/Vancouver'),1);self.assertEqual(len(s['questions']),1);self.assertEqual(len(s['amendments']),1);self.assertIsNone(s['review']['issue'])

if __name__=='__main__':unittest.main()
