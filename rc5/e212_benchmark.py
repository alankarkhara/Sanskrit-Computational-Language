"""Fresh local E5.2 transport comparison on the unchanged E2.6 manifest."""
import argparse,json,time,statistics
from pathlib import Path
from collections import Counter
from rc5.canonical import canonical
from rc5.e26_pipeline import manifest,compute_body,seal,_correct
from rc5.e211_wire import encode_record as previous_encode,FORMATS
from rc5.e212_wire import encode_record,verify_wire,_source
from rc5.e11 import strict_json

def run(cases=None):
    cases=manifest() if cases is None else cases;rows=[]
    for e in cases:
        body=compute_body(e);rec=seal(body);s=_source(e)
        for fmt in FORMATS:
            row=dict(id=e['case']['id'],group=e['case'].get('group',e['kind']),arm=fmt,correct=False,authorized=False,executed=False)
            try:
                old=previous_encode(rec,fmt);start=time.perf_counter();wire=encode_record(rec,fmt,s);verified=verify_wire(wire,fmt,e);seconds=time.perf_counter()-start
                analysis=strict_json(wire)['record']['body']['analysis'];recipe=type(analysis.get('candidates')) is dict
                row.update(correct=_correct(e,verified) and canonical(body)==canonical(verified),wire_bytes=len(wire.encode()),prior_wire_bytes=len(old.encode()),codec_and_revalidation_seconds=seconds,source_recipe=recipe,wire=wire)
            except Exception as exc:row['error']=repr(exc)
            rows.append(row)
    sums={}
    for fmt in FORMATS:
        g=[r for r in rows if r['arm']==fmt];valid=[r for r in g if 'wire_bytes' in r]
        sums[fmt]=dict(cases=len(g),correct=sum(r['correct'] for r in g),wire_bytes=sum(r['wire_bytes'] for r in valid),prior_wire_bytes=sum(r['prior_wire_bytes'] for r in valid),source_recipes=sum(r['source_recipe'] for r in valid),median_codec_and_revalidation_seconds=statistics.median(r['codec_and_revalidation_seconds'] for r in valid) if valid else None)
    return dict(classification='unchanged synthetic development manifest; deterministic transport; no inference or independent cases',rows=rows,totals=sums)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();r=run()
    with Path(a.output).open('x',encoding='utf8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    print(json.dumps(r['totals'],indent=2));raise SystemExit(0 if all(x['correct']==x['cases'] for x in r['totals'].values()) else 1)
