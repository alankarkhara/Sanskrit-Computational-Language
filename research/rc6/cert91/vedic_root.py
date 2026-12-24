"""Generate target-independent native leT root requests from the frozen candidates."""
import argparse,json,re,sys
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(HERE.parent/'cert88'))
from audit import native
from rc6.bridge_translate32 import atom,root
PAT=re.compile(r'Mula\(Muladhatu \{ aupadeshika: Slp1String\(("(?:\\.|[^"\\])*")\), gana: (\w+), antargana: (None|Some\(\w+\)), sanadi: \[(.*?)\], prefixes: \[(.*?)\], gatis: \[\], artha: None \}\)/nic=(true|false)')
def request(group,person,number,candidate):
    m=PAT.fullmatch(candidate)
    if not m:raise ValueError('unknown root candidate shape')
    u,g,a,s,p,n=m.groups()
    ant=None if a=='None' else a[5:-1]
    san=[] if not s else s.split(', ')
    if n=='true':san=['Ric'] # source with_sanadi replaces, not appends
    prefixes=json.loads('['+p+']')
    expr=root(dict(literal_root=dict(aupadeshika=json.loads(u),gana=g,antargana=ant),sanadi=san,prefixes=prefixes))
    return dict(mode='vedic_root',expression=expr,chandasi=True,frame=dict(
        stem={'लट्-stem':'Lat','लुङ्-stem':'Lun','लिट्-stem':'Lit'}[group],profile='vedic_subjunctive',
        person={'1':'Uttama','2':'Madhyama','3':'Prathama'}[person],number={'1':'Eka','2':'Dvi','3':'Bahu'}[number]))
def plans():
    base=json.loads((HERE.parent/'cert90/vedic-baseline.json').read_text())
    ret=[]
    for r in base['residual_routes']:
        for i,c in enumerate(r['candidates']):
            ret.append(dict(group=r['group'],source_row=r['source_row'],ordinal=i,candidate=c,request=request(r['group'],r['person'],r['number'],c)))
    if len(ret)!=397 or len({(r['group'],r['source_row'],r['ordinal']) for r in ret})!=397:raise ValueError('candidate inventory')
    return ret

def run(binary):
    p=plans()
    control=dict(mode='vedic_root',expression=r'(:DAtu (ga\mx~ Bhvadi) (vyatyAsa))',chandasi=True,
                 frame=dict(stem='Lun',profile='vedic_subjunctive',person='Prathama',number='Eka'))
    tests=[control,dict(control,chandasi=False),dict(control,frame=dict(control['frame'],stem='unknown')),
           dict(control,frame=dict(control['frame'],extra=True)),dict(control,expression='(:DAtu (gam Bhvadi))'),
           dict(control,expression='(:DAtu (gam Bhvadi) (vyatyAsa) (vyatyAsa))')]
    check=native(binary,tests)
    if check[0]['status']!='derived' or 'gamat' not in {v['surface_slp1'] for v in check[0]['variants']}:raise ValueError('positive root control failed')
    if any(r['status']!='unsupported_request' for r in check[1:]):raise ValueError('negative root admission control failed')
    out=[];cnt=Counter()
    for i in range(0,len(p),32):
        for x,r in zip(p[i:i+32],native(binary,[r['request'] for r in p[i:i+32]])):
            cnt[r['status']]+=1
            out.append(dict(group=x['group'],source_row=x['source_row'],ordinal=x['ordinal'],status=r['status'],
                            reason=r.get('reason'),outputs=sorted({v['surface_slp1'] for v in r['variants']}),
                            variant_count=len(r['variants'])))
    # This is a route trace, not a replacement scoring method. Compare each
    # fresh profile route to the historical union, not to the expected token.
    prior=json.loads((HERE.parent/'cert89/inventory.json').read_text())['vedic']['rows']
    idx={(x['group'],x['source_row']):set(x['native_outputs']) for x in prior}
    novel=[dict(group=r['group'],source_row=r['source_row'],ordinal=r['ordinal'],novel=sorted(set(r['outputs'])-idx[(r['group'],r['source_row'])])) for r in out if set(r['outputs'])-idx[(r['group'],r['source_row'])]]
    return dict(controls_passed=len(tests),route_count=len(out),statuses=cnt,novel_vs_historical_union=novel,rows=out,strict_promoted=False,authorized=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--binary');p.add_argument('--output',required=True);a=p.parse_args()
    r=run(a.binary) if a.binary else plans()
    Path(a.output).write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ('rows','novel_vs_historical_union')} if a.binary else {'candidate_plans':len(r)}))
