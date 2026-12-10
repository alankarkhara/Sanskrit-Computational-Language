import unittest
from rc5.e419_subordinate import *
from rc5.test_e418_implicit import motion,KEY,PUB

def fixture(clause='sā tat paṭhitum gacchati'):
    x=motion();x['source']='e1: rāmaḥ sītāyai pustakam dadāti.\ne2: '+clause+'.';return x

class Tests(unittest.TestCase):
    def test_purpose(self):
        x=fixture();r=SubordinateGraph().evaluate(x);self.assertEqual(r['status'],'single');a,b=r['candidates'][0]['events'];sub=b['subordinate_actions'][0]
        self.assertEqual(sub['roles'],{'actor':a['roles']['recipient'],'object':a['roles']['object']});self.assertEqual(sub['relation'],'purpose_in_text');self.assertEqual(b['source'],'sā tat paṭhitum gacchati')
        x['receipts']={digest(b):{'permission':True}};review=SubordinateGraph().evaluate(x)['candidates'][0]['reviews'][1];self.assertEqual(review['disposition'],'review_ready');self.assertIsNone(review['subordinate_reviews'][0]['completed']);self.assertFalse(review['subordinate_reviews'][0]['authorized'])
    def test_implicit_and_modifier(self):
        r=SubordinateGraph().evaluate(fixture('tat paṭhitum gacchati'));self.assertEqual(r['status'],'ambiguous');self.assertEqual({tuple(c['events'][1]['roles']['actor'][0]) for c in r['candidates']},{('r','1'),('s','1')})
        r=SubordinateGraph().evaluate(fixture('navā tat paṭhitum gacchati'));self.assertEqual(r['status'],'single');self.assertEqual(r['candidates'][0]['events'][1]['roles']['actor'],[['s','1']])
    def test_version_and_chain(self):
        x=fixture();x['entities'].append(dict(x['entities'][2],version='2'));x['source']+='\ne3: sā tat paṭhitvā gacchati.';r=SubordinateGraph().evaluate(x);self.assertEqual(len(r['candidates']),2)
        for c in r['candidates']:
            a,b,d=c['events'];self.assertEqual(a['roles']['object'],b['subordinate_actions'][0]['roles']['object']);self.assertEqual(a['roles']['object'],d['subordinate_actions'][0]['roles']['object'])
        x=fixture('sā pustakam paṭhitum gacchati');x['entities'].append(dict(x['entities'][2],version='2'));self.assertEqual(len(SubordinateGraph().evaluate(x)['candidates']),4)
    def test_prior_evidence(self):
        x=fixture('sā tat paṭhitvā gacchati');g=SubordinateGraph();row=g.evaluate(x)['candidates'][0];e=row['events'][1];sid=row['reviews'][1]['subordinate_reviews'][0]['subordinate_digest']
        for p,c,t in product((True,False,None),repeat=3):
            x['receipts']={digest(e):{'permission':p},sid:{'completed':c},digest(row['events'][0]):{'completed':t}}
            r=g.evaluate(x);self.assertEqual(r,SubordinateGraph().evaluate(x));v=r['candidates'][0]['reviews'][1];self.assertEqual(v['disposition'],'denied' if p is False else 'review_ready' if p is True and c is True else 'hold');self.assertIs(v['subordinate_reviews'][0]['completed'],c);self.assertFalse(r['authorized'])
        self.assertEqual(g.counts['subordinate_discourse'],1)
    def test_participle(self):
        x=fixture('saḥ harim paśyan gacchati');x['predicates']['see']=['actor','object'];x['entities'].append({'id':'hari','version':'1','kind':'object','lemma':'hari','name':'Hari','pronoun':'it'});r=SubordinateGraph().evaluate(x);self.assertEqual(r['status'],'single');e=r['candidates'][0]['events'][1];x['receipts']={digest(e):{'permission':True}};r=SubordinateGraph().evaluate(x);self.assertIn('subordinate_relation_unresolved',r['candidates'][0]['reviews'][1]['blockers']);self.assertEqual(r['candidates'][0]['reviews'][1]['disposition'],'hold')
        x['source']=x['source'].replace('saḥ harim','sā harim');self.assertFalse(SubordinateGraph().evaluate(x)['candidates'])
    def test_temporal_guard(self):
        x=fixture('sā tat paṭhitvā gacchati');x['source']+='\ne3: yadā e2 sampanna tadā sā tat paṭhati yāvat d.';r=SubordinateGraph().evaluate(x);self.assertEqual(r['status'],'single');a,b,c=r['candidates'][0]['events'];self.assertEqual(c['guard'],{'completed':digest(b)});x['now']='2026-12-09T12:00:00-08:00';x['receipts']={digest(c):{'permission':True},digest(b):{'completed':True}};self.assertEqual(SubordinateGraph().evaluate(x)['candidates'][0]['reviews'][2]['disposition'],'review_ready')
    def test_invalid(self):
        for clause in ('sā paṭhitum gacchati','sā tat paṭhitum paṭhati','sā tat paṭhitum paṭhitvā gacchati','sā tat dātum gacchati'):
            self.assertFalse(SubordinateGraph().evaluate(fixture(clause))['candidates'],clause)
        x=fixture();x['source']='e1: sā tat paṭhitum gacchati.';self.assertFalse(SubordinateGraph().evaluate(x)['candidates'])
        x=fixture();del x['predicates']['read'];self.assertEqual(SubordinateGraph().evaluate(x)['status'],'hold')
    def test_confirm_and_replay(self):
        x=fixture('tat paṭhitum gacchati');q=plan(x);self.assertEqual(q['worst_case'],1)
        for opt in q['options']:
            rec=confirm_step(x,'s',[],opt['answer'],KEY);anchor=digest([rec]);r=resume(x,'s',[rec],anchor,PUB);self.assertEqual(r['status'],'confirmed_candidate');e=r['candidate']['events'][1];self.assertEqual(e['roles']['actor'],e['subordinate_actions'][0]['roles']['actor']);self.assertEqual(resume(x,'s',[rec],'bad',PUB)['status'],'reask');y=deepcopy(x);y['entities'][2]['version']='2';self.assertEqual(resume(y,'s',[rec],anchor,PUB)['status'],'reask')
        rec=issue(x,'s','h',KEY)
        for mode in ('full','scl_recipe','json_recipe'):
            w=encode(rec,mode);self.assertEqual(receive(w,mode,x,'s','h',PUB),rec)
            bad=deepcopy(rec);bad['body']['review']['candidates'][0]['events'][1]['subordinate_actions'][0]['relation']='prior_action_in_text';bad['signature']=sign(KEY,bad['body'])
            with self.assertRaises(ValueError):receive(encode(bad,mode),mode,x,'s','h',PUB)
    def test_previous(self):
        x=motion();self.assertEqual(SubordinateGraph().evaluate(x)['candidates'],ImplicitGraph().evaluate(x)['candidates'])
