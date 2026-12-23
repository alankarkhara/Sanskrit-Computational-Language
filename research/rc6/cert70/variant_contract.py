"""Exact source-scoped diagnostic comparison; preserves all variants on disagreement."""
from collections import defaultdict

def compare(case, result):
    """Never filter a derivation or conflate observed forms with independent approval."""
    if result.get('authorized') is not False or result.get('executed') is not False:
        raise ValueError('invalid non-authorizing native envelope')
    if result.get('request') != case['request']:
        raise ValueError('native request mismatch')
    expected=set(case['expected'])
    observed=defaultdict(list)
    for variant in result.get('variants',[]):
        observed[variant['surface_slp1']].append([h['code'] for h in variant['history']])
    discrepancy=[]
    if result.get('status') != case['status']:
        discrepancy.append('native status mismatch')
    if missing:=expected-set(observed): discrepancy.append({'missing':sorted(missing)})
    if extra:=set(observed)-expected: discrepancy.append({'additional':sorted(extra)})
    for surface, spec in case.get('paths',{}).items():
        if surface not in expected: raise ValueError('path constraint for undeclared surface')
        for trace in observed.get(surface,[]):
            if any(rule not in trace for rule in spec.get('requires',[])):
                discrepancy.append({'surface':surface,'missing_required_rule':spec['requires']})
            if any(rule in trace for rule in spec.get('forbids',[])):
                discrepancy.append({'surface':surface,'forbidden_rule':spec['forbids']})
            for first,second in spec.get('precedes',[]):
                if first not in trace or second not in trace or trace.index(first)>=trace.index(second):
                    discrepancy.append({'surface':surface,'invalid_precedence':[first,second]})
    held=bool(case.get('hold_reason'))
    state='blocked_discrepancy' if discrepancy else ('held_source_scope' if held else 'bounded_diagnostic_pass')
    return {'id':case['id'],'groups':case['groups'],'state':state,'expected':sorted(expected),
            'observed':sorted(observed),'observed_paths':dict(observed),
            'discrepancies':discrepancy,'hold_reason':case.get('hold_reason'),
            'sources':case['sources'],'native_status':result.get('status'),
            'independently_approved':False,'normative_authorized':False,
            'authorized':False,'executed':False}
