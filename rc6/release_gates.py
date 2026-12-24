"""Release acceptance audit, separate from runtime and execution authority.

Consumes a trusted-collector CI transcript, metadata, frozen baseline and
optional hash-checked review packets. Requires externally established reviewer independence and pinned public keys;
does not authorize publication. Missing/stale/malformed evidence fails closed.
"""
import argparse, csv, hashlib, json, math, re
from collections import Counter
from itertools import product
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'research/rc6/cert49'
POLICY=DATA/'release-gates.json'
BASELINE=DATA/'ci-baseline.json'
ADDITIVE=ROOT/'research/rc6/cert84/additive-suites.json'
ADDITIVE_STEPS={'cert71':'Verify CERT71 source-conditioned native alternatives','cert72':'Verify CERT72 source-separated sandhi profiles','cert76':'CERT76 source-scoped forced Kashika verification','cert82':'CERT82 bounded historical inflection unit tests','cert83':'CERT83 bounded historical inflection unit tests'}
HEX=re.compile(r'[0-9a-f]{40}')
SHA=re.compile(r'[0-9a-f]{64}')
PYTEST=re.compile(r'(test_\S+ \(.+\)) \.\.\. (.+)')
PYCOUNT=re.compile(r'Ran (\d+) tests in .+')
RUST=re.compile(r'test result: (ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out;.*')
HIST=[f'cert{i}' for i in range(6,24)]
NATIVE=[f'cert{i}' for i in range(34,41)]+['cert24','cert25']+HIST+['supplemental','kashika_enabled','kashika_forced','vedic_forced']
STEPS=['Check candidate source integrity and historical compatibility','Test RC5 compatibility and RC6 candidate','Build native RC6 research engine','Replay CERT33 source fixtures on freshly built native engine','Run RC6 Python regression with native backend','Run CERT24 and CERT25 native tests','Re-run enabled historical native grammar suites','Diagnostic forced Kashika and Vedic suites (known outstanding failures)','Extract exact historical native evidence for remaining IDs']+[f'CERT{i} ' for i in range(34,41)]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf8'))
def require(value,message):
    if not value:raise ValueError(message)
def clean_ci(raw):
    """Normalize a GitHub Actions log; keep complete test identities and summaries."""
    rows=[]
    for line in raw.splitlines():
        t=re.sub(r'\x1b\[[0-9;]*m','',re.sub(r'^\S+Z ','',line))
        if (PYTEST.fullmatch(t) or PYCOUNT.fullmatch(t) or re.match(r'^(OK|FAILED)(?:\s|\(|$)',t)
                or RUST.fullmatch(t) or re.fullmatch(r'CERT36_HISTORICAL cert\d+',t)
                or re.fullmatch(r'CERT36_FORCED_STATUS (?:kashika|vedic) \d+',t)):
            rows.append(t)
    return '\n'.join(rows)+'\n'
def parse_ci(transcript):
    py=[];tests={};pending=None;rust=[];markers=[];forced={}
    for line in transcript.splitlines():
        m=PYTEST.fullmatch(line)
        if m:
            require(pending is None and m[1] not in tests,'duplicate or unclosed Python test')
            tests[m[1]]=m[2];continue
        m=PYCOUNT.fullmatch(line)
        if m:
            require(pending is None and len(tests)==int(m[1]),'Python test identity/count mismatch')
            pending=int(m[1]);continue
        if re.match(r'^(OK|FAILED)(?:\s|\(|$)',line):
            require(pending is not None,'unexpected Python summary')
            py.append(dict(total=pending,tests=tests,summary=line));tests={};pending=None;continue
        m=RUST.fullmatch(line)
        if m:
            rust.append(dict(zip(('status','passed','failed','ignored','measured','filtered'),[m[1]]+[int(m[i]) for i in range(2,7)])));continue
        m=re.fullmatch(r'CERT36_HISTORICAL (cert\d+)',line)
        if m:markers.append((m[1],len(rust)));continue
        m=re.fullmatch(r'CERT36_FORCED_STATUS (kashika|vedic) (\d+)',line)
        if m:
            require(m[1] not in forced,'duplicate forced status');forced[m[1]]=(int(m[2]),len(rust));continue
        raise ValueError('unrecognized transcript row')
    require(pending is None and not tests and len(py)>=2,'incomplete Python suites')
    registered=read(ADDITIVE)
    extra={}
    for suite in py[2:]:
        identities=set(suite['tests'])
        matches=[name for name,ids in registered.items() if set(ids)==identities]
        require(len(matches)==1 and matches[0] not in extra,'unregistered or duplicate additive Python suite')
        extra[matches[0]]=suite
    require(list(extra)==[name for name in registered if name in extra],'additive suite order mismatch')
    require(len(rust)==len(NATIVE),'missing or unexpected native suite')
    require(markers==[(n,9+i) for i,n in enumerate(HIST)],'historical native suite order mismatch')
    require(set(forced)=={'kashika','vedic'} and forced['kashika'][1]==len(NATIVE)-1 and forced['vedic'][1]==len(NATIVE),'missing or misordered forced exits')
    return dict(rc5=py[0],rc6=py[1],additive=extra,native=dict(zip(NATIVE,rust)),forced_exits={k:v[0] for k,v in forced.items()})
