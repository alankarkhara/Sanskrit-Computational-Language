"""Frozen developer evaluation plus adversarial context and routing controls."""
import json
import unittest
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
from rc5 import runtime as old
from rc6 import runtime as new
from rc6.review import Document
from rc6.workflow import Person
from rc6.contextual_workflow import SCHEMA

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'research/rc6/cert95/frozen-evaluation.json'
SESSION='cert95'; SNAPSHOT='frozen'

def fixture():
    f=json.loads(FIXTURE.read_text())
    ds=[Document(k,l,tuple(a),d,v,(),'fixture:'+k) for k,l,a,d,v in f['documents']]
    ps=[Person(k,l,tuple(a),'fixture:'+k) for k,l,a in f['people']]
    return f,ds,ps

def packet(source,ds,ps):
    return dict(language='english',source=source,
                context=new.context_descriptor(ds,ps,session=SESSION,snapshot=SNAPSHOT))

def roles(step):
    return [step['action'],step['actor']['id'],step['object']['id'],
            (step['recipient'] or {}).get('id'),step['after_step']]

def replay():
    f,ds,ps=fixture(); rows=[]
    for ident,source,expected,meaning in f['cases']:
        p=packet(source,ds,ps);before=deepcopy(p)
        a=[];b=[]
        x=old.interpret_prose(p,lambda *args:a.append(args) or 'recorded')
        y=new.interpret_unified_prose(p,lambda *args:b.append(args) or 'recorded',
                                     ds,ps,session=SESSION,snapshot=SNAPSHOT)
        r=y['report'];c=r['contextual_review'] or {}
        status='ready' if r['route']=='rc6_contextual_review' else 'clarify' if c.get('status')=='needs_clarification' else 'fallback'
        assert p==before and r['source']==source and r['rc5_report']==x['report'],ident
        assert not any(r[k] for k in ('authorized','executed','execution_eligible')),ident
        assert status==expected,(ident,status,expected)
        if expected=='ready':
            assert not y['backend_called'] and x['backend_called'],ident
            assert [roles(s) for s in c['steps']]==meaning,ident
            assert new.verify_contextual_workflow(r['wire'],p,ds,ps,session=SESSION,snapshot=SNAPSHOT),ident
            chunks=[]
            for s in c['steps']:
                if s['connector']:chunks.append(s['connector'])
                chunks.append(s['source_span'])
                for span in s['role_spans'].values():
                    assert source[span['start']:span['end']]==span['text'],ident
            assert ''.join(s['text'] for s in chunks)==source,ident
            for left,right in zip(chunks,chunks[1:]):assert left['end']==right['start'],ident
        else:
            assert y['backend_called'] and a==b and b[0][0]==source and not r['wire'],ident
        rows.append(dict(id=ident,expected=expected,actual=status,legacy_mode=x['report']['mode'],
                         exact_fallback=(a==b) if y['backend_called'] else None,
                         questions=c.get('questions',[]),steps=c.get('steps',[]) if status=='ready' else []))
    return rows

