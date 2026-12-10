import unittest
from itertools import product, permutations
from copy import deepcopy
from rc5.e49_grammar import *
from rc5.e46_certificate import issue
from rc5.test_e46_certificate import fixture
from rc5.e24_benchmark import KEY,PUB

class E49(unittest.TestCase):
 def test_multiple_complete_sets(self):
  # Hand-specified compatibility oracle, same segmentation.
  for n in (1,2,3):
   for perm in sorted(set(permutations(['navau']*n+['devau,','rāmau','pustakam','paṭhataḥ'])))[:24]:
    s=' '.join(perm); r=compile_multiple(s)
    self.assertEqual({tuple(m['target'] for m in c['modifiers']) for c in r['candidates']},set(product(('address','role:kartā'),repeat=n)),s)
    self.assertEqual(len(r['candidates']),2**n)
    self.assertEqual(modifier_plan(r)['worst_cost'],n)
 def test_distinct_features(self):
  for words in permutations(('navaḥ','rāmaḥ','navam','pustakam','paṭhati')):
   r=compile_multiple(' '.join(words)); self.assertEqual(r['status'],'single')
   self.assertEqual({m['surface']:m['target'] for m in r['candidates'][0]['modifiers']},{'navaḥ':'role:kartā','navam':'role:karma'})
 def test_hold(self):
  for s in ('navau navau navau navau devau, rāmau pustakam paṭhataḥ','navā rāmaḥ pustakam paṭhati','rāmaḥ navaḥ saha pustakam paṭhati'):
   self.assertEqual(compile_multiple(s)['status'],'hold');self.assertEqual(compile_multiple(s)['candidates'],[])
 def test_tam(self):
  for v,tense,force in [('paṭhati','present','statement'),('apaṭhat','past','statement'),('paṭhiṣyati','future','statement'),('paṭhatu','unspecified','directive'),('paṭhet','unspecified','potential')]:
   a=review_tam('rāmaḥ pustakam '+v);self.assertEqual(a['status'],'single'); f=a['candidates'][0]['finite_verb']; self.assertEqual((f['tense'],f['force']),(tense,force))
  a=review_tam('rāmau phalam ānayatām');self.assertEqual({x['finite_verb']['force'] for x in a['candidates']},{'statement','directive'})
 def test_subordinate(self):
  for s,kind in [('rāmaḥ pustakam paṭhitum gacchati','purpose_in_text'),('rāmaḥ pustakam paṭhitum icchati','desire_in_text'),('pustakam paṭhitvā ; rāmaḥ gacchati','prior_event_before_main_event'),('harim paśyan gacchati','relation_needs_clarification')]:
   a=review_subordinate(s);self.assertEqual(a['report']['readings'][0]['relation']['kind'],kind); self.assertFalse(a['report']['event_truth_verified']);self.assertFalse(a['authorized'])
  self.assertEqual(review_subordinate('rāmaḥ pustakam paṭhitum paṭhati')['status'],'unsupported')
 def test_question_continuity(self):
  for p,c in product((None,False,True),repeat=2):
   x=fixture(source='navau devau, rāmau pustakam paṭhataḥ',permission=p,completed=c); r=issue(x,'s','h',KEY); q=question(r,x,'s','h',PUB)
   self.assertEqual({z['surface'] for z in q['choices']},{'devau','rāmau'});self.assertIn(x['source'],q['question']);self.assertIn('navau',q['question'])
   for option in q['choices']:
    a=confirm(r,x,'s','h',PUB,KEY,option['semantic_digest']); anchor=digest(a)
    for pp,cc,ap in product((None,False,True),repeat=3):
     y=deepcopy(x); y.update(permission=pp,completed=cc);y['objects'][0]['approved']=ap
     rr=issue(y,'s','next',KEY); z=resume(a,anchor,rr,y,'s','next',PUB)
     self.assertEqual(z['status'],'confirmed_review'); self.assertEqual(z['candidate']['grammar']['modifier']['target'],option['target']);self.assertFalse(z['authorized']);self.assertFalse(z['executed'])
     self.assertEqual(z['candidate']['disposition'],'denied' if pp is False else 'review_ready' if pp is cc is ap is True else 'hold')
 def test_stale_and_tamper(self):
  x=fixture(source='navau devau, rāmau pustakam paṭhataḥ');r=issue(x,'s','h',KEY);q=question(r,x,'s','h',PUB);a=confirm(r,x,'s','h',PUB,KEY,q['choices'][0]['semantic_digest']);anchor=digest(a)
  for y in [dict(x,source='navau rāmau devau, pustakam paṭhataḥ'),dict(x,objects=[dict(x['objects'][0],version='2')]),dict(x,scopes=['share']),dict(x,deadlines=[None])]:
   self.assertEqual(resume(a,anchor,issue(y,'s','next',KEY),y,'s','next',PUB)['status'],'reask')
  for k,v in [('choice','x'),('session','other'),('authorized',True),('premise','x')]:
   bad=deepcopy(a);bad['body'][k]=v
   for resign in (False,True):
    if resign:bad['signature']=sign(KEY,bad['body'])
    self.assertEqual(resume(bad,anchor,r,x,'s','h',PUB)['status'],'reask')
  self.assertEqual(resume(a,'wrong',r,x,'s','h',PUB)['status'],'reask')
  self.assertEqual(resume(a,anchor,r,x,'s','next',PUB)['status'],'reask')
  with self.assertRaises(ValueError):confirm(r,x,'s','h',PUB,KEY,'not-a-choice')
 def test_cost_and_abstain(self):
  r=compile_multiple('navau navau devau, rāmau pustakam paṭhataḥ');self.assertEqual(modifier_plan(r,{0:2,1:3})['worst_cost'],5)
  self.assertEqual(modifier_plan(dict(r,candidates=r['candidates']+[dict(r['candidates'][0],base={})]))['status'],'unresolved')
 def test_joint_tam_modifiers(self):
  for v,t,f in [('paṭhati','present','statement'),('apaṭhat','past','statement'),('paṭhiṣyati','future','statement'),('paṭhatu','unspecified','directive'),('paṭhet','unspecified','potential')]:
   r=review_tam_modifiers(f'navaḥ rāmaḥ navam pustakam {v}'); self.assertEqual(r['status'],'single',r)
   a=r['candidates'][0]; self.assertEqual((a['inherited_analysis']['finite_verb']['tense'],a['inherited_analysis']['finite_verb']['force']),(t,f));self.assertEqual(a['base_to_source_positions'],[1,3,4]);self.assertEqual([m['target'] for m in a['modifiers']],['role:kartā','role:karma'])
  cfg={'nouns':{'śiṣya':'a_m','patra':'a_n'},'verbs':[dict(predicate='paśyati',dhātu='dṛś',present_stem='paśya',future_stem='drakṣya')],'frames':{'paśyati':'paṭhati'}}
  a=review_tam_modifiers('navaḥ śiṣyaḥ navam patram drakṣyati',cfg);self.assertEqual(a['status'],'single',a);self.assertEqual(a['candidates'][0]['inherited_analysis']['finite_verb']['tense'],'future')
 def test_time_change(self):
  x=fixture(source='navau devau, rāmau pustakam paṭhataḥ');r=issue(x,'s','h',KEY);q=question(r,x,'s','h',PUB);a=confirm(r,x,'s','h',PUB,KEY,q['choices'][0]['semantic_digest']);anchor=digest(a)
  for now,disposition in [(None,'hold'),('2026-12-08T22:00:00+00:00','review_ready'),('2026-12-09T01:00:00+00:00','hold')]:
   y=dict(x,now=now);z=resume(a,anchor,issue(y,'s','next',KEY),y,'s','next',PUB); self.assertEqual(z['status'],'confirmed_review');self.assertEqual(z['candidate']['disposition'],disposition)
