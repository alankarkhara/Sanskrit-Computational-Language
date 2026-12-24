"""Reconcile original CERT24 inventory against current source by ordered call identity.
Historical and new source line coordinates are NOT assumed interchangeable.
This is translation accounting, not a native grammar match score.
"""
import argparse,collections,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from rc6.kashika_cert3 import run
from rc6.kashika_cert import scan
from rc6.bridge_translate33 import key
BASE_SHA='30a7720e6cdf10800f4cd0c8397bf7a614749d91ec9de7a110b52e7ac106728d'
RAW_SHA='c17032a294e0772bfcfee553c1b4ca00b519a0818504007a63de3d9580b64a19'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path):return json.loads(Path(path).read_text())
def jsonl(path):
    rows=[json.loads(x) for x in Path(path).read_text().splitlines()]
    out={(r['group'],r['source_row']):r for r in rows}
    if len(out)!=len(rows):raise ValueError('duplicate Vedic row')
    return out
class NoExecution:
    roots={}
    def derive(self,request):return dict(status='not_executed',variants=[])
def group(x):return x['file'],x['function'],x['helper']
def grouped(rows):
    d=collections.defaultdict(list)
    for r in rows:d[group(r)].append(r)
    return d
def bridge(baseline,old_source):
    if sha(baseline)!=BASE_SHA:raise ValueError('historical inventory digest mismatch')
    old=load(baseline)
    source=ROOT/'rc6-native/scl-cert-runner/tests/kashika'
    manifest=load(ROOT/'research/rc6/cert87/source-manifest.json')
    for f,d in manifest.items():
        if sha(ROOT/f)!=d:raise ValueError('pinned source drift: '+f)
    old_source=Path(old_source)
    previous,_=run(old_source,NoExecution())
    if list(map(key,previous))!=list(map(key,old)):raise ValueError('original source coordinates disagree')
    def bodies(path):
        return {(f.name,fn):(label,tuple(x for x,_ in body)) for f in sorted(path.glob('kashika_*.rs')) for label,fn,body,_ in scan(f)}
    before,after=bodies(old_source),bodies(source)
    if before!=after:raise ValueError('historical/current test body token drift')
    current,_=run(source,NoExecution())
    a,b=grouped(old),grouped(current)
    if len(old)!=10118 or len(current)!=10118 or set(a)!=set(b):raise ValueError('source census drift')
    if any(len(a[k])!=len(b[k]) for k in a):raise ValueError('source group multiplicity drift')
    if len(set(map(key,old)))!=len(old) or len(set(map(key,current)))!=len(current):raise ValueError('duplicate coordinate')
    mapping={};records={}; shifted=0; expected_checks=0
    for k in a:
        for ordinal,(x,y) in enumerate(zip(a[k],b[k]),1):
            if x.get('expected') and y.get('expected'):
                expected_checks+=1
                if x['expected']!=y['expected']:raise ValueError('expected forms disagree at ordinal')
            origin,now=key(x),key(y);mapping[now]=origin;shifted+=origin!=now
            records[origin]=dict(file=x['file'],function=x['function'],helper=x['helper'],ordinal=ordinal,
                                 historical_line=x['line'],current_line=y['line'],
                                 first_translation='CERT24' if x.get('request') else None)
    stages={};outside=[]
    for cert,f in [('CERT32','cert32/new-bridge-translations.json'),('CERT33','cert33/replay-inputs.json'),
                   ('CERT87','cert87/fixture-replay.json'),('CERT88','cert88/required-fixtures.json')]:
        count=collections.Counter()
        for row in load(ROOT/'research/rc6'/f):
            k=key(row) if cert in ('CERT32','CERT33') else mapping.get(key(row))
            if k not in records:
                count['outside']+=1;outside.append(dict(stage=cert,identity=key(row)));continue
            if records[k]['first_translation']:raise ValueError('previously translated identity overlap')
            records[k]['first_translation']=cert;count['new']+=1
        stages[cert]=dict(count)
    residual=[r for r in records.values() if r['first_translation'] is None]
    return dict(total=len(old),source_groups=len(a),shifted_coordinates=shifted,expected_crosschecks=expected_checks,
                original_translated=sum(bool(x.get('request')) for x in old),stages=stages,
                remaining=len(residual),translated=len(old)-len(residual),outside=outside,
                remaining_by_helper=dict(collections.Counter(r['helper'] for r in residual).most_common()),
                verified_identical_test_bodies=len(before),alignment='original source coordinates reproduced; all scanned test body token streams identical; same file/function/helper/ordinal, matching multiplicities and available expected forms; ignore attributes not equated',
                residual=residual,authorized=False)
def vedic(evidence):
    p=Path(evidence)
    raw=p/'cert83-native-raw.jsonl'
    if sha(raw)!=RAW_SHA:raise ValueError('strict baseline digest mismatch')
    r=jsonl(raw);alt=jsonl(p/'cert83-native-alt.jsonl');proxy=jsonl(p/'cert81-proxy.jsonl')
    prev=jsonl(p/'cert82-audit.jsonl');last=jsonl(p/'cert83-audit.jsonl')
    if not all(set(x)<=set(r) for x in (alt,proxy,prev,last)):raise ValueError('foreign row')
    rows=[]
    for k,v in r.items():
        if v['status']=='exact':continue
        if v['status']!='mismatch':raise ValueError('unknown strict status')
        lanes=[]
        if alt.get(k,{}).get('exact_candidates'):lanes.append('native_alternative_analysis')
        if proxy.get(k,{}).get('surface_match'):lanes.append('preformed_stem_proxy')
        for name,d in [('CERT82',prev),('CERT83',last)]:
            lanes.extend(name+':'+x for x in d.get(k,{}).get('matching_lanes',[]))
        encoding=bool(last.get(k,{}).get('encoding_counterfactual'))
        rows.append(dict(group=k[0],source_row=k[1],strict_status=v['status'],
                         native_outputs=v['new_route_outputs'],diagnostic_lanes=lanes,encoding_counterfactual=encoding))
    if len(r)!=1613 or len(rows)!=183 or sum(bool(x['diagnostic_lanes']) for x in rows)!=182 or sum(x['encoding_counterfactual'] for x in rows)!=1:raise ValueError('strict inventory drift')
    return dict(total=len(r),strict_exact=len(r)-len(rows),strict_remaining=len(rows),
                by_group=dict(collections.Counter(x['group'] for x in rows)),
                diagnostic_by_lane=dict(collections.Counter(l for x in rows for l in x['diagnostic_lanes'])),
                diagnostic_raw_accounted=sum(bool(x['diagnostic_lanes']) for x in rows),
                encoding_counterfactual=1,rows=rows,authorized=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('baseline');p.add_argument('old_source');p.add_argument('evidence');p.add_argument('output');a=p.parse_args()
    out={'bridge':bridge(a.baseline,a.old_source),'vedic':vedic(a.evidence)}
    Path(a.output).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:{a:b for a,b in v.items() if a not in ('rows','residual','outside','remaining_by_helper')} for k,v in out.items()},indent=2,ensure_ascii=False))
