"""Release-gate mechanism tests, using synthetic signed packets, no actual approval."""
import copy, json, hashlib, tempfile, unittest
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from rc6 import release_gates as g

B=g.read(g.BASELINE);P=g.read(g.POLICY);C=B['commit']
def transcript(close=False,missing=False,skip=False):
    lines=[]
    for kind in ('rc5','rc6'):
        ids=B[kind+'_tests'][:]
        if missing and kind=='rc6':ids.pop()
        for i,t in enumerate(ids):lines.append(t+' ... '+("skipped 'mock'" if skip and kind=='rc6' and i==0 else 'ok'))
        lines.extend([f'Ran {len(ids)} tests in 1s','OK (skipped=1)' if skip and kind=='rc6' else 'OK'])
    for n in g.NATIVE:
        if n in g.HIST:lines.append('CERT36_HISTORICAL '+n)
        r=dict(B['native'][n])
        if close and n.endswith('_forced'):
            r['passed']+=r['failed'];r['failed']=0;r['status']='ok'
        lines.append(f"test result: {r['status']}. {r['passed']} passed; {r['failed']} failed; {r['ignored']} ignored; {r['measured']} measured; {r['filtered']} filtered out; finished in 0.01s")
        if n.endswith('_forced'):lines.append(f"CERT36_FORCED_STATUS {n.split('_')[0]} {0 if close else 101}")
    return '\n'.join(lines)+'\n'
def ci():
    r=dict(id=1,head_sha=C,head_branch='development/rc6-cert23',event='push',status='completed',conclusion='success')
    make=lambda name,steps:dict(name=name,run_id=1,status='completed',conclusion='success',steps=[dict(name=s,status='completed',conclusion='success') for s in steps])
    return r,[make('verify',['Run python -B verify_rc5_public.py']),make('rc6-development',[s+'operation' if s.endswith(' ') else s for s in g.STEPS])]
def status(r):return {x['id']:x['status'] for x in r['gates']}
def keys():
    roles={r for x in P['gates'] for r in x['required_reviewer_roles']}
    priv={r:Ed25519PrivateKey.generate() for r in roles}
    reviewers={r:dict(public_key=k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex(),roles=[r]) for r,k in priv.items()}
    return priv,reviewers
def packet(root,gate,priv,change=None):
    folder=root/gate['id'];folder.mkdir()
    artifacts={}
    for name in gate['required_artifacts']:
        p=folder/(name+'.txt');p.write_text('synthetic '+name)
        artifacts[name]=dict(path=p.name,sha256=g.sha(p))
    metrics={k:max(0,v['value']) for k,v in gate['metrics'].items() if v['op']!='eq_field'}
    metrics.update({k:metrics[v['value']] for k,v in gate['metrics'].items() if v['op']=='eq_field'})
    if change:metrics.update(change)
    body=dict(candidate=C,policy_sha256=g.sha(g.POLICY),gate=gate['id'],artifacts=artifacts,metrics=metrics)
    sigs={r:priv[r].sign(b'SCL-RC6-release-review-v1\x00'+g.canonical(body)).hex() for r in gate['required_reviewer_roles']}
    body['signatures']=sigs
    (folder/'packet.json').write_text(json.dumps(body))
    return body,folder