def success_step(job,prefix):
    hits=[x for x in job['steps'] if x['name'].startswith(prefix)]
    return len(hits)==1 and hits[0]['status']=='completed' and hits[0]['conclusion']=='success'
def verify_run(candidate,run,jobs):
    require(HEX.fullmatch(candidate) and run['head_sha']==candidate,'candidate mismatch')
    require(run['status']=='completed' and run['conclusion']=='success' and run['event']=='push' and run['head_branch']=='development/rc6-cert23','not a successful completed development push run')
    require(len(jobs)==2 and {j['name'] for j in jobs}=={'verify','rc6-development'},'wrong CI job set')
    require(all(j['run_id']==run['id'] and j['status']=='completed' and j['conclusion']=='success' for j in jobs),'wrong/incomplete CI jobs')
    by={j['name']:j for j in jobs}
    require(success_step(by['verify'],'Run python -B verify_rc5_public.py'),'public verification missing')
    require(all(success_step(by['rc6-development'],s) for s in STEPS),'required native/source/compatibility step missing')
    return True
def python_ok(observed,baseline):
    return (observed['summary']=='OK' and all(v=='ok' for v in observed['tests'].values())
            and set(baseline)<=set(observed['tests']))
def native_ok(observed,baseline):
    return all(x['status']=='ok' and x['failed']==x['filtered']==x['measured']==0
               and x['passed']>=baseline[n]['passed'] and x['ignored']<=baseline[n]['ignored']
               for n,x in observed.items() if not n.endswith('_forced'))
def forced_ok(observed,exits,baseline):
    return all(exits[n]==0 and observed[n+'_forced']['status']=='ok' and
        observed[n+'_forced']['failed']==observed[n+'_forced']['ignored']==observed[n+'_forced']['filtered']==observed[n+'_forced']['measured']==0
        and observed[n+'_forced']['passed']>=baseline[n+'_forced']['passed']+baseline[n+'_forced']['failed']
        for n in ('kashika','vedic'))
def check_metrics(metrics,criteria):
    if set(metrics)!=set(criteria):raise ValueError('metric schema mismatch')
    failures=[]
    for name,rule in criteria.items():
        actual=metrics[name]
        if not isinstance(actual,(int,float)) or isinstance(actual,bool) or not math.isfinite(actual):
            raise ValueError('invalid metric '+name)
        if name.endswith('_pp'):
            require(-100<=actual<=100,'percentage point range')
        else:require(type(actual) is int and actual>=0,'counts must be nonnegative integers')
        op,value=rule['op'],rule['value']
        if op=='eq_field':value=metrics[value];op='eq'
        if not {'eq':lambda:actual==value,'ge':lambda:actual>=value,'le':lambda:actual<=value}[op]():
            failures.append(name)
    return failures
def check_review(packet,gate,candidate,policy_digest,folder):
    """Hash-check named review evidence. Passing metrics never proves authorship
    or review independence; external acceptance is deliberately required."""
    require(packet['candidate']==candidate and packet['policy_sha256']==policy_digest and packet['gate']==gate['id'],'stale review evidence')
    files=packet['artifacts']
    require(set(files)==set(gate['required_artifacts']),'missing/extra review artifacts')
    used=set()
    for rec in files.values():
        require(isinstance(rec,dict) and set(rec)=={'path','sha256'},'invalid artifact reference')
        p=(folder/rec['path']).resolve()
        require(p.is_relative_to(folder.resolve()) and p.is_file() and p not in used and p.stat().st_size>0,'unavailable, empty, duplicate or escaped artifact')
        require(SHA.fullmatch(rec['sha256']) and sha(p)==rec['sha256'],'artifact hash mismatch');used.add(p)
    return check_metrics(packet['metrics'],gate['metrics'])
