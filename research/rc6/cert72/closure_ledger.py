"""Add bounded source-profile dispositions without regrading frozen results."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
OPEN={'kashika_8_4::sutra_8_4_63','kashika_8_4::cert59_review_8_4_63_attested_membership'}
P='kasika_cited_examples';Q='kaumudi_composition'
EXPECTED={
    'agnicit':{P:['agnicicCete','agnicitSete'],Q:['agnicicCete','agnicicSete']},
    'somasut':{P:['somasucCete','somasutSete'],Q:['somasucCete','somasucSete']},
}
def summarize(previous,native):
    prior=previous['rows']
    if len(prior)!=47 or len({r['historical_id'] for r in prior})!=47 or previous['bounded_substantive']!=45:
        raise ValueError('historical inventory mismatch')
    if {r['historical_id'] for r in prior if r['cert71']=='held_normative_inventory'}!=OPEN:
        raise ValueError('unexpected hold inventory')
    if any(r['independent_approval'] is not False for r in prior):raise ValueError('prior unauthorized adjudication')
    rows=native['rows'];by_id={r['id']:r for r in rows}
    if len(rows)!=21 or len(by_id)!=21 or native['total']!=21 or native['passed']!=21:
        raise ValueError('diagnostic inventory mismatch')
    if not native['replay'] or not native['profile_mismatch_rejected']:raise ValueError('replay unavailable')
    for r in rows:
        if not r['passed'] or r['actual']!=r['expected']:raise ValueError('a comparison disagreed')
        for k in ('authorized','executed','normative_authorized','independently_approved','global_exhaustiveness'):
            if r['report'][k] is not False:raise ValueError('authority escalation')
    ids=[]
    for left,sets in EXPECTED.items():
        for profile in (None,P,Q):
            id=left+'_'+str(profile);ids.append(id)
            r=by_id[id];a=r['actual'];review=r['report']
            if (review['words']!=[left,'Sete'] or review['profile']!=profile
                or review['exhaustive_within_model'] is not True or a['profiles']!={k:sorted(v) for k,v in sets.items()}
                or a['research']!=sorted(set(sets[P]+sets[Q]))
                or a['selected']!=sorted(sets[profile] if profile else [])
                or review['profiles'][P]['source_scope']!='exact_named_example_inventory'
                or review['profiles'][Q]['source_scope']!='bounded_composition_inference'):
                raise ValueError('source scope, evidence or inventory mismatch')
    out=[]
    for row in prior:
        o=dict(row)
        if row['historical_id'] in OPEN:
            o.update(cert72='bounded_source_profile_adjudication',cert72_cases=ids,
                     resolution='Exact named-example Kāśikā inventory plus independently modeled Kaumudī composition; profile selection explicit. No universal exclusion claim.')
        else:o['cert72']='preserved_bounded'
        out.append(o)
    return dict(total=len(out),bounded_substantive=len(out),safe_operational_dispositions=len(out),
                bounded_adjudication_open=0,universal_normative_inventory_certified=False,
                independent_approvals=0,historical_scores_adjusted=False,release_authorized=False,rows=out)
if __name__=='__main__':
    read=lambda p:json.loads(Path(p).read_text())
    print(json.dumps(summarize(read(HERE.parent/'cert71/closure-result.json'),read(sys.argv[1])),indent=2))
