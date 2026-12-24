"""Fresh-build gate for explicit base constraints; corpus results are diagnostic."""
import argparse, json, re, sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from rc6.bridge_translate88 import new_census
from rc6.bridge_translate33 import key
from audit import native

def controls():
    # Independent positive/negative controls. The expected output is NOT the pin.
    k='(:kft (:DAtu (BU BvAdi) (vyatyAsa)) kta (require BUta))'
    t='(:tadDita (:prAtipadika yuvan) izWan (require yavizWa))'
    s='(:strI (:prAtipadika kumAra) (arTa VayasiPrathame) (require kumArI))'
    def q(m,e,forms,status='derived'):return dict(mode=m,expression=e),status,sorted(forms)
    return [
        q('subanta',f'(sup {k} Pum Prathama Eka)',['BUtaH']),
        q('subanta',f'(sup {k.replace("require BUta","require pac") } Pum Prathama Eka)',[],'no_derivation_returned'),
        q('taddhita',f'(tadDita {t} tva)',['yavizWatva']),
        q('taddhita',f'(tadDita {t.replace("require yavizWa","require kanizWa")} tva)',['kanizWatva']),
        q('taddhita',f'(tadDita {t.replace("require yavizWa","require paca")} tva)',[],'no_derivation_returned'),
        q('subanta',f'(sup {s} Stri Prathama Eka)',['kumArI']),
        q('subanta',f'(sup {s.replace("require kumArI","require paca")} Stri Prathama Eka)',[],'no_derivation_returned'),
        q('krdanta',k.replace('(:kft','(kft',1),[],'unsupported_request'),
        q('taddhita',t.replace('(:tadDita','(tadDita',1),[],'unsupported_request'),
        q('stri',s.replace('(:strI','(strI',1),[],'unsupported_request'),
        q('subanta',f'(sup {k.replace("(require BUta)","(require BUta) (require BUta)")} Pum Prathama Eka)',[],'unsupported_request'),
        q('subanta',f'(sup {k.replace("require BUta","require (BUta)")} Pum Prathama Eka)',[],'unsupported_request'),
        q('subanta',f'(sup {k.replace("require BUta","require Būta")} Pum Prathama Eka)',[],'unsupported_request'),
    ]

def run(binary):
    c=controls();raw=native(binary,[q for q,_,_ in c])
    for (q,status,forms),r in zip(c,raw):
        actual=sorted({v['surface_slp1'] for v in r['variants']})
        if (r['status'],actual)!=(status,forms):raise ValueError(f'constraint control failed: {q} -> {r["status"]} {actual}')
    source=ROOT/'rc6-native/scl-cert-runner/tests/kashika'
    rows=new_census(source)
    frozen=json.loads((Path(__file__).parent/'required-fixtures.json').read_text())
    if rows!=frozen:raise ValueError('constraint fixture inventory drift')
    old=[]
    for p in ('cert32/new-bridge-translations.json','cert33/replay-inputs.json','cert87/fixture-replay.json'):
        old+=json.loads((ROOT/'research/rc6'/p).read_text())
    if set(map(key,old))&set(map(key,rows)):raise ValueError('duplicate prior translation')
    counts=Counter();results=[]
    for row,r in zip(rows,native(binary,[x['request'] for x in rows])):
        actual=sorted({v['surface_slp1'] for v in r['variants']})
        status=r['status'];kind=('exact' if status in ('derived','no_derivation_returned') and actual==row['expected'] else
             'extra_only' if status=='derived' and set(row['expected'])<=set(actual) else
             'different' if status in ('derived','no_derivation_returned') else status)
        counts[('forced' if row['source_ignored'] else 'enabled')+'_'+kind]+=1
        results.append(dict(file=row['file'],line=row['line'],status=status,actual=actual,expected=row['expected'],classification=kind))
    return dict(translated=len(rows),controls_passed=len(c),counts=dict(counts),raw_results=results,authorized=False,
                independent_normative_certification=False,strict_vedic_promoted=False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--binary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    r=run(a.binary);Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k!='raw_results'},indent=2))
if __name__=='__main__':main()