def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8')
def load_trust(path,anchor):
    """Anchor supplied independently by the owner, never taken from a packet."""
    require(SHA.fullmatch(anchor or '') and sha(path)==anchor,'trust manifest not independently anchored')
    d=read(path);require(d['schema']=='scl.rc6.reviewer-trust/1','trust schema')
    reviewers=d['reviewers'];require(isinstance(reviewers,dict) and reviewers,'empty reviewer trust')
    keys=set()
    for r in reviewers.values():
        require(set(r)=={'public_key','roles'} and isinstance(r['roles'],list) and r['roles'],'invalid reviewer')
        key=r['public_key'];require(isinstance(key,str) and SHA.fullmatch(key) and key not in keys,'invalid or repeated public key')
        keys.add(key)
        require('owner' not in r['roles'] or r['roles']==['owner'],'owner cannot certify independent roles')
    return reviewers
def verify_review_signatures(packet,gate,reviewers):
    if not reviewers:return False
    require(set(packet)=={'candidate','policy_sha256','gate','artifacts','metrics','signatures'},'unexpected packet field')
    body={k:v for k,v in packet.items() if k!='signatures'}
    message=b'SCL-RC6-release-review-v1\x00'+canonical(body)
    signatures=packet['signatures'];require(isinstance(signatures,dict),'signature schema')
    valid={}
    for reviewer,sig in signatures.items():
        require(reviewer in reviewers and isinstance(sig,str) and re.fullmatch(r'[0-9a-f]{128}',sig),'untrusted/malformed signature')
        try:Ed25519PublicKey.from_public_bytes(bytes.fromhex(reviewers[reviewer]['public_key'])).verify(bytes.fromhex(sig),message)
        except (InvalidSignature,ValueError) as e:raise ValueError('invalid reviewer signature') from e
        valid[reviewer]=reviewers[reviewer]['roles']
    choices=[[k for k,roles in valid.items() if role in roles] for role in gate['required_reviewer_roles']]
    return any(len(set(xs))==len(xs) for xs in product(*choices)) if choices else False
def evaluate(candidate,transcript,run,jobs,review_dir=None,policy_path=POLICY,baseline_path=BASELINE,reviewers=None):
    p=read(policy_path);b=read(baseline_path);digest=sha(policy_path)
    require(p['schema']=='scl.rc6.release-gates/1' and b['schema']=='scl.rc6.ci-baseline/1','policy/baseline schema')
    require(p['ci_baseline_sha256']==sha(baseline_path),'unapproved baseline change')
    require(p['forced_residual_sha256']==sha(Path(policy_path).with_name('forced-residual.json')),'unapproved forced residual change')
    require([g['id'] for g in p['gates']]==[f'RG{i:02}' for i in range(1,13)],'gate IDs')
    require(HEX.fullmatch(candidate),'invalid candidate')
    report=dict(candidate=candidate,policy_sha256=digest,baseline_sha256=sha(baseline_path),run_id=run.get('id'),gates=[],
                release_ready=False,publication_authorized=False,trust_boundary='CI metadata/logs must be collected by a trusted external verifier; review signatures require an externally authenticated trust anchor and distinct reviewer roles.')
    try:
        verify_run(candidate,run,jobs);o=parse_ci(transcript)
        required=b['rc6_tests']+(b['required_additive_rc6_tests'] if candidate!=b['commit'] else [])
        dev=next(j for j in jobs if j['name']=='rc6-development')
        expected_extra={name for name,prefix in ADDITIVE_STEPS.items() if any(x['name'].startswith(prefix) for x in dev['steps'])}
        require(set(o['additive'])==expected_extra,'additive job step/transcript inventory mismatch')
        extra_ok=all(success_step(dev,ADDITIVE_STEPS[name]) and python_ok(suite,read(ADDITIVE)[name]) for name,suite in o['additive'].items())
        checks={'RG01':python_ok(o['rc5'],b['rc5_tests']),
                'RG02':python_ok(o['rc6'],required) and extra_ok and native_ok(o['native'],b['native']),
                'RG03':forced_ok(o['native'],o['forced_exits'],b['native'])}
        report['observed']={**{k:dict(total=o[k]['total'],passed=sum(v=='ok' for v in o[k]['tests'].values()),summary=o[k]['summary']) for k in ('rc5','rc6')},
                            'native':o['native'],'forced_exits':o['forced_exits'],'additive_python':{name:{'total':v['total'],'passed':sum(x=='ok' for x in v['tests'].values())} for name,v in o['additive'].items()}}
        err=None
    except (ValueError,KeyError,TypeError) as e:checks={};err=str(e)
    for gate in p['gates']:
        i=gate['id'];row=dict(id=i,name=gate['name'],status='not_evaluated')
        if gate['mode']=='ci':
            row['status']='passed_machine_checks' if checks.get(i) else 'failed' if i in checks else 'invalid_evidence'
            if err:row['reason']=err
            if i=='RG03' and checks.get(i):
                row['status']='review_required'
                row['reason']='Forced counts pass; original failing IDs and expected outputs still require source-diff reconciliation.'
        if gate['required_reviewer_roles'] and row['status'] in ('not_evaluated','review_required') and review_dir is not None and (Path(review_dir)/i/'packet.json').is_file():
            folder=Path(review_dir)/i
            try:
                packet=read(folder/'packet.json')
                fails=check_review(packet,gate,candidate,digest,folder)
                approved=not fails and verify_review_signatures(packet,gate,reviewers)
                row.update(status='failed' if fails else 'approved_review' if approved else 'review_required',failed_metrics=fails)
            except (ValueError,KeyError,TypeError,OSError) as e:row.update(status='invalid_evidence',reason=str(e))
        accepted={'passed_machine_checks','approved_review'}
        row['blocking_dependencies']=[d for d in gate['depends_on'] if next(x for x in report['gates'] if x['id']==d)['status'] not in accepted]
        if row['blocking_dependencies'] and row['status']=='approved_review':row['status']='blocked_dependencies'
        report['gates'].append(row)
    report['release_ready']=all(x['status'] in accepted for x in report['gates'])
    # A readiness report never publishes or executes any action.
    return report
