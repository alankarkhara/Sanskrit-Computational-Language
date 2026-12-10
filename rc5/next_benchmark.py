import json,time,statistics,hashlib
from pathlib import Path
from rc5 import morph_next as new,morph_transport as old
from rc5.canonical import compile_clause,canonical
from rc5.extended_canonical import compile_extended
from rc5.e11 import manifest
from rc5.morph_benchmark import run as previous

CASES=[('tam',f'rāmaḥ pustakam {v}',{},'single') for v in ('paṭhati','apaṭhat','paṭhiṣyati','paṭhatu','paṭhet')]+[
('tam','rāmau phalam ānayatām',{},'ambiguous'),('tam','rāmeṇa pustakam paṭhitavyam',{},'single'),
('krt','rāmaḥ pustakam paṭhitum gacchati',{},'reviewable'),('krt','rāmaḥ pustakam paṭhitum icchati',{},'reviewable'),('krt','pustakam paṭhitvā ; rāmaḥ gacchati',{},'reviewable'),('krt','ahaṃ grantham paṭhitum icchāmi',{},'clarification_required'),('krt','dātum gacchati',{},'clarification_required'),
('compound','pītāmbaram',{},'ambiguous'),('compound','pītāmbaram',{'referent_scope':'head'},'single'),('compound','pītāmbaram',{'referent_scope':'external'},'single'),
('sandhi','rāmātra',{'vocabulary':['rāma','rāmā','atra'],'keep_whole':True},'unresolved'),('sandhi','nīlotpala',{'vocabulary':['nīla','utpala'],'keep_whole':True},'single'),('sandhi','nīlotpala',{'vocabulary':['nīla'],'keep_whole':True},'no_licensed_split')]

def run():
    rows=[]
    for k,s,c,expected in CASES:
        try:
            w,r=new.pack_report(k,s,c); actual=new.unpack_report(w); recipe=canonical([k,s,c]); rows.append(dict(kind=k,source=s,context=c,expected=expected,status=r['status'],exact=actual==r,correct=actual==r and r['status']==expected,wire=w,wire_bytes=len(w.encode()),json_recipe_bytes=len(recipe.encode()),full_report_bytes=len(canonical(r).encode()),report=r))
        except Exception as e: rows.append(dict(kind=k,source=s,correct=False,error=repr(e)))
    irs=[]
    for row in previous():
        r=(compile_extended if row['group']=='extended' else compile_clause)(row['source']); irs.extend(r.get('candidates',[]))
    # Test every old candidate, including explicit fallback, then compare cold/warm timing.
    fidelity=[]
    for ir in irs:
        w=new.encode(ir); fidelity.append(dict(wire=w,exact=new.decode(w)==ir,old_equal=w==old.encode(ir),fallback=w.startswith(('S5|','X5|'))))
    timing={}
    for label,enc,dec,cold in [('original',old.encode,old.decode,False),('cache_cold',new.encode,new.decode,True),('cache_warm',new.encode,new.decode,False)]:
        new.clear()
        if label=='cache_warm':
            for ir in irs: dec(enc(ir))
        samples=[]
        for rep in range(20):
            for ir in irs:
                if cold:new.clear()
                t=time.perf_counter_ns();w=enc(ir);out=dec(w);samples.append(time.perf_counter_ns()-t)
                assert out==ir
        timing[label]=dict(n=len(samples),median_ns=statistics.median(samples),samples_ns=samples)
    return dict(classification='synthetic source-replay and local codec timing; not model inference',reports=rows,fidelity=fidelity,timing=timing)
if __name__=='__main__':
    r=run(); Path('rc5/next_results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)); print([(x['source'],x.get('status'),x['correct']) for x in r['reports']]);print(len(r['fidelity']),sum(x['fallback'] for x in r['fidelity']));print({k:v['median_ns'] for k,v in r['timing'].items()})