class ReleaseGates(unittest.TestCase):
    def ev(self,t=None,**kw):
        r,j=ci();return g.evaluate(C,t or transcript(),r,j,**kw)
    def test_baseline_identities(self):
        self.assertEqual((len(B['rc5_tests']),len(B['rc6_tests'])),(419,422))
        r=self.ev();self.assertEqual(status(r)['RG01'],'passed_machine_checks')
        self.assertEqual(status(r)['RG02'],'passed_machine_checks')
        self.assertEqual(status(r)['RG03'],'failed');self.assertFalse(r['release_ready'])
    def test_deleted_python_test(self):
        self.assertEqual(status(self.ev(transcript(missing=True)))['RG02'],'failed')
    def test_skipped_test(self):
        self.assertEqual(status(self.ev(transcript(skip=True)))['RG02'],'failed')
    def test_missing_result(self):
        t=transcript().replace('CERT36_HISTORICAL cert10\n','')
        self.assertEqual(status(self.ev(t))['RG02'],'invalid_evidence')
    def test_duplicate_test(self):
        t=transcript();t=t.splitlines()[0]+'\n'+t
        self.assertEqual(status(self.ev(t))['RG01'],'invalid_evidence')
    def test_forced_green_counts_not_enough(self):
        self.assertEqual(status(self.ev(transcript(close=True)))['RG03'],'review_required')
    def test_forced_timeout(self):
        t=transcript(close=True).replace('CERT36_FORCED_STATUS vedic 0','CERT36_FORCED_STATUS vedic 124')
        self.assertEqual(status(self.ev(t))['RG03'],'failed')
    def test_native_count_drop(self):
        t=transcript().replace('1320 passed; 0 failed; 37 ignored','1319 passed; 0 failed; 38 ignored')
        self.assertEqual(status(self.ev(t))['RG02'],'failed')
    def test_stale_run(self):
        r,j=ci();r['head_sha']='0'*40
        self.assertEqual(status(g.evaluate(C,transcript(),r,j))['RG01'],'invalid_evidence')
    def test_wrong_run_job(self):
        r,j=ci();j[0]['run_id']=2
        self.assertEqual(status(g.evaluate(C,transcript(),r,j))['RG01'],'invalid_evidence')
    def test_missing_ci_step(self):
        r,j=ci();j[1]['steps'].pop()
        self.assertEqual(status(g.evaluate(C,transcript(),r,j))['RG02'],'invalid_evidence')
    def test_hash_and_signature(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);priv,trust=keys()
            body,folder=packet(root,P['gates'][3],priv)
            self.assertEqual(status(self.ev(review_dir=root,reviewers=trust))['RG04'],'approved_review')
            self.assertEqual(status(self.ev(review_dir=root))['RG04'],'review_required')
            (folder/'trace_replay.txt').write_text('tampered')
            self.assertEqual(status(self.ev(review_dir=root,reviewers=trust))['RG04'],'invalid_evidence')
    def test_bad_signature(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);priv,trust=keys();body,folder=packet(root,P['gates'][3],priv)
            body['signatures']['technical_independent']='0'*128
            (folder/'packet.json').write_text(json.dumps(body))
            self.assertEqual(status(self.ev(review_dir=root,reviewers=trust))['RG04'],'invalid_evidence')
    def test_failed_metrics_even_signed(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);priv,trust=keys();packet(root,P['gates'][3],priv,{'missing_ids':1})
            self.assertEqual(status(self.ev(review_dir=root,reviewers=trust))['RG04'],'failed')
    def test_wrong_candidate_packet(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);priv,trust=keys();body,folder=packet(root,P['gates'][3],priv)
            body['candidate']='1'*40;(folder/'packet.json').write_text(json.dumps(body))
            self.assertEqual(status(self.ev(review_dir=root,reviewers=trust))['RG04'],'invalid_evidence')
    def test_dependency_cannot_be_bypassed(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);priv,trust=keys();packet(root,P['gates'][4],priv)
            self.assertEqual(status(self.ev(review_dir=root,reviewers=trust))['RG05'],'blocked_dependencies')
    def test_distinct_independent_roles(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);priv,trust=keys();body,folder=packet(root,P['gates'][6],priv)
            body['signatures'].pop('english_linguist');(folder/'packet.json').write_text(json.dumps(body))
            self.assertEqual(status(self.ev(review_dir=root,reviewers=trust))['RG07'],'review_required')
    def test_anchored_trust(self):
        with tempfile.TemporaryDirectory() as d:
            _,trust=keys();p=Path(d)/'trust.json';p.write_text(json.dumps(dict(schema='scl.rc6.reviewer-trust/1',reviewers=trust)))
            self.assertEqual(g.load_trust(p,g.sha(p)),trust)
            with self.assertRaises(ValueError):g.load_trust(p,'0'*64)
    def test_synthetic_all_gates_and_no_publication(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);priv,trust=keys()
            for gate in P['gates']:
                if gate['required_reviewer_roles']:packet(root,gate,priv)
            r=self.ev(transcript(close=True),review_dir=root,reviewers=trust)
            self.assertTrue(r['release_ready'],r['gates']);self.assertFalse(r['publication_authorized'])
            self.assertFalse(self.ev(transcript(close=False),review_dir=root,reviewers=trust)['release_ready'])
    def test_counts_not_boolean(self):
        with self.assertRaises(ValueError):g.check_metrics({'count':True},{'count':dict(op='eq',value=1)})
    def test_initial_ledger_exact_and_duplicate(self):
        from rc6.g1_registry import read_tsv
        import csv
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'ledger.csv'
            ids=[r['code'] for r in read_tsv('sutrapatha.tsv')]
            fields=['rule_id','full_certified']+[f'cert{i}_combined_native_evidence' for i in range(32,41)]
            def write(ids):
                with p.open('w',newline='') as f:
                    w=csv.writer(f);w.writerow(fields)
                    w.writerows([i,'False']+['True']*9 for i in ids)
            write(ids);r=g.audit_initial_ledger(p)
            self.assertEqual(r['historical_initial_evidence_ids'],3983)
            self.assertFalse(r['current_trace_replay_complete'])
            write(ids[:-1]+[ids[0]])
            with self.assertRaises(ValueError):g.audit_initial_ledger(p)
    def test_clean_ci(self):
        t=transcript();self.assertEqual(g.clean_ci('noise\n'+ '\n'.join('2026-12-23T00:00:00Z '+x for x in t.splitlines())),t)
if __name__=='__main__':unittest.main()
