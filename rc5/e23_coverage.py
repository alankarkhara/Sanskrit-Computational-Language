"""Audit original E2 adapter and extend native RC4 all/any guard coverage only.
Do not present new RC5 policies as archived RC4 capabilities.
"""
from collections import Counter
from rc5.e2 import manifest
from rc5.e2_comparison import hint
from core080.paragraph_guards_rc4 import normalize_guard,evaluate_guard

def native_hint(case):
    g=case['group'];e=case['evidence']
    if g=='quantified' and e['mode'] in ('all','any'):
        tree=normalize_guard({e['mode']:e['members']},lambda x:x)
        truth=evaluate_guard(tree,lambda x:e['facts'].get(x))
        return dict(coverage='native_rc4_guard_projection',analysis=dict(truth=truth,status='hold' if truth is None else 'condition_met' if truth else 'condition_not_met'))
    if g in ('clause','temporal','workflow'):
        return dict(coverage='original_partial_adapter',analysis=hint(case,'rc4'))
    return dict(coverage='not_integrated',analysis=None)

def audit():
    rows=[]
    for c in manifest():
        h=native_hint(c);rows.append(dict(id=c['id'],group=c['group'],**h,expected=c['expected'],exact_projection_match=h['analysis']==c['expected'] if h['coverage']=='native_rc4_guard_projection' else None))
    return dict(rows=rows,coverage=dict(Counter(r['coverage'] for r in rows)))
