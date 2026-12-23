"""Join CERT69 unresolved proposals to CERT70 probe checks with fail-closed scope."""
import json
from collections import Counter
from pathlib import Path
from cases import CASES

HERE=Path(__file__).resolve().parent
RESOLUTIONS={
 '2.1.6':'5.4.109 explicitly makes the neuter -an avyayibhava ending optional. Both source control compounds and sabrahma/m pass exact sets with acceptance/absence of the rule. All original CERT66 examples preserved; broader semantic classes not certified.',
 '3.4.96':'7.3.70 independently licenses optional deletion in leṭ; the two binary choices cross to exactly the four dhā variants, with distinct traces. Vedic attestations do not by themselves exhaust all productive combinations.',
 '6.1.109':'1.1.16 with 6.1.125 gives retained o, 6.1.78 gives av, and optional late 8.3.19 gives vA-y-a-i sequence with v deleted. Both vocatives return exact three paths. The latter is not a new single ai vowel substitution.',
 '6.4.11':'6.4.11 explicitly discusses optional nonapplication of compound ending; 5.4.154 licenses kap for remaining bahuvrihis. Explicit Uṇādi kvip (not ordinary Kṛt kvip) produces exact original corrected two forms, each with its own trace.',
 '6.4.149':'Exact single matsI feminine result and sUrI positive, complementing CERT67 nested suffix/meaning/trace controls. Scope of all feminine lexical entries is not certified.',
 '6.4.62':'All five tense/affix cases produce four legacy outputs. The long retained-Ric branch carries Dhatupatha 01.0938 śamo darśane, a semantic qualifier not established by input. A typed darshana/non-darshana distinction is required before treating a result as a resolved meaning.',
 '7.2.53':'7.2.56 supplies optional iṭ in ktvā, 7.2.15 blocks it in nishtha outside worship; 8.2.48 supplies non-apadana n substitution. Six exact case/trace tests pass. The motion context is a union of unresolved apadana and non-apadana senses, not a single fully typed interpretation.',
 '8.2.33':'7.2.45 explicitly illustrates the third iṭ alternative for all four roots. Four root-specific probes reproduce all three branches with distinct traces. Existing commented-out muh kvip assertion is not claimed to have been executed.',
 '8.2.36':'7.2.44 and 7.2.35 account for optional iṭ paths; 6.4.47 explicitly gives bhrasj alternatives across all three suffixes; 7.2.114 supports mrj vrddhi. Nine new exact branch probes pass alongside original full group.',
 '8.2.37':'7.3.73 explicitly licenses optional ksa disappearance in dental Atmanepada for duh/guh; 8.3.79 licenses optional retroflexion after iṭ and 8.2.41 accounts for k before s. Exact 4/2 aorist inventories and trace constraints pass.',
 '8.2.47':'Typed prati paths reproduce source 6.1.25 and 8.2.47; untyped input produces pratiSyAna and misses both typed candidates. This is not safely resolved; require explicit meaning and a source-correct ambiguity-preserving fallback.',
 '8.2.58':'Typed vitta and vinna both exact. Legacy untyped input gives vidita and vinna, omitting vitta. General iṭ trace is not sufficient to equate meanings. Require precise source sense or preserve uncertainty rather than promote this union.',
 '8.4.63':'Cited Kāśikā examples contain dental-retained and aspirated forms; research profile also derives palatal nonaspirated via accept 8.4.40 and decline 8.4.63. This third form is not demonstrated invalid, but source exact-set equality is not established. Preserve all outputs and require an authoritative profile choice.',
 'cert59_review_8_4_63_attested_membership':'Same unresolved profile as 8.4.63; membership alone is insufficient. Raw legacy and opt-in research profiles remain separated.'}

def group_key(historical):
    name=historical.split('::',1)[1]
    return name.removeprefix('sutra_').replace('_','.') if name.startswith('sutra_') else name

def summarize(prior, probes, sources, cases=CASES):
    previous={group_key(r['historical_id']):r for r in prior['rows'] if r['developer_disposition']=='open_scope'}
    if set(previous)!=set(RESOLUTIONS): raise ValueError('open group inventory mismatch')
    src={s['page'] for s in sources}
    if len(src)!=len(sources): raise ValueError('duplicate source identity')
    expected={c['id']:c for c in cases}
    rows={r['id']:r for r in probes['rows']}
    if len(rows)!=len(probes['rows']) or set(rows)!=set(expected):raise ValueError('case inventory mismatch')
    for id,r in rows.items():
        c=expected[id]
        if r['groups']!=c['groups'] or r['sources']!=c['sources'] or not set(r['sources'])<=src:
            raise ValueError('missing group or source link')
        if any(r[k] is not False for k in ('independently_approved','normative_authorized','authorized','executed')):
            raise ValueError('unauthorized escalation')
        if r['state'] not in ('bounded_diagnostic_pass','held_source_scope','blocked_discrepancy'):
            raise ValueError('invalid probe state')
        if r['state']=='bounded_diagnostic_pass' and (r['discrepancies'] or r['hold_reason'] or c['hold_reason']):
            raise ValueError('held or discrepant case cannot pass')
    outcomes=[]
    for k,old in previous.items():
        rr=[r for r in rows.values() if k in r['groups']]
        if not rr:raise ValueError('proposal without targeted checks')
        closed=all(r['state']=='bounded_diagnostic_pass' for r in rr)
        outcomes.append({'historical_id':old['historical_id'],'developer_disposition':'supported_bounded' if closed else 'open_scope','probe_ids':[r['id'] for r in rr],'reason':RESOLUTIONS[k],'independent_approval':False})
    resolved=sum(r['developer_disposition']=='supported_bounded' for r in outcomes)
    return {'prior_open':len(previous),'new_bounded_support':resolved,'still_open':len(previous)-resolved,'total_bounded_support':prior['supported_bounded']+resolved,
            'total_proposals':prior['developer_source_reviewed'],'probe_counts':dict(Counter(r['state'] for r in rows.values())),
            'independent_approvals':0,'historical_score_adjusted':False,'normative_gate_authorized':False,'release_authorized':False,'rows':outcomes}

if __name__=='__main__':
    prior=json.loads((HERE.parent/'cert69/adjudication-result.json').read_text())
    probes=json.loads((HERE/'probe-results.json').read_text())
    sources=json.loads((HERE/'source-index.json').read_text())
    print(json.dumps(summarize(prior,probes,sources),indent=2))
