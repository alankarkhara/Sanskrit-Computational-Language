"""Source enum disambiguation and exact CERT88 regression, no raw score rewrite."""
import argparse,json,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'research/rc6/cert88'))
from rc6.bridge_translate88 import Translator88
from rc6.bridge_translate87 import Translator87,census
from rc6.bridge_translate33 import key
from audit import native,projection

class Translator89(Translator88):
    def krt(self,xs):
        # Rust's Unadi::ati has label ati~, whereas Unadi::ati_ has label ati.
        # Lisp resolves labels before enum identifiers. Preserve Rust identity.
        x=self.resolve(xs)
        if x==['Unadi','::','ati']:return 'uRAdi:ati~'
        if x==['Unadi','::','ati_']:return 'uRAdi:ati'
        return super().krt(xs)

def plans():
    source=ROOT/'rc6-native/scl-cert-runner/tests/kashika'
    old=json.loads((ROOT/'research/rc6/cert88/required-fixtures.json').read_text())
    rows=census(source,candidate=Translator89,baseline=Translator87)
    if list(map(key,rows))!=list(map(key,old)):raise ValueError('translation inventory drift')
    changed=[]
    for a,b in zip(old,rows):
        if a==b:continue
        q=dict(a['request'],expression=a['request']['expression'].replace('uRAdi:ati ','uRAdi:ati~ '))
        if a['request']==q or b!=dict(a,request=q):raise ValueError('unexpected translation change')
        changed.append(key(b))
    if len(changed)!=4:raise ValueError('enum identity change inventory')
    return old,rows,changed

def run(binary):
    old,rows,changed=plans()
    frozen=json.loads((Path(__file__).parent/'cert88-ci-results.json').read_text())
    prior=frozen['raw_results']
    original=native(binary,[x['request'] for x in old])
    corrected=native(binary,[x['request'] for x in rows])
    counts=Counter();out=[]
    for a,b,p,r,s in zip(old,rows,prior,original,corrected):
        raw=sorted({v['surface_slp1'] for v in r['variants']})
        if (a['file'],a['line'],a['expected'],r['status'],raw)!=(p['file'],p['line'],p['expected'],p['status'],p['actual']):
            raise ValueError('CERT88 raw regression')
        actual=sorted({v['surface_slp1'] for v in s['variants']})
        if key(a) not in changed and (s['status'],actual)!=(r['status'],raw):raise ValueError('unaffected request drift')
        if key(a) in changed and (s['status']!='derived' or actual!=b['expected']):raise ValueError(f'corrected source enum failed: {b} {actual}')
        # Only apply the audited upstream subanta filter to the six historical
        # extra-only cases. All other cases remain raw comparisons.
        projected=actual;removed=[]
        if p['classification']=='extra_only':
            for v in s['variants']:
                reasons=projection(b,v)
                if reasons:removed.append(dict(surface=v['surface_slp1'],reasons=reasons))
            projected=sorted({v['surface_slp1'] for v in s['variants'] if not projection(b,v)})
            if projected!=b['expected']:raise ValueError('source helper mismatch')
        counts['corrected_raw_exact' if actual==b['expected'] else 'corrected_raw_nonexact']+=1
        counts['source_helper_exact' if projected==b['expected'] else 'source_helper_nonexact']+=1
        out.append(dict(file=b['file'],line=b['line'],historical_raw=raw,corrected_raw=actual,
                        expected=b['expected'],source_helper=projected,removed=removed,request=b['request']))
    return dict(total=len(rows),historical_raw_exact=210,corrected_requests=len(changed),
                counts=dict(counts),rows=out,strict_vedic_promoted=False,authorized=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--binary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    r=run(a.binary);Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
