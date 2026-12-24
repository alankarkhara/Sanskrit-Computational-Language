"""Reconcile source-scoped witnesses, replay every historical Vedic diagnostic request,
and preserve strict scores. No corpus target enters a native request."""
import argparse,json,sys,hashlib
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT),str(HERE.parent/'cert88'),str(HERE.parent/'cert80')]
from audit import native
from verify_rows import source_slp
def read(p):return json.loads(Path(p).read_text())
def lines(p):return [json.loads(x) for x in Path(p).read_text().splitlines()]
def key(r):return r['group'],r['source_row']
def index(rows):
    d={key(r):r for r in rows}
    if len(d)!=len(rows):raise ValueError('duplicate row identity')
    return d
def forms(r):return sorted({v['surface_slp1'] for v in r['variants']})
def plan():
    p=read(HERE/'diagnostic-plan.json')
    inv=read(HERE.parent/'cert89/inventory.json')['vedic']['rows']
    keys={key(r) for r in inv}
    if len(keys)!=183 or not {tuple(r['identity']) for r in p['requests']+p['native_alternates']}<=keys:raise ValueError('invalid identity scope')
    # Every residual is represented. Requests contain only original grammatical frames.
    if {tuple(r['identity']) for r in p['requests']+p['native_alternates']}!=keys:raise ValueError('incomplete census')
    for r in p['requests']:
        if set(r['request'])-{'mode','expression','chandasi','dhatu_pada','frame'}:raise ValueError('unexpected request field')
    return p,inv

def bridge(binary,enabled_file):
    from collections import defaultdict
    audits=defaultdict(list)
    for a in lines(enabled_file):audits[a['test']].append(a)
    blocked=read(HERE.parent/'cert92/fixture-plans.json')['blocked']
    # Direct binding to the existing CERT66 test assertions in pinned source order.
    rep='kashika_3_4::cert66_3_4_96_source_roots'
    expected=[['SAsE','SAse'],['ISE','ISe'],['gfhyAntE','gfhyAnte'],['ucyAntE','ucyAnte'],['daDAsE','daDAse','daDasE','daDase'],['mantrayEte'],['mantrayETe']]
    found=audits[rep]
    if len(found)!=7 or any(not a['exact'] or a['expected']!=e or a['actual']!=e for a,e in zip(found,expected)):raise ValueError('corrected fixture drift')
    records=[]
    for old,a in zip(blocked,found):
        records.append(dict(original=old,replacement=rep,replacement_assertion=a,classification='source_conditioned_replacement',raw_executable=False))
    # Existing source-conditioned followups for the three retained CERT91 rows.
    for line,rep,e in [(474,'kashika_8_2::cert67_8_2_37_consonant_stem_kyac',['dAmaliw']),(854,'kashika_8_2::cert61_8_2_66_upapada',['sajUrftuBiH']),(855,'kashika_8_2::cert61_8_2_66_upapada',['sajUrdeveBiH'])]:
        candidates=[a for a in audits[rep] if a['expected']==e and a['exact'] and a['actual']==e]
        if len(candidates)!=1:raise ValueError('replacement witness missing '+str(line))
        records.append(dict(original_line=line,original_file='kashika_8_2.rs',replacement=rep,replacement_assertion=candidates[0],classification='source_conditioned_replacement',raw_executable=True))
    # Exact source-helper filters for the final two CERT92 extra-only cases.
    plans=read(HERE.parent/'cert92/fixture-plans.json')['rows']
    extra=[]
    for file,line,kind in [('kashika_4_1.rs',286,'subanta'),('kashika_6_3.rs',288,'samasa')]:
        p=next(r for r in plans if r['file']==file and r['current_line']==line)
        raw=native(binary,[p['request']])[0]
        if raw['status']!='derived':raise ValueError('source replay not derived')
        kept=[];removed=[]
        for v in raw['variants']:
            t=v['surface_slp1'];why=[]
            if any(c['rule']=='Ashtadhyayi("8.4.59")' and c['decision']=='Accept' for c in v['rule_choices']):why.append('accepted_8.4.59')
            if kind=='subanta':
                if 'cS' in t:why.append('noisy_cS')
                if t.endswith(('d','q','g','b')):why.append('bad_final')
            if why:removed.append(dict(surface=t,reasons=why,rule_choices=v['rule_choices']))
            else:kept.append(v)
        projected=sorted({v['surface_slp1'] for v in kept})
        if projected!=p['expected'] or forms(raw)==projected:raise ValueError('source helper scope drift')
        extra.append(dict(identity=[file,line],raw=forms(raw),source_view=projected,removed=removed,history_variants=raw['variants']))
    return dict(source_replacements=records,source_helper_exact=extra,original_five_invalid=True,raw_coverage_promoted=False)