def audit_initial_ledger(path):
    """Reconcile historical per-ID evidence with the pinned selected edition.
    A historical flag is not a freshly replayed trace or normative approval.
    """
    from rc6.g1_registry import read_tsv,source_manifest,ALIASES
    source=source_manifest()
    expected={x['code'] for x in read_tsv('sutrapatha.tsv')}
    with Path(path).open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
    ids=[r['rule_id'] for r in rows]
    require(len(expected)==3983 and len(ids)==len(set(ids))==len(expected) and set(ids)==expected,'selected edition/ledger mismatch or duplicate')
    stages=[f'cert{i}_combined_native_evidence' for i in range(32,41)]
    totals={}
    for stage in stages:
        require(all(r[stage] in ('True','False') for r in rows),'invalid evidence flag')
        totals[stage]=sum(r[stage]=='True' for r in rows)
    require(all(not (r[a]=='True' and r[b]=='False') for r in rows for a,b in zip(stages,stages[1:])),'historical native flags regressed')
    covered={r['rule_id'] for r in rows if r[stages[-1]]=='True'}
    require(covered==expected,'missing initial native evidence')
    require(all(r['full_certified']=='False' for r in rows),'unexpected historical normative certification flag')
    return dict(edition_commit=source['commit'],ledger_sha256=sha(path),edition_ids=len(expected),
                historical_initial_evidence_ids=len(covered),missing_ids=len(expected-covered),
                chapters=dict(sorted(Counter(k.split('.')[0] for k in covered).items())),
                aliases=ALIASES,native_evidence_by_checkpoint=totals,
                current_trace_replay_complete=False,independent_normative_certified=False,
                release_gate='RG04 partial evidence, independent reconciliation required')
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--candidate',required=True);p.add_argument('--transcript',type=Path,required=True)
    p.add_argument('--run',type=Path,required=True);p.add_argument('--jobs',type=Path,required=True)
    p.add_argument('--review-dir',type=Path);p.add_argument('--output',type=Path)
    p.add_argument('--trust-manifest',type=Path);p.add_argument('--trust-anchor-sha256')
    p.add_argument('--require-ready',action='store_true',help='Exit nonzero while external release gates remain unsatisfied.')
    a=p.parse_args(argv)
    require(bool(a.trust_manifest)==bool(a.trust_anchor_sha256),'trust manifest and external anchor must be supplied together')
    reviewers=load_trust(a.trust_manifest,a.trust_anchor_sha256) if a.trust_manifest else None
    r=evaluate(a.candidate,clean_ci(a.transcript.read_text()),read(a.run),read(a.jobs),a.review_dir,reviewers=reviewers)
    r['reviewer_trust_sha256']=a.trust_anchor_sha256
    r['input_sha256']={name:sha(getattr(a,name)) for name in ('transcript','run','jobs')}
    s=json.dumps(r,ensure_ascii=False,indent=2)+'\n'
    if a.output:a.output.write_text(s,encoding='utf8')
    else:print(s,end='')
    return 2 if a.require_ready and not r['release_ready'] else 0
if __name__=='__main__':raise SystemExit(main())
