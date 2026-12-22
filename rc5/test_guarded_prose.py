import unittest
from rc5.test_integrated import packet, CP, CK
from rc5.runtime import interpret_guarded_prose, resume_prose, confirm_prose
from rc5.e436_semantics import digest
from rc5.e446_trial import guarded_trial, trial
from rc5 import prose_model as raw


class Tests(unittest.TestCase):
    SOURCE = 'Have Rama share book with Sita at 2027-02-01T08:00:00Z before 2027-02-01T10:00:00Z. Then have Sita read it at 2027-02-01T09:00:00Z.'
    CLEAR = 'Have Rama read book at 2027-01-02T10:00:00Z.'

    def deny_backend(self, *args):
        self.fail('model was used to settle a protected interpretation')

    def record(self,p,session='source-review',want_scope=('step1',)):
        q=resume_prose(p,session,[],digest([]),CP)
        import json
        a=next(x['answer'] for x in q['options'] if tuple(json.loads(x['answer'])['scope'])==want_scope)
        return confirm_prose(p,session,[],digest([]),CP,a,CK)

    def test_waits_without_asking_model(self):
        p=packet(self.SOURCE)
        r=interpret_guarded_prose(p,self.deny_backend,session='source-review')
        self.assertEqual(r['status'],'needs_confirmation')
        self.assertEqual(r['question']['field'],'step1.deadline')
        self.assertEqual(len(r['question']['options']),2)
        self.assertIn('sharing',r['question']['display_text'])
        self.assertIsNone(r['candidate'])
        self.assertIsNone(r['advisory'])
        self.assertFalse(r['backend_called'])

    def test_author_reply_governs_both_deadline_branches(self):
        p=packet(self.SOURCE)
        for scope in [('step1',),('step1','step2')]:
            hist=[self.record(p,want_scope=scope)]
            r=interpret_guarded_prose(p,self.deny_backend,session='source-review',
                                      records=hist,anchor=digest(hist),controller_pub=CP)
            self.assertEqual(r['status'],'confirmed_interpretation')
            self.assertEqual(r['candidate']['semantic'][0]['deadline']['scope'],list(scope))
            self.assertEqual(r['candidate']['semantic'][1]['deadline'] is not None,'step2' in scope)
            self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
            self.assertFalse(r['backend_called']);self.assertIsNone(r['question'])

    def test_one_reply_does_not_settle_two_independent_choices(self):
        p=packet('If cleared is true, have Rama send book to Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.')
        sid='two-choices'
        q=interpret_guarded_prose(p,self.deny_backend,session=sid)
        history=[confirm_prose(p,sid,[],digest([]),CP,q['question']['options'][0]['answer'],CK)]
        r=interpret_guarded_prose(p,self.deny_backend,session=sid,records=history,anchor=digest(history),controller_pub=CP)
        self.assertEqual(r['status'],'needs_confirmation')
        self.assertNotEqual(q['question']['field'],r['question']['field'])
        self.assertIsNone(r['candidate'])
        self.assertFalse(r['authorized']);self.assertFalse(r['executed'])

    def test_clear_is_unique_but_not_author_confirmation(self):
        r=interpret_guarded_prose(packet(self.CLEAR),self.deny_backend,session='s')
        self.assertEqual(r['status'],'unique_interpretation')
        self.assertFalse(r['authorized']);self.assertFalse(r['executed'])
        self.assertIsNone(r['question'])

    def test_stale_source_and_wrong_session_do_not_confirm(self):
        p=packet(self.SOURCE);hist=[self.record(p)]
        for bad,session in [(packet(self.SOURCE.replace('10:00:00','11:00:00')),'source-review'),(p,'different-session')]:
            with self.assertRaises(ValueError):
                interpret_guarded_prose(bad,self.deny_backend,session=session,records=hist,
                                        anchor=digest(hist),controller_pub=CP)

    def test_application_must_supply_trusted_head(self):
        p=packet(self.SOURCE);hist=[self.record(p)]
        for kw in [dict(records=hist,controller_pub=CP),
                   dict(records=[],anchor=digest(hist),controller_pub=CP),
                   dict(records=hist,anchor=digest(hist))]:
            with self.assertRaises(ValueError):
                interpret_guarded_prose(p,self.deny_backend,session='source-review',**kw)

    def test_mixed_scope_stays_unverified(self):
        p=packet(self.CLEAR + ' Discuss whether the document should be read at all.')
        def backend(source,ctx,ann):
            self.assertEqual(source,p['source']);self.assertTrue(ann)
            return {'interpretation':'claimed by the model','candidate':'not an SCL candidate','authorized':True}
        r=interpret_guarded_prose(p,backend,session='s')
        self.assertEqual(r['report']['mode'],'hybrid_scl')
        self.assertEqual(r['status'],'unverified_advisory')
        self.assertIsNone(r['candidate']);self.assertFalse(r['authorized'])

    def test_ordinary_raw_prompt_parity(self):
        case={'id':'ordinary','packet':packet('Explain why leaves change color.')}
        class Backend:
            def __init__(self):self.prompts=[]
            def __call__(self,prompt,remaining):
                self.prompts.append(prompt)
                return dict(text=raw.dump({'interpretation':'plain','alternatives':[],'questions':[]}),input_tokens=12,output_tokens=5)
        a,b=Backend(),Backend()
        v=guarded_trial(case,'scl',a)
        w=trial(case,'no_scl','human_to_agent',b)
        self.assertEqual(a.prompts,b.prompts)
        self.assertEqual(v['status'],'unverified_advisory');self.assertEqual(v['advisory'],w['output'])
        self.assertIsNone(v['candidate'])

    def test_guarded_runner_has_no_model_commit(self):
        p=packet(self.SOURCE)
        case={'id':'source-review','packet':p}
        r=guarded_trial(case,'scl',self.deny_backend,ask=self.deny_backend)
        self.assertEqual(r['status'],'needs_confirmation')
        self.assertEqual(r['model_calls'],0);self.assertIsNone(r['candidate'])
        hist=[self.record(p)]
        r=guarded_trial(case,'scl',self.deny_backend,records=hist,
                        anchor=digest(hist),controller_pub=CP)
        self.assertEqual(r['status'],'confirmed_interpretation')
        self.assertEqual(r['model_calls'],0);self.assertEqual(r['candidate']['semantic'][0]['deadline']['scope'],['step1'])
        self.assertFalse(r['authorized']);self.assertFalse(r['executed'])


if __name__ == '__main__':
    unittest.main()