def vedic(binary,raw_file,alt_file):
    p,inv=plan();raw=index(lines(raw_file));alt=index(lines(alt_file))
    if len(raw)!=1613 or Counter(r['status'] for r in raw.values())!=dict(exact=1430,mismatch=183):raise ValueError('strict benchmark drift')
    matched={key(r):set() for r in inv};counter=set();out=[];drift=[]
    for a in p['native_alternates']:
        k=tuple(a['identity']);f=alt[k]
        if any(f[x]!=a[x] for x in ('outputs','exact_candidates','source_reason','alternative_lakara','alternative_stem','skip_at_agama')):drift.append(dict(identity=k,lane='native_alternative_analysis'))
        if f['exact_candidates']:matched[k].add('native_alternative_analysis')
    # Batch requests, compare raw surface sets against immutable archived results.
    for i in range(0,len(p['requests']),32):
        batch=p['requests'][i:i+32]
        for a,r in zip(batch,native(binary,[x['request'] for x in batch])):
            if r['status'] not in ('derived','no_derivation_returned'):raise ValueError('unexpected native request status: '+str(a))
            k=tuple(a['identity']);actual=forms(r);target=source_slp(k[1].split('\t')[3])
            match=target in actual
            if actual!=a['archived_outputs']:drift.append(dict(identity=k,lane=a['lane'],archived=a['archived_outputs'],actual=actual))
            if a.get('counterfactual'):
                if match or a['counterfactual']['source_slp1'] not in actual:raise ValueError('encoding counterfactual boundary')
                counter.add(k)
            elif match:matched[k].add(a['lane'])
            out.append(dict(identity=k,lane=a['lane'],actual=actual,archived_outputs=a['archived_outputs'],status=r['status'],raw_surface_match=match))
    count=sum(bool(x) for x in matched.values())
    if count!=182 or len(counter)!=1 or any(matched[k] for k in counter):raise ValueError('historical diagnostic coverage drift')
    reporting=[dict(identity=k,diagnostic_lanes=sorted(v),encoding_counterfactual=k in counter,strict_status=raw[k]['status']) for k,v in matched.items()]
    return dict(strict_exact=1430,strict_nonmatches=183,diagnostic_raw_covered=count,encoding_counterfactual=len(counter),all_residuals_accounted=183,alternate_source_rows=len(p['native_alternates']),historical_requests=len(out),archived_output_drifts=drift,rows=reporting,requests=out,strict_promoted=False,authorized=False)

def trace_inventory(binary):
    """Bounded repeatability census of returned histories, not exhaustive grammar proof."""
    from collections import defaultdict
    requests=[]
    for cert in ('cert91','cert92'):
        for p in read(HERE.parent/cert/'fixture-plans.json')['rows']:
            for j,c in enumerate([p]+p.get('additional_checks',[])):
                requests.append((dict(cert=cert,file=p['file'],line=p['current_line'],helper=p['helper'],subassertion=j),c['request']))
    rows=[];counts=Counter()
    def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
    for i in range(0,len(requests),32):
        batch=requests[i:i+32];q=[x[1] for x in batch]
        first=native(binary,q);second=native(binary,q)
        for (ident,_),a,b in zip(batch,first,second):
            if a['status']!=b['status'] or sorted(map(canonical,a['variants']))!=sorted(map(canonical,b['variants'])):raise ValueError('nonrepeatable native trace')
            if a['status'] not in ('derived','no_derivation_returned'):raise ValueError('unsupported trace request '+str(ident))
            by_surface=defaultdict(set)
            for v in a['variants']:
                choices={}
                for c in v['rule_choices']:
                    if c['rule'] in choices and choices[c['rule']]!=c['decision']:raise ValueError('contradictory recorded choice')
                    choices[c['rule']]=c['decision']
                signature=hashlib.sha256(canonical(dict(history=v['history'],choices=v['rule_choices'])).encode()).hexdigest()
                by_surface[v['surface_slp1']].add(signature)
            counts['requests']+=1
            counts['returned_variants']+=len(a['variants'])
            counts['surface_history_pairs']+=sum(map(len,by_surface.values()))
            counts['surfaces_with_multiple_returned_histories']+=sum(len(v)>1 for v in by_surface.values())
            rows.append(dict(identity=ident,status=a['status'],surface_histories={k:sorted(v) for k,v in by_surface.items()}))
    return dict(counts=counts,rows=rows,scope='returned trace repeatability for frozen requests, not exhaustive competing derivations',exhaustive_coverage_proven=False)
def main():
    a=argparse.ArgumentParser();a.add_argument('--binary',required=True);a.add_argument('--enabled',required=True);a.add_argument('--raw',required=True);a.add_argument('--alt',required=True);a.add_argument('--output',required=True);a=a.parse_args()
    b=bridge(a.binary,a.enabled);v=vedic(a.binary,a.raw,a.alt)
    t=trace_inventory(a.binary)
    result=dict(bridge=b,vedic=v,trace_inventory=t,official_release_authorized=False)
    Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(source_replacements=len(b['source_replacements']),source_helper_exact=len(b['source_helper_exact']),vedic={k:v0 for k,v0 in v.items() if k not in ('rows','requests','archived_output_drifts')},archive_drifts=len(v['archived_output_drifts']),trace_counts=t['counts'])))
if __name__=='__main__':main()
