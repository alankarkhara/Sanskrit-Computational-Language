"""Frozen controls plus scope, time and context adversarial regression."""
import json
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from rc5 import runtime as old
from rc6 import runtime as new
from rc6.test_cert95 import fixture,SESSION,SNAPSHOT

ROOT=Path(__file__).resolve().parents[1]
FROZEN=ROOT/'research/rc6/cert96/frozen-evaluation.json'

def setup():
    _,ds,ps=fixture();f=json.loads(FROZEN.read_text())
    opts=dict(session=SESSION,snapshot=SNAPSHOT,clock=f['clock'],zone=f['zone'])
    return f,ds,ps,opts

def packet(s,ds,ps,opts):
    return dict(language='english',source=s,context=new.context_descriptor_v2(ds,ps,**opts))

def replay():
    f,ds,ps,opts=setup();rows=[]
    for ident,source,expected,force,dependency in f['cases']:
        p=packet(source,ds,ps,opts);before=deepcopy(p);a=[];b=[];v1=[]
        x=old.interpret_prose(p,lambda *args:a.append(args) or 'recorded')
        # Compare actual CW1 with the same explicit inventory/snapshot but
        # its own context descriptor. This is a capability comparison, not
        # identical context transport between CW1 and CW2.
        p1=dict(language='english',source=source,context=new.context_descriptor(ds,ps,session=SESSION,snapshot=SNAPSHOT))
        c1=new.compile_contextual_workflow(p1,ds,ps,session=SESSION,snapshot=SNAPSHOT)
        y=new.interpret_unified_prose(p,lambda *args:b.append(args) or 'recorded',ds,ps,**opts)
        r=y['report'];c=r['contextual_review'] or {}
        status='ready' if r['route']=='rc6_contextual_review' else 'clarify' if c.get('status')=='needs_clarification' else 'fallback'
        assert p==before and r['source']==source and r['rc5_report']==x['report'],ident
        assert not any(r[k] for k in ('authorized','executed','execution_eligible')),ident
        assert status==expected,(ident,status,expected)
        if expected=='ready':
            assert not y['backend_called'] and x['backend_called'],ident
            assert [s['speech_act'] for s in c['steps']]==force,ident
            assert [s['after_step'] for s in c['steps']]==dependency,ident
            assert new.verify_contextual_workflow_v2(r['wire'],p,ds,ps,**opts),ident
            chunks=[c['global_guard']['source_span']] if c['global_guard'] else []
            for s in c['steps']:
                if s['connector']:chunks.append(s['connector'])
                chunks.append(s['source_span'])
                for span in s['role_spans'].values():
                    assert source[span['start']:span['end']]==span['text'],ident
            assert ''.join(s['text'] for s in chunks)==source,ident
            for l,h in zip(chunks,chunks[1:]):assert l['end']==h['start'],ident
        else:
            assert y['backend_called'] and a==b and b[0][0]==source and not r['wire'],ident
        rows.append(dict(id=ident,expected=expected,actual=status,legacy_mode=x['report']['mode'],
                         cw1_status=c1['status'],exact_fallback=(a==b) if y['backend_called'] else None,
                         questions=c.get('questions',[]),steps=c.get('steps',[]) if status=='ready' else [],
                         global_guard=c.get('global_guard')))
    return rows

