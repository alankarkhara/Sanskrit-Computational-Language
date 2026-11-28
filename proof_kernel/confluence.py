"""Conservative compiler-rule admission via first-order critical-pair checker.
Can certify a strictly size-decreasing left-linear subset only. Does not claim
full Pāṇinian precedence, modulo AC, or conditional rewriting confluence.
"""
from .rewrites import Fun,Var,Rule,certify

def lower(t):
    kind=t[0]
    if kind=='name':return Var(t[1])
    if kind=='literal':
        if type(t[1]) is not int:raise ValueError('literal outside supported integer rules')
        return Fun('int:'+str(t[1]))
    if kind=='unary':return Fun('unary:'+t[1],(lower(t[2]),))
    if kind=='binary':return Fun('binary:'+t[1],(lower(t[2]),lower(t[3])))
    raise ValueError('unsupported rule syntax')
def analyze_rules(rules):
    try:
        lowered=[Rule(r[1],lower(r[3]),lower(r[4])) for r in rules]
        report=certify(lowered,max_states=10000)
        return {'supported':True,'confluence_certified':report['confluence_certified'],
                'termination_certified':True,'critical_pair_count':len(report['critical_pairs']),
                'critical_pairs_joinable':sum(int(p['joinable']) for p in report['critical_pairs']),
                'method':report['method'],'scope':'unprioritized first-order TRS; excludes built-in arithmetic evaluation'}
    except (ValueError,RuntimeError,RecursionError) as exc:
        return {'supported':False,'confluence_certified':False,'termination_certified':False,
                'reason':str(exc),'scope':'no proof for this rule set'}
