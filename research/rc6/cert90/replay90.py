"""Replay source-bound expansion; raw comparisons only, no conditional promotion."""
import argparse,json
from collections import Counter
from pathlib import Path
from translate import census
from audit import native
HERE=Path(__file__).resolve().parent

def key(x):return x['file'],x['current_line'],x['function'],x['helper']

def plans():
    rows,left=census()
    frozen=json.loads((HERE/'fixture-plans.json').read_text())
    if frozen!=dict(rows=rows,remaining=left):raise ValueError('fixture plan drift')
    if len(rows)!=320 or len(left)!=316 or len({key(x) for x in rows+left})!=636:
        raise ValueError('source identity partition drift')
    return rows,left

def run(binary):
    rows,left=plans()
    out=[];counts=Counter();by_mode={};by_scope={}
    for p,r in zip(rows,native(binary,[x['request'] for x in rows])):
        actual=sorted({v['surface_slp1'] for v in r['variants']})
        expected=sorted(set(p['expected']))
        status=r['status']
        if status not in ('derived','no_derivation_returned','unsupported_request'):
            raise ValueError('unknown status: '+status)
        if status=='unsupported_request':kind='unsupported'
        elif actual==expected:kind='exact'
        elif set(expected)<set(actual):kind='extra_only'
        elif set(actual)<set(expected):kind='missing_only'
        else:kind='different'
        counts[kind]+=1
        by_mode.setdefault(p['request']['mode'],Counter())[kind]+=1
        by_scope.setdefault('ignored' if p['source_ignored'] else 'enabled',Counter())[kind]+=1
        out.append(dict(identity=key(p),status=status,classification=kind,expected=expected,actual=actual))
    return dict(plans=len(rows),remaining=len(left),counts=counts,by_mode=by_mode,by_scope=by_scope,rows=out,strict_vedic_promoted=False,authorized=False)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--binary',required=True);p.add_argument('--output',required=True)
    a=p.parse_args();r=run(a.binary)
    Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
