"""Whitney §676 lexical-alternative experiment, never part of strict score."""
import argparse,json,sys
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'cert88'))
from audit import native
sys.path.insert(0,str(HERE.parent/"cert80"))
from verify_rows import source_slp
def plans():
    base=json.loads((HERE.parent/'cert90/vedic-baseline.json').read_text())
    lex={'pyā':'pIpI','dīdī':'dIdI','dīdhī':'dIDI'}
    return [dict(group=r['group'],source_row=r['source_row'],lemma=r['lemma'],request=dict(mode='vedic_reduplicated_present',chandasi=True,frame=dict(lexical_root=lex[r['lemma']],person=int(r['person']),number=int(r['number']),voice=v))) for r in base['residual_routes'] if r['lemma'] in lex for v in ('active','middle')]
def run(binary):
    p=plans();assert len(p)==38
    raw=native(binary,[x['request'] for x in p])
    rows=[dict(x,status=r['status'],outputs=sorted({v['surface_slp1'] for v in r['variants']}),variants=r['variants']) for x,r in zip(p,raw)]
    q=p[0]['request'];bad=[dict(q,chandasi=False),dict(q,frame=dict(q['frame'],lexical_root='pyA')),dict(q,frame=dict(q['frame'],stem='pIpaya')),dict(q,frame=dict(q['frame'],person=0))]
    if any(r['status']!='unsupported_request' for r in native(binary,bad)):raise ValueError('invalid historical root admission')
    if any(r['status'] not in ('derived','no_derivation_returned') for r in raw):raise ValueError('historical root request rejected')
    prior=json.loads((HERE.parent/'cert89/inventory.json').read_text())['vedic']['rows']
    idx={(x['group'],x['source_row']):x for x in prior}
    # No promotion: preserve the alternative annotation and raw baseline separately.
    union={}
    for r in rows:
        key=(r['group'],r['source_row'])
        union.setdefault(key,set()).update(r['outputs'])
    comparison=[]
    for key,outputs in union.items():
        target=source_slp(key[1].split('\t')[3])
        historical=set(idx[key]['native_outputs'])
        comparison.append(dict(group=key[0],source_row=key[1],target=target,outputs=sorted(outputs),surface_attested=target in outputs,novel_vs_historical_union=sorted(outputs-historical)))
    return dict(routes=len(rows),source_rows=len(rows)//2,statuses=Counter(r['status'] for r in rows),negative_controls=len(bad),rows=rows,comparison=comparison,alternate_surface_matches=sum(r['surface_attested'] for r in comparison),strict_promoted=False,authorized=False)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--binary',required=True);a.add_argument('--output',required=True);a=a.parse_args()
    r=run(a.binary);Path(a.output).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('rows','comparison')}))
