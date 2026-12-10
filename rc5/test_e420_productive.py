import unittest
from itertools import permutations,product
from rc5.e420_productive import *
from rc5.test_e419_subordinate import fixture, KEY, PUB

def sample():
    x=fixture();x['source']='e1: śiṣyaḥ patram likhati.'
    x['entities'] += [dict(id='student',version='1',kind='person',lemma='śiṣya',name='Student',pronoun='he'),dict(id='letter',version='1',kind='object',lemma='patra',name='Letter',pronoun='it')]
    x['predicates']['compose']=['actor','object']
    # New predicate root not in inherited PRED; use a separately declared prepared stem.
    x['lexicon']={'nouns':{'śiṣya':'a_m','patra':'a_n'},'adjectives':['śubha'],'verbs':[{'root':'rac','predicate':'compose','stems':{'active':{'present':'racaya','future':'racayiṣya'}},'roles':{'kartā':'prathamā','karma':'dvitīyā'},'nonfinite':{'tumun':'racayi','ktvā':'racayi'}}]}
    x['source']='e1: śiṣyaḥ patram racayati.';return x

class Tests(unittest.TestCase):
    def test_permutations(self):
        x=sample();g=ProductiveGraph()
        for p in permutations(['śiṣyaḥ','patram','śubham','racayati']):
            x['source']='e1: '+' '.join(p)+'.';r=g.evaluate(x);self.assertEqual(r['status'],'single',r)
            e=r['candidates'][0]['events'][0];self.assertEqual(e['roles'],{'actor':[['student','1']],'object':[['letter','1']]});self.assertEqual(e['grammar']['modifiers'][0]['target'],'role:karma')
    def test_number_and_inventory(self):
        x=sample();lex=Lexicon(x['lexicon']);self.assertEqual({r['surface'] for r in lex.inventory if r['system']=='laṭ' and r['puruṣa']=='prathama'},{'racayati','racayataḥ','racayanti'})
        self.assertIn('racayiṣyati',{r['surface'] for r in lex.inventory});self.assertFalse(lex.compile('śiṣyaḥ patram racayiṣyati')['candidates'])
        for k in range(1,5):
            y=sample();y['entities'] += [dict(y['entities'][-2],id='s'+str(i)) for i in range(k-1)]
            for noun,verb,expected in [('śiṣyaḥ','racayati',k),('śiṣyau','racayataḥ',k*(k-1)//2),('śiṣyāḥ','racayanti',sum(1 for j in range(1<<k) if j.bit_count()>=3))]:
                y['source']=f'e1: {noun} patram {verb}.';self.assertEqual(len(ProductiveGraph().evaluate(y)['candidates']),expected)
    def test_discourse(self):
        x=sample();x['source']+='\ne2: saḥ tat racayati.';x['entities'].append(dict(x['entities'][-1],version='2'));r=ProductiveGraph().evaluate(x);self.assertEqual(len(r['candidates']),2)
        for c in r['candidates']:self.assertEqual(c['events'][0]['roles'],c['events'][1]['roles'])
    def test_subordinate(self):
        x=sample();x['source']='e1: śiṣyaḥ patram racayitum gacchati.';r=ProductiveGraph().evaluate(x);self.assertEqual(r['status'],'single',r);sub=r['candidates'][0]['events'][0]['subordinate_actions'][0];self.assertEqual(sub['predicate'],'compose');self.assertEqual(sub['roles']['object'],[['letter','1']])
        x['source']=x['source'].replace('racayitum','racayitvā');r=ProductiveGraph().evaluate(x);e=r['candidates'][0]['events'][0];sid=r['candidates'][0]['reviews'][0]['subordinate_reviews'][0]['subordinate_digest']
        for p,c in product((True,False,None),repeat=2):
            x['receipts']={digest(e):{'permission':p},sid:{'completed':c}};r=ProductiveGraph().evaluate(x);self.assertEqual(r['candidates'][0]['reviews'][0]['disposition'],'denied' if p is False else 'review_ready' if p is True and c is True else 'hold')
    def test_invalid(self):
        x=sample();x['source']='e1: śiṣyau patram racayati.';self.assertFalse(ProductiveGraph().evaluate(x)['candidates']);x=sample();x['predicates']['compose']=['actor'];self.assertEqual(ProductiveGraph().evaluate(x)['status'],'hold');x=sample();x['lexicon']['verbs'][0]['stems']={'active':{'present':'bad'}};self.assertEqual(ProductiveGraph().evaluate(x)['status'],'unsupported')
    def test_signed(self):
        x=sample();r=issue(x,'s','h',KEY)
        for mode in ('full','scl_recipe','json_recipe'):
            w=encode(r,mode);self.assertEqual(receive(w,mode,x,'s','h',PUB),r)
            y=deepcopy(x);y['lexicon']['verbs'][0]['stems']['active']['future']='raciṣya'
            with self.assertRaises(ValueError):receive(w,mode,y,'s','h',PUB)
            bad=deepcopy(r);bad['body']['review']['authorized']=True;bad['signature']=sign(KEY,bad['body'])
            with self.assertRaises(ValueError):receive(encode(bad,mode),mode,x,'s','h',PUB)
    def test_legacy(self):
        from rc5.e419_subordinate import SubordinateGraph
        x=fixture();y=deepcopy(x);y['lexicon']={'nouns':{},'adjectives':[],'verbs':[]};self.assertEqual(ProductiveGraph().evaluate(y)['candidates'],SubordinateGraph().evaluate(x)['candidates'])
    def test_workflow_vocabulary(self):
        x=sample();x['lexicon']['verbs'] += [dict(root='iṣ',predicate='send',stems={'active':{'present':'preṣaya','future':'preṣayiṣya'}},roles={'kartā':'prathamā','karma':'dvitīyā','sampradāna':'caturthī'},nonfinite={}),dict(root='mud',predicate='approve',stems={'active':{'present':'anumodaya'}},roles={'kartā':'prathamā','karma':'dvitīyā'},nonfinite={})];x['predicates'].update(send=['actor','object','recipient'],approve=['actor','object']);x['source']='e1: śiṣyaḥ patram sītāyai preṣayati.\ne2: yadā e1 sampanna tadā sā tat anumodayati.'
        r=ProductiveGraph().evaluate(x);self.assertEqual(r['status'],'single',r);a,b=r['candidates'][0]['events'];self.assertEqual(a['roles']['recipient'],b['roles']['actor']);self.assertEqual(a['roles']['object'],b['roles']['object']);self.assertEqual(b['guard'],{'completed':digest(a)})
        g=ProductiveGraph()
        for p,c in product((True,False,None),repeat=2):
            x['receipts']={digest(b):{'permission':p},digest(a):{'completed':c}};r=g.evaluate(x);self.assertEqual(r,ProductiveGraph().evaluate(x));self.assertEqual(r['candidates'][0]['reviews'][1]['disposition'],'denied' if p is False else 'review_ready' if p is True and c is True else 'hold')
        self.assertEqual(g.counts['productive_discourse'],1)
    def test_implicit_new_verb(self):
        x=sample();x['source']+='\ne2: tat racayati.';r=ProductiveGraph().evaluate(x);self.assertEqual(r['status'],'single',r);a,b=r['candidates'][0]['events'];self.assertTrue(b['grammar']['base']['roles']['kartā']['implicit']);self.assertEqual(a['roles'],b['roles'])
    def test_math_label(self):
        x=sample();x['lexicon']['nouns']['guṇana']='a_n';x['lexicon']['verbs'].append(dict(root='gaṇ',predicate='calculate',stems={'active':{'present':'gaṇaya'}},roles={'kartā':'prathamā','karma':'dvitīyā'},nonfinite={}));x['predicates']['calculate']=['actor','object'];x['entities'].append(dict(id='math',version='1',kind='object',lemma='guṇana',name='Multiplication task',pronoun='it'));x['source']='e1: śiṣyaḥ guṇanam gaṇayati.';r=ProductiveGraph().evaluate(x);self.assertEqual(r['status'],'single',r);self.assertEqual(r['candidates'][0]['events'][0]['roles']['object'],[['math','1']]);self.assertFalse(r['executed'])
