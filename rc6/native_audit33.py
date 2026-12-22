"""Reproducible incremental native fixture replay with separate ignored strata.

Every coverage credit requires raw exact expected-form sets and identical full
backend reports on two fresh executions. No inferred rule IDs from test names.
"""
import argparse, collections, csv, hashlib, json, subprocess
from pathlib import Path
from rc6.bridge_translate33 import key
from rc6.native_audit32 import REV

def run(binary, rows):
    """Run each distinct closed request twice; reject backend schema changes."""
    requests=sorted({json.dumps(r['request'],sort_keys=True) for r in rows})
    def one():
        p=subprocess.Popen([binary,'--jsonl'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
        try:
            out={}
            for q in requests:
                p.stdin.write(q+'\n');p.stdin.flush()
                line=p.stdout.readline()
                if not line:raise RuntimeError('backend closed')
                r=json.loads(line)
                if r['schema']!='scl.rc6.native-derivation/1' or r['source_revision']!=REV or r['authorized'] is not False or r['executed'] is not False:
                    raise ValueError('unexpected backend contract')
                out[q]=r['report']
            return out
        finally:
            p.stdin.close()
            if p.wait(timeout=30)!=0:raise RuntimeError('backend exited unsuccessfully')
    return one(),one()

def replay(binary, new, ledger):
    """Keep accepted, mismatching, unsupported and forced results explicit."""
    ids={r['rule_id'] for r in ledger}
    previous={r['rule_id'] for r in ledger if r['cert32_combined_native_evidence']=='True'}
    assert len(ids)==3983 and len(previous)==2670
    first,second=run(binary,new)
    counts={s:collections.Counter() for s in ('enabled','forced')}
    traces={s:set() for s in counts};witnesses={s:{} for s in counts};details=[]
    for f in new:
        stratum='forced' if f['source_ignored'] else 'enabled'
        q=json.dumps(f['request'],sort_keys=True);r=first[q];got=sorted({v['surface_slp1'] for v in r['variants']})
        status='nonreproducible' if r!=second[q] else 'unsupported' if r['status'] not in ('derived','no_derivation_returned') else 'raw_exact' if got==f['expected'] else 'nonexact'
        counts[stratum][status]+=1
        trace_ids=set()
        if status=='raw_exact':
            if not got:counts[stratum]['raw_exact_empty']+=1
            for variant in r['variants']:
                for i,step in enumerate(variant['history']):
                    rid=step['code']
                    if step['source']!='Ashtadhyayi' or rid not in ids:continue
                    trace_ids.add(rid)
                    if rid not in previous and rid not in witnesses[stratum]:
                        witnesses[stratum][rid]=dict(fixture=f,actual=got,variant=variant,step_index=i,step=step)
            traces[stratum].update(trace_ids)
        details.append(dict(f,status=status,backend_status=r['status'],backend_reason=r.get('reason'),actual=got,trace_ids=sorted(trace_ids)))
    gain=set(witnesses['enabled']);forced=set(witnesses['forced'])-gain
    # Ignored-source exact traces are retained as diagnostic evidence ONLY.
    for r in ledger:
        rid=r['rule_id'];r.update(cert33_enabled_native_trace=rid in traces['enabled'],cert33_forced_native_trace=rid in traces['forced'],cert33_new_native_evidence=rid in gain,cert33_combined_native_evidence=rid in previous|gain)
    remaining=ids-(previous|gain)
    summary=dict(edition=len(ids),native_previous=len(previous),native_gain=len(gain),native_combined=len(previous|gain),native_remaining=len(remaining),separate_forced_new_ids=len(forced),forced_new_ids=sorted(forced),counts={k:dict(v) for k,v in counts.items()},exact_trace_ids={k:len(v) for k,v in traces.items()},eligible_comparisons=len(new),unique_requests=len(first),source_revision=REV,binary_sha256=hashlib.sha256(Path(binary).read_bytes()).hexdigest(),archived_binary=True,independent_normative_certification=False)
    return summary,witnesses,details,ledger,remaining

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for a in ('binary','new','ledger','out'):p.add_argument(a)
    p.add_argument('--fresh-build-commit',help='CI checkout SHA; only use after an actual build from that checkout')
    a=p.parse_args();new=json.load(open(a.new));ledger=list(csv.DictReader(open(a.ledger)))
    assert len({key(r) for r in new})==len(new)
    s,w,d,l,rem=replay(a.binary,new,ledger);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    if a.fresh_build_commit:
        actual=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
        if actual!=a.fresh_build_commit:raise ValueError('fresh build checkout mismatch')
        s.update(archived_binary=False,fresh_build_checkout=actual)
    for name,obj in [('replay-summary',s),('new-native-witnesses',w),('incremental-results',d),('native-remaining',sorted(rem,key=lambda x:tuple(map(int,x.split('.')))))]: (out/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
    with open(out/'cert33-rule-ledger.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(l[0]));writer.writeheader();writer.writerows(l)
    print(json.dumps(s,indent=2))
if __name__=='__main__':main()
