"""Release publication checks distinct from the immutable strict research gates."""
import argparse, hashlib, importlib.util, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
POLICY=ROOT/'research/rc6/cert97/public-release-policy.json'
def verify(evidence,commit,run):
    policy=json.loads(POLICY.read_text())
    assert hashlib.sha256((ROOT/'research/rc6/cert49/release-gates.json').read_bytes()).hexdigest()==policy['strict_contract_sha256']
    spec=importlib.util.spec_from_file_location('preview_verifier',ROOT/'research/rc6/cert96/verify_preview.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    result=m.verify(evidence,commit,run)
    register=(evidence/'public-registers.log').read_text()
    smoke=(evidence/'public-smoke.log').read_text()
    assert '3983 Pāṇinian IDs, 172 Alankar entries, 60 public interfaces' in register
    assert 'Public examples passed' in smoke
    result.pop('preview_only')
    result.update(schema=policy['schema'],tag=policy['tag'],publication_scope=policy['publication_scope'],
                  latest=True,public_registers_verified=True,documentation_examples_verified=True)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--commit',required=True);p.add_argument('--run',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(verify(a.evidence,a.commit,a.run),indent=2)+'\n')
