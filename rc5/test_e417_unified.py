import unittest
from rc5.e417_unified import *
from rc5.test_e416_discourse import example,KEY,PUB
from rc5.e416_discourse import NativeGraph as Old
from itertools import permutations
class Tests(unittest.TestCase):
 def test_agreement(self):
    for words in permutations(('navā','sā','navam','tat')):
        x=example();x['source']=x['source'].replace('sā tat paṭhati',' '.join(words)+' paṭhati');r=UnifiedGraph().evaluate(x);self.assertEqual(r['status'],'single');a,b=r['candidates'][0]['events'];self.assertEqual(b['roles']['actor'],a['roles']['recipient']);self.assertEqual(b['roles']['object'],a['roles']['object']);self.assertEqual({m['surface']:m['target'] for m in b['grammar']['modifiers']},{'navā':'role:kartā','navam':'role:karma'})
 def test_conflict(self):
    self.assertFalse(compile_joint('navau sā tat paṭhati')['candidates']);self.assertEqual(compile_joint('navā navā navā navā sā tat paṭhati')['status'],'hold')
 def test_legacy(self):
    x=example();self.assertEqual(UnifiedGraph().evaluate(x)['candidates'],Old().evaluate(x)['candidates'])
 def test_questions(self):
    x=example();x['source']=x['source'].replace('sā tat paṭhati','navā sā navam tat paṭhati');x['entities'].append(dict(x['entities'][1],id='s2'));x['entities'].append(dict(x['entities'][2],version='2'));q=plan(x);self.assertEqual(len(q['remaining']),4);self.assertEqual(q['worst_case'],2)
    for first in q['options']:
        a=confirm_step(x,'s',[],first['answer'],KEY);p=resume(x,'s',[a],digest([a]),PUB);self.assertEqual(p['worst_case'],1)
        for second in p['options']:
            b=confirm_step(x,'s',[a['body']],second['answer'],KEY);records=[a,b];res=resume(x,'s',records,digest(records),PUB);self.assertEqual(res['status'],'confirmed_candidate');e=res['candidate']['events'][-1]
            for perm in (True,False,None):
                y=deepcopy(x);y['receipts']={digest(e):{'permission':perm}};z=resume(y,'s',records,digest(records),PUB);self.assertEqual(z['status'],'confirmed_candidate');self.assertEqual(z['candidate']['reviews'][-1]['disposition'],'review_ready' if perm is True else 'denied' if perm is False else 'hold')
            self.assertEqual(resume(x,'s',records,'bad',PUB)['status'],'reask');self.assertEqual(resume(x,'s',records[::-1],digest(records[::-1]),PUB)['status'],'reask');y=deepcopy(x);y['entities'][-1]['version']='3';self.assertEqual(resume(y,'s',records,digest(records),PUB)['status'],'reask')
 def test_replay(self):
    x=example();x['source']=x['source'].replace('sā tat paṭhati','navā sā navam tat paṭhati');r=issue(x,'s','h',KEY)
    for mode in ('full','scl_recipe','json_recipe'):
        w=encode(r,mode);self.assertEqual(receive(w,mode,x,'s','h',PUB),r)
        b=deepcopy(r);b['body']['review']['authorized']=True;b['signature']=sign(KEY,b['body'])
        with self.assertRaises(ValueError):receive(encode(b,mode),mode,x,'s','h',PUB)
        with self.assertRaises(ValueError):receive(w,mode,x,'s','bad',PUB)
