"""Compose, without regrading, bounded CERT70 evidence and CERT71 safe routes."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
OPEN_GROUPS={'6.4.62':'bounded_contextual','8.2.47':'bounded_contextual','8.2.58':'bounded_contextual',
             '8.4.63':'held_normative_inventory','cert59_review_8_4_63_attested_membership':'held_normative_inventory'}
def key(id):
    s=id.split('::')[1]
    return s.removeprefix('sutra_').replace('_','.') if s.startswith('sutra_') else s

def summarize(previous,native,prior):
    # Preserve all 47 identities, not just five aggregate counts.
    rows={r['historical_id']:r for r in prior['rows']}
    if len(rows)!=47 or len(prior['rows'])!=47:raise ValueError('historical inventory mismatch')
    old={r['historical_id']:r for r in previous['rows']}
    open_rows={key(id):id for id,r in old.items() if r['developer_disposition']=='open_scope'}
    if set(open_rows)!=set(OPEN_GROUPS) or previous['total_bounded_support']!=42:raise ValueError('CERT70 baseline mismatch')
    if not set(old)<=set(rows):raise ValueError('missing historical identity')
    checks=native['rows']
    if len(checks)!=36 or len({r['id'] for r in checks})!=36:raise ValueError('native test inventory')
    if not native['replay_passed'] or not native['context_mismatch_rejected']:raise ValueError('replay check')
    by_group={g:[] for g in OPEN_GROUPS}
    for r in checks:
        if not r['passed'] or r['actual']!=r['expected']:raise ValueError('native comparison blocked')
        for field in ('authorized','executed','normative_authorized','independently_approved','exhaustive'):
            if r['report'][field] is not False:raise ValueError('authority escalation')
        for g in r['groups']:by_group[g].append(r['id'])
    if any(not cases for cases in by_group.values()):raise ValueError('missing group evidence')
    outcomes=[]
    for id,r in rows.items():
        if id in open_rows.values():
            g=key(id);d=OPEN_GROUPS[g]
            outcomes.append(dict(historical_id=id,cert70='open_scope',cert71=d,safe_handling=True,case_ids=by_group[g],independent_approval=False))
        else:
            is_supported=old[id]['developer_disposition']=='supported_bounded' if id in old else r['developer_disposition']=='supported_bounded'
            if not is_supported:raise ValueError('unexpected prior hold')
            outcomes.append(dict(historical_id=id,cert70='supported_bounded',cert71='preserved_bounded',safe_handling=True,case_ids=[],independent_approval=False))
    return dict(total=len(outcomes),bounded_substantive=sum(r['cert71']!='held_normative_inventory' for r in outcomes),
                safe_operational_dispositions=sum(r['safe_handling'] for r in outcomes),
                normative_inventory_open=2,independent_approvals=0,historical_scores_adjusted=False,
                release_authorized=False,rows=outcomes)
if __name__=='__main__':
    read=lambda p:json.loads(Path(p).read_text())
    print(json.dumps(summarize(read(HERE.parent/'cert70/review-result.json'),read(sys.argv[1]),read(HERE.parent/'cert69/adjudication-result.json')),indent=2))
