"""Actual open-prose two-arm pilot. No fabricated author replies or tokens."""
import argparse,json
from pathlib import Path
from rc5.e446_trial import ARMS,MODES,trial,guarded_trial
from rc5.no_scl_trial import QwenBackend
from rc5.prose_model import dump

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',type=Path);p.add_argument('output',type=Path);p.add_argument('--tokens',type=int,default=16000);p.add_argument('--guarded',action='store_true',help='Review-only native gate; human-to-agent and no synthetic author answers');a=p.parse_args()
    cases=json.loads(a.cases.read_text(encoding='utf-8'))
    if type(cases) is not list or not cases or len({c['id'] for c in cases})!=len(cases):raise ValueError('unique cases required')
    for c in cases:
        if set(c)-{'id','packet','public_context'} or set(c['packet'])!={'source','language','context'} or c['packet']['language']!='english':raise ValueError('public English packet only, no references/answers')
        if any(c['packet']['context'].get(k) for k in ('receipts','member_facts','metadata','deadlines')) and 'public_context' not in c:raise ValueError('explicit common public evidence required')
    backend=QwenBackend()
    with a.output.open('x',encoding='utf-8') as f:
        for i,c in enumerate(cases):
            for mode in (('human_to_agent',) if a.guarded else MODES):
                for arm in ARMS[i%2:]+ARMS[:i%2]:
                    result=guarded_trial(c,arm,backend,a.tokens,0) if a.guarded else trial(c,arm,mode,backend,a.tokens,0)
                    f.write(dump(result)+'\n');f.flush()
if __name__=='__main__':main()