class Cert96(unittest.TestCase):
    def setUp(self):
        _,self.ds,self.ps,self.opts=setup()
    def compile(self,s,**change):
        opts=dict(self.opts,**change)
        return new.compile_contextual_workflow_v2(packet(s,self.ds,self.ps,opts),self.ds,self.ps,**opts)
    def test_frozen(self):
        rows=replay();self.assertEqual(len(rows),34)
        self.assertEqual(sum(r['actual']=='ready' for r in rows),16)
    def test_nested_guard_scopes(self):
        r=self.compile('If Amina approves all steps, if Liam approves this step, Nora, read the ledger. Then Amina, review it.')
        self.assertEqual(r['global_guard']['scope'],[1,2]);self.assertEqual(r['global_guard']['by']['id'],'amina')
        s,t=r['steps'];self.assertEqual(s['guards'][0]['scope'],[1]);self.assertEqual(s['guards'][0]['by']['id'],'liam')
        self.assertEqual(t['guards'],[]);self.assertEqual(s['guards'][0]['state'],'unverified')
        r=self.compile('If Amina approves this step, if Liam approves this step, Nora, read the ledger.')
        self.assertEqual([g['by']['id'] for g in r['steps'][0]['guards']],['amina','liam'])
    def test_relative_clock_and_dst(self):
        r=self.compile('Nora, read the ledger before 17:00 tomorrow.')
        self.assertEqual(r['steps'][0]['time']['value'],'2027-02-12T00:00:00Z')
        r=self.compile('Nora, read the ledger at 15:30 today.')
        self.assertEqual(r['steps'][0]['time']['value'],'2027-02-10T22:30:00Z')
        for clock,local in [('2027-03-14T05:00:00Z','02:30'),('2027-11-07T04:00:00Z','01:30')]:
            r=self.compile(f'Nora, read the ledger at {local} today.',clock=clock,zone='America/New_York')
            self.assertEqual(r['status'],'needs_clarification');self.assertIsNone(r['wire'])
    def test_conflict_and_order(self):
        r=self.compile('Nora, email the ledger to Liam. Separately, Nora, do not email the ledger to Liam.')
        self.assertEqual(r['questions'][0]['reason'],'possible_prohibition_conflict')
        r=self.compile('Nora, read the ledger at 2027-02-10T15:00:00-08:00. Then Liam, review it before 14:00 today.')
        self.assertEqual(r['questions'][0]['reason'],'possible_temporal_dependency_conflict')
        self.assertIsNone(r['wire'])
    def test_explicit_reference(self):
        r=self.compile('Nora, read the brief version 2. Separately, Liam, review the agenda. Then Amina, read the document from step 1.')
        self.assertEqual(r['steps'][2]['object']['id'],'brief2')
        self.assertEqual(r['steps'][2]['object_antecedent'],1);self.assertEqual(r['steps'][2]['after_step'],2)
    def test_host_clock_required_and_context_tamper(self):
        p=packet('Nora, read the ledger at 15:30 today.',self.ds,self.ps,self.opts)
        r=new.compile_contextual_workflow_v2(p,self.ds,self.ps,**self.opts)
        self.assertTrue(r['wire'])
        for changed in (dict(clock=None),dict(clock='2027-02-11T19:00:00Z'),dict(zone='UTC')):
            kw=dict(self.opts,**changed)
            self.assertIsNone(new.verify_contextual_workflow_v2(r['wire'],p,self.ds,self.ps,**kw))
        self.assertIsNone(new.verify_contextual_workflow_v2(r['wire']+' ',p,self.ds,self.ps,**self.opts))
        p['context']['other']='unknown'
        self.assertIsNone(new.compile_contextual_workflow_v2(p,self.ds,self.ps,**self.opts)['wire'])
    def test_supported_old_context(self):
        from rc6.test_cert95 import replay as v1
        self.assertEqual(sum(r['actual']=='ready' for r in v1()),12)
    def test_gateway_wire_verification_failure(self):
        p=packet('Nora, read the ledger at 15:30 today.',self.ds,self.ps,self.opts);a=[];b=[]
        old.interpret_prose(p,lambda *args:a.append(args))
        with patch('rc6.unified_prose.verify_contextual_workflow_v2',return_value=None):
            r=new.interpret_unified_prose(p,lambda *args:b.append(args),self.ds,self.ps,**self.opts)
        self.assertEqual(a,b);self.assertIsNone(r['report']['wire'])
    def test_same_rc5_api(self):
        for name in old.__all__:self.assertIs(getattr(old,name),getattr(new,name))
