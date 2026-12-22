"""Cumulative source-linked census; trace participation is not full implementation."""
import csv,json,sys
from rc6.panini_catalog import load
from rc6.morphology_c3 import derive_present,DERIVATION_SOURCE
def build():
    traces={}
    for root in ('paṭh','bhū','nī'):
        for step in derive_present(root,lakara='laṭ',voice='active',person='prathama',number='ekavacana')['steps']:
            for i in step['sutras']: traces.setdefault(i,set()).add(step['operation'])
    rows=load()
    assert set(traces)<= {r['sutra_id'] for r in rows}
    for r in rows:
        i=r['sutra_id']
        r.update(c3_status='bounded_serial_trace' if i in traces else 'unchanged',
                 c3_scope='; '.join(sorted(traces.get(i,[]))),c3_source=DERIVATION_SOURCE if i in traces else '',
                 c3_code='rc6/morphology_c3.py:derive_present' if i in traces else '',
                 c3_test='rc6/test_c3.py:test_three_root_serial_derivation' if i in traces else '')
    return rows
def summary(rows):
    linked=sum(r['c2_status']!='indexed_only' or r['c3_status']!='unchanged' for r in rows)
    return dict(edition_ids=len(rows),c3_trace_ids=sum(r['c3_status']!='unchanged' for r in rows),
                new_source_linked_ids=sum(r['c2_status']=='indexed_only' and r['c3_status']!='unchanged' for r in rows),
                distinct_source_linked_ids=linked,indexed_only=len(rows)-linked,fully_implemented_sutras_claimed=0)
if __name__=='__main__':
    rows=build()
    if len(sys.argv)>1:
        with open(sys.argv[1],'w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(summary(rows),indent=2))
