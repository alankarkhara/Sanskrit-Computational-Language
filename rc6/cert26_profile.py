"""Reproduce full finite-profile native/compatibility comparison; retain differences."""
import json, os
from rc6.g3_clause import Grammar

def compare(binary):
    g=Grammar.with_native(binary);c=Grammar()
    def norm(index):
        return {surface:{key:{k:v for k,v in record.items() if k!='trace_ids'} for key,record in entries.items()} for surface,entries in index.items()}
    def differences(a,b):
        return {key:dict(native=list(a.get(key,{}).values()),compat=list(b.get(key,{}).values())) for key in sorted(a.keys()|b.keys()) if a.get(key)!=b.get(key)}
    a,b=norm(g.nom),norm(c.nom);u,v=norm(g.pred),norm(c.pred)
    return dict(native_stats=g.stats,compat_stats=c.stats,native_errors=g.failures,compat_errors=c.failures,
                native_nominal_forms=len(a),compat_nominal_forms=len(b),native_predicate_forms=len(u),compat_predicate_forms=len(v),
                nominal_differences=differences(a,b),predicate_differences=differences(u,v))
if __name__=='__main__': print(json.dumps(compare(os.environ['SCL_NATIVE_BINARY']),ensure_ascii=False,indent=2))
