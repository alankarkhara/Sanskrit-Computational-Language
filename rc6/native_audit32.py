"""Replay translated source fixtures against archived native runner.
No test-name inference, result pruning or credit to nonexact outputs.
"""
import argparse,csv,json,subprocess,hashlib,collections
from pathlib import Path
REV='13beec79245b566eb5c10b2eca572945c4f3de92'
def main():
 p=argparse.ArgumentParser()
 for a in ('binary','fixtures','ledger','out'):p.add_argument(a)
 a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 rows=list(csv.DictReader(open(a.ledger,encoding='utf8')))
 ids={r['rule_id'] for r in rows};assert len(ids)==3983
 old={r['rule_id'] for r in rows if r['cert25_combined_evidence']=='True'}
 fixtures=json.load(open(a.fixtures));eligible=[f for f in fixtures if f.get('request') and isinstance(f.get('expected'),list)]
 # Deduplicate requests, but compare each independently specified expected set.
 requests={json.dumps(f['request'],sort_keys=True,separators=(',',':')) for f in eligible}
 def run():
    proc=subprocess.Popen([a.binary,'--jsonl'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1)
    responses={}
    try:
      for key in sorted(requests):
        proc.stdin.write(key+'\n');proc.stdin.flush()
        line=proc.stdout.readline()
        if not line:raise RuntimeError('native stream closed')
        r=json.loads(line)
        assert r['source_revision']==REV and r['authorized'] is False and r['executed'] is False and r['schema']=='scl.rc6.native-derivation/1'
        responses[key]=r['report']
    finally:
      proc.stdin.close();proc.wait(timeout=30)
    return responses
 first=run();second=run()
 status=collections.Counter();new={};trace=set();diff=[];actual_by=collections.Counter()
 for f in eligible:
    key=json.dumps(f['request'],sort_keys=True,separators=(',',':'));r=first[key];r2=second[key]
    # Histories must be reproduced byte-equivalently as JSON objects.
    if r!=r2:status['nonreproducible']+=1;continue
    got=sorted(set(v['surface_slp1'] for v in r['variants']));expected=sorted(set(f['expected']))
    if r['status'] not in ('derived','no_derivation_returned') or got!=expected:
      status['nonexact']+=1
      if len(diff)<100:diff.append(dict(file=f['file'],line=f['line'],expected=expected,actual=got,status=r['status']))
      continue
    status['raw_exact']+=1
    if not got:status['raw_exact_empty']+=1
    actual_by[f['request']['mode']]+=1
    for v in r['variants']:
      codes={s['code'] for s in v['history'] if s['source']=='Ashtadhyayi' and s['code'] in ids}
      trace.update(codes)
      for code in codes-old:
        if code not in new:new[code]=dict(rule_id=code,file=f['file'],line=f['line'],function=f['function'],helper=f['helper'],source_rule_id=f['source_rule_id'],request=f['request'],expected=expected,actual=got,variant=v)
 gain=set(new)
 for row in rows:row.update(cert32_archived_trace=row['rule_id'] in trace,cert32_new_archived_native_evidence=row['rule_id'] in gain,cert32_combined_native_evidence=row['rule_id'] in old|gain)
 with open(out/'cert32-rule-ledger.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 chap={}
 for ch in range(1,9):
    d={x for x in ids if x.startswith(str(ch)+'.')};chap[str(ch)]=dict(edition=len(d),previous=len(old&d),new=len(gain&d),combined=len((old|gain)&d),remaining=len(d-(old|gain)))
 report=dict(edition=len(ids),source_revision=REV,binary_sha256=hashlib.sha256(Path(a.binary).read_bytes()).hexdigest(),archived_binary=True,fixture_count=len(fixtures),translated=len(eligible),untranslated=len(fixtures)-len(eligible),distinct_requests=len(requests),counts=dict(status),raw_exact_by_mode=dict(actual_by),distinct_exact_trace_ids=len(trace),prior_native_combined=len(old),new_archived_native_positive=len(gain),combined_native=len(old|gain),native_remaining=len(ids-(old|gain)),independent_normative_certification=False)
 for name,data in [('native-replay-summary',report),('chapter-coverage',chap),('new-native-witnesses',new),('raw-mismatch-sample',diff),('native-remaining',sorted(ids-(old|gain),key=lambda x:tuple(map(int,x.split('.')))))]:
    (out/(name+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