class Cert95(unittest.TestCase):
    def setUp(self):
        _,self.ds,self.ps=fixture()
        self.p=packet('Nora, please read the brief version 2.',self.ds,self.ps)
    def compile(self,p=None,ds=None,ps=None,**kw):
        return new.compile_contextual_workflow(self.p if p is None else p,
                    self.ds if ds is None else ds,self.ps if ps is None else ps,
                    **dict(session=SESSION,snapshot=SNAPSHOT,**kw))
    def test_frozen_evaluation(self):
        rows=replay()
        self.assertEqual(len(rows),30)
        self.assertEqual(sum(r['actual']=='ready' for r in rows),12)
    def test_context_mutation_not_compiled(self):
        for field,value in [('snapshot','different'),('session','other'),('inventory_digest','fake'),('schema','other')]:
            p=deepcopy(self.p);p['context']['rc6_context'][field]=value
            self.assertIsNone(self.compile(p)['wire'])
        p=deepcopy(self.p);p['context']['workplace_facts']='Use a different version.'
        self.assertIsNone(self.compile(p)['wire'])
        self.assertIsNone(self.compile(ds=self.ds[:-1])['wire'])
        self.assertIsNone(self.compile(ds=[replace(self.ds[0],provenance='changed'),*self.ds[1:]])['wire'])
    def test_wire_integrity(self):
        w=self.compile()['wire'];self.assertTrue(w)
        def verify(wire,p=self.p):
            return new.verify_contextual_workflow(wire,p,self.ds,self.ps,session=SESSION,snapshot=SNAPSHOT)
        self.assertIsNotNone(verify(w))
        self.assertIsNone(verify(w.replace('brief2','brief1')))
        p=deepcopy(self.p);p['source']=p['source'].replace('2','1')
        self.assertIsNone(verify(w,p))
        self.assertIsNone(verify(w+' '))
    def test_role_and_scope(self):
        p=packet('If Amina approves this step, Nora, email the agenda to Liam. Separately, Liam, review the ledger.',self.ds,self.ps)
        r=self.compile(p);s,t=r['steps']
        self.assertEqual(s['guard']['scope'],[1]);self.assertEqual(s['guard']['by']['id'],'amina')
        self.assertEqual(s['guard']['state'],'unverified')
        self.assertIsNone(t['guard']);self.assertIsNone(t['after_step'])
        self.assertEqual(t['connector']['kind'],'separately')
        p=packet('Nora, read the ledger before 2027-02-10T11:00:00Z.',self.ds,self.ps)
        self.assertEqual(self.compile(p)['steps'][0]['time'],dict(kind='before',value='2027-02-10T11:00:00Z'))
    def test_ambiguity_propagation(self):
        p=packet('Nora, read the brief. Then Liam, review it.',self.ds,self.ps)
        r=self.compile(p)
        self.assertIsNone(r['wire']);self.assertEqual(r['status'],'needs_clarification')
        self.assertEqual({x['id'] for x in r['questions'][0]['options']},{'brief1','brief2'})
        self.assertIsNone(r['steps'][1]['object'])
    def test_no_alias_can_swallow_structure(self):
        ds=self.ds+[Document('bad','Ambiguous conjunction',('ledger and agenda',),'','',(),'fixture:bad')]
        p=packet('Nora, read the ledger and agenda.',ds,self.ps)
        self.assertIsNone(self.compile(p,ds)['wire'])
    def test_verifier_failure_exact_fallback(self):
        calls=[]
        with patch('rc6.unified_prose.verify_contextual_workflow',return_value=None):
            r=new.interpret_unified_prose(self.p,lambda *a:calls.append(a),self.ds,self.ps,session=SESSION,snapshot=SNAPSHOT)
        self.assertTrue(r['backend_called']);self.assertEqual(calls[0][0],self.p['source'])
        self.assertIsNone(r['report']['wire'])
    def test_competing_profile_no_promotion(self):
        from rc6.alankar48 import compile_document_v2
        review=compile_document_v2(self.p,self.ds,self.ps,session=SESSION,snapshot=SNAPSHOT)
        review['extended']['review']['candidates']=[{'meaning':'conflict'}]
        with patch('rc6.unified_prose.compile_document_v2',return_value=review):
            r=new.analyze_unified_prose(self.p,self.ds,self.ps,session=SESSION,snapshot=SNAPSHOT)
        self.assertEqual(r['route'],'ordinary_fallback');self.assertIsNone(r['wire'])
    def test_inventory_validation(self):
        for d in (self.ds+[self.ds[0]],self.ds+[replace(self.ds[0],key='other',weekday='later')]):
            with self.assertRaises(ValueError):new.context_descriptor(d,self.ps,session=SESSION,snapshot=SNAPSHOT)
    def test_unrestricted_untouched(self):
        for text in ('','🌱 नमस्ते','x'*16385,'Could Nora read the brief?'):
            p=packet(text,self.ds,self.ps);a=[];b=[]
            old.interpret_prose(p,lambda *args:a.append(args))
            new.interpret_unified_prose(p,lambda *args:b.append(args),self.ds,self.ps,session=SESSION,snapshot=SNAPSHOT)
            self.assertEqual(a,b)
    def test_api_identity(self):
        for name in old.__all__:self.assertIs(getattr(old,name),getattr(new,name))
