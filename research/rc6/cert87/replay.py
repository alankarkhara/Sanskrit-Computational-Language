"""Re-enumerate the pinned source fixtures; replay every exact and nonexact row."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from rc6.bridge_translate87 import census
from rc6.native_backend import REV
from rc6.bridge_translate33 import key

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def run(binary,source,expected):
    rows=census(source)
    frozen=json.loads(Path(expected).read_text())
    if len(rows)!=len(frozen):raise ValueError('fixture universe drift')
    def evidence(row):
        return {k:v for k,v in row.items() if k not in ('result','actual','native_status')}
    if rows!=[evidence(r) for r in frozen]:raise ValueError('source-bound translation drift')
    old=[]
    for p in ('cert32/new-bridge-translations.json','cert33/replay-inputs.json'):
        old+=json.loads((ROOT/'research/rc6'/p).read_text())
    if set(map(key,rows))&set(map(key,old)):raise ValueError('overlap with retained old translation ledgers')
    inputs=''.join(json.dumps(x['request'])+'\n' for x in rows)
    r=subprocess.run([str(Path(binary).resolve()),'--jsonl'],input=inputs,text=True,capture_output=True,timeout=120,check=True)
    raw=[json.loads(x) for x in r.stdout.splitlines()]
    if len(raw)!=len(rows):raise ValueError('native row count drift')
    counts=Counter()
    for row,ref,result in zip(rows,frozen,raw):
        if (result.get('schema')!='scl.rc6.native-derivation/1' or result.get('source_revision')!=REV
            or result.get('authorized') is not False or result.get('executed') is not False):
            raise ValueError('native envelope drift')
        report=result['report']
        status=report['status'];actual=sorted({v['surface_slp1'] for v in report['variants']})
        typ=('exact' if status in ('derived','no_derivation_returned') and actual==row['expected'] else
             'extra_only' if status=='derived' and set(row['expected'])<=set(actual) else
             status if status not in ('derived','no_derivation_returned') else 'different')
        if (typ,actual,status)!=(ref['result'],ref['actual'],ref['native_status']):
            raise ValueError(f'raw native result drift: {key(row)}')
        counts[('forced' if row['source_ignored'] else 'enabled')+'_'+typ]+=1
    return dict(checkpoint='CERT87',translated=len(rows),source_rule_labels=len({r['source_rule_id'] for r in rows}),
                counts=dict(sorted(counts.items())),binary_sha256=sha(Path(binary)),authorization=False,
                independent_normative_certification=False,strict_vedic_score_promoted=False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--binary',required=True);a=p.parse_args()
    source=ROOT/'rc6-native/scl-cert-runner/tests/kashika'
    manifest=json.loads((Path(__file__).parent/'source-manifest.json').read_text())
    for name,digest in manifest.items():
        if sha(ROOT/name)!=digest:raise ValueError('source helper or fixture changed: '+name)
    print(json.dumps(run(a.binary,source,Path(__file__).parent/'fixture-replay.json'),indent=2))
if __name__=='__main__':main()
