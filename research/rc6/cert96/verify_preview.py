"""Verify publication evidence against the separately authorized preview policy."""
import argparse,hashlib,json,re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
POLICY=ROOT/'research/rc6/cert96/preview-policy.json'

def verify(evidence,commit,run):
    policy=json.loads(POLICY.read_text());c=policy['criteria']
    def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha(ROOT/'research/rc6/cert49/release-gates.json')==policy['strict_contract_sha256']
    assert sha(ROOT/'research/rc6/cert96/frozen-evaluation.json')==c['frozen_cert96_sha256']
    assert re.fullmatch(r'[0-9a-f]{40}',commit) and run.isdigit()
    def tests(name,minimum):
        s=(evidence/name).read_text()
        m=re.search(r'Ran (\d+) tests? in .*\n\s*OK\s*$',s)
        assert m and int(m[1])>=minimum,name
        return int(m[1])
    rc5=tests('rc5-regression.log',c['rc5_regression_minimum'])
    rc6=tests('rc6-regression.log',c['rc6_regression_minimum'])
    assert 'test_frozen (test_cert96.Cert96.test_frozen) ... ok' in (evidence/'rc6-regression.log').read_text()
    v=json.loads((evidence/'cert90-vedic-comparison.json').read_text())
    assert v['fresh_counts']=={'exact':c['strict_vedic_exact'],'mismatch':c['strict_vedic_nonmatches']}
    assert v['historical_strict_score_unchanged'] and not v['certification_promotion']
    h=json.loads((evidence/'cert85-historical-parity.json').read_text())
    assert h['native_verified'] and h['native_passed']==c['native_historical_parity']
    def native(name,status,failed,ignored):
        s=(evidence/name).read_text()
        m=re.search(r'test result: '+status+r'\. (\d+) passed; (\d+) failed; (\d+) ignored;',s)
        assert m and int(m[2])==failed and int(m[3])==ignored,name
        return dict(passed=int(m[1]),failed=failed,ignored=ignored)
    k=native('forced-kashika.log','FAILED',c['forced_kashika_failures'],0)
    w=native('forced-vedic.log','FAILED',c['forced_vedic_group_failures'],0)
    e=native('kashika-enabled.log','ok',0,c['enabled_kashika_ignored'])
    notes=(ROOT/policy['release_notes']).read_text()
    assert all(f'RG{i:02d}' in notes for i in range(1,13))
    return dict(schema=policy['schema'],tag=policy['tag'],commit=commit,ci_run=run,
                rc5_tests=rc5,rc6_tests=rc6,strict_vedic=v['fresh_counts'],historical_parity=h['native_passed'],
                forced_kashika=k,forced_vedic=w,enabled_kashika=e,strict_contract_unchanged=True,
                final_certification=False,independent_review=False,preview_only=True,
                evidence_sha256={n:sha(evidence/n) for n in ('rc5-regression.log','rc6-regression.log','cert90-vedic-comparison.json','cert85-historical-parity.json','forced-kashika.log','forced-vedic.log','kashika-enabled.log')})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--commit',required=True);p.add_argument('--run',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(verify(a.evidence,a.commit,a.run),indent=2)+'\n')
