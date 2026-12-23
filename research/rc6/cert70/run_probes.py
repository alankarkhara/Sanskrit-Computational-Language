import argparse
import json
from collections import Counter
from rc6.native_backend import NativeBackend
from cases import CASES
from variant_contract import compare

def run(binary):
    n=NativeBackend(binary)
    rows=[compare(c,n.derive(c['request'])) for c in CASES]
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('duplicate case identity')
    return dict(total=len(rows),status_counts=dict(Counter(r['state'] for r in rows)),
                independent_approvals=0,normative_gate_authorized=False,release_authorized=False,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('binary');args=p.parse_args()
    print(json.dumps(run(args.binary),indent=2))
