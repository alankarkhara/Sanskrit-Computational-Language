"""Synthetic, exhaustive within the enumerated finite templates; not independent cases."""
import json,itertools,collections
from rc5.canonical import compile_clause,encode,compact_json,canonical
from rc5.extended_canonical import compile_extended
from rc5.morph_transport import encode as pack,decode as unpack
from rc5.e11 import render,manifest

def run():
    sources=[('E12',x['source']) for x in manifest()['cases']]
    for actor in ('rāmaḥ','sītā','devau','rāmāḥ'):
        verb={'devau':'paṭhataḥ','rāmāḥ':'paṭhanti'}.get(actor,'paṭhati')
        for obj in ('pustakam','phalam','pustake','phalāni'):
            sources.append(('base',f'{actor} {obj} {verb}'))
    for obj in ('pustakam','phalam'):
        for ext in ('sītayā saha','rāmāt vinā','rāma,','navam','navaḥ'):
            sources.append(('extended',f'rāmaḥ {obj} {ext} paṭhati'))
    sources.extend([('ambiguous','rāmaḥ devaḥ gacchati'),('ambiguous','rāmau devau paṭhataḥ'),('unsupported','rāmaḥ nonsense paṭhati')])
    rows=[]
    for group,source in sources:
        r=(compile_extended if group=='extended' else compile_clause)(source)
        row=dict(group=group,source=source,status=r['status'],candidate_count=len(r.get('candidates',[])),candidates=[])
        for ir in r.get('candidates',[]):
            try:
                w=pack(ir); same=unpack(w)==ir
                old=encode(ir) if group!='extended' else 'X5|'+canonical(ir)
                j=compact_json(ir) if group!='extended' else canonical(ir)
                row['candidates'].append(dict(wire=w,mode='explicit' if w.startswith(('S5|','X5|')) else 'inflected',exact=same,bytes=len(w.encode()),prior_bytes=len(old.encode()),json_bytes=len(j.encode())))
            except Exception as e: row['candidates'].append(dict(exact=False,error=repr(e)))
        rows.append(row)
    return rows
if __name__=='__main__':
    rows=run();print(json.dumps(rows,ensure_ascii=False,indent=2))
