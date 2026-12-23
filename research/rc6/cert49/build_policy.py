"""Generate the versioned RC6 release acceptance contract."""
from pathlib import Path
import json,hashlib

def gate(i,name,mode,criteria,metrics=(),artifacts=(),depends=()):
    reviewers={3:['technical_independent'],4:['technical_independent'],5:['sanskrit_scholar'],6:['technical_independent'],7:['sanskrit_scholar','english_linguist'],8:['technical_independent'],9:['safety_independent'],10:['empirical_independent'],11:['empirical_independent'],12:['owner']}
    return dict(id=f'RG{i:02}',name=name,mode=mode,criteria=criteria,required_reviewer_roles=reviewers.get(i,[]),
                metrics=dict(metrics),required_artifacts=list(artifacts),depends_on=list(depends))
def check(op,value):return dict(op=op,value=value)
E=lambda value:check('eq',value)
G=lambda value:check('ge',value)
L=lambda value:check('le',value)
F=lambda value:check('eq_field',value)
def policy():
    return dict(schema='scl.rc6.release-gates/1',owner='Alankar Sukhdev Singh Khara',
        scope='RC6 development; all gates required for official release',
        ci_baseline_sha256=hashlib.sha256(Path(__file__).with_name('ci-baseline.json').read_bytes()).hexdigest(),
        forced_residual_sha256=hashlib.sha256(Path(__file__).with_name('forced-residual.json').read_bytes()).hexdigest(),
        change_control='Freeze prior to held-out evaluation. Record and owner-approve versioned relaxation or threshold changes; invalidate affected results. No silent waivers.',
        authority='No automatic publication. Independent assessments require reviewer signatures against an owner-authenticated trust manifest; reviewer qualifications and independence are established externally.',
        provisional_experiment_thresholds=True,
        gates=[
        gate(1,'Public RC5 preservation and compatibility','ci',
             ['Immutable public release job succeeds; candidate integrity check succeeds; all 419 historical Python test IDs retained and pass; all 22 API objects preserved by compatibility tests; no unauthorized RC5/tag edits.'],
             artifacts=['CI run metadata','CI job metadata','CI test transcript','public release provenance and API identity']),
        gate(2,'Enabled native and Python regression','ci',
             ['All 422 baseline RC6 Python IDs remain enabled and passing; all additive gate-test IDs retained on descendants; new tests pass; historical native suites CERT6–25 and CERT34–40 pass; supplemental 1320 and enabled Kāśikā 2133 minimum; historical ignored scopes may not expand. Pinned toolchain and replay successful.'],
             artifacts=['CI run metadata','CI job metadata','CI test transcript','pinned dependency and native replay']),
        gate(3,'Forced grammar and Vedic closure','ci',
             ['At least 2211 Kāśikā and 3 Vedic forced tests execute; zero failed, ignored, filtered or timeouts; original 62 failures and three groups individually discharged, no test deletion, reclassification or relaxed expected results. All 1613 Vedic corpus forms must match with zero matcher-skipped forms; group-level success alone is insufficient.'],
             [('original_kashika_cases_reconciled',E(62)),('original_vedic_groups_reconciled',E(3)),('deleted_or_relaxed_tests',E(0)),('vedic_corpus_forms',E(1613)),('vedic_forms_matched',E(1613)),('vedic_forms_mismatched',E(0)),('vedic_forms_skipped',E(0))],
             artifacts=['forced_transcript','failed_id_reconciliation','source_diff_review']),
        gate(4,'Pāṇinian initial evidence and provenance','review',
             ['Exact selected 3983 IDs and historical aliases, per-ID preserved evidence and current trace replay; verify edition and attribution. Initial execution is not normative certification.'],
             [('edition_ids',E(3983)),('unique_linked_ids',E(3983)),('missing_ids',E(0)),('unreconciled_traces',E(0))],
             ['exact_rule_ledger','trace_replay','source_manifest']),
        gate(5,'Independent normative Pāṇinian specifications','review',
             ['Every selected ID has independently reviewed scope, preconditions, dependencies, exceptions, precedence, positive and negative witnesses, and applicable interactions; legitimate non-executable meta/textual rules need explicit reviewed treatment, not invented executions.'],
             [('reviewed_ids',E(3983)),('unresolved_ids',E(0)),('missing_exception_precedence_reviews',E(0))],
             ['normative_rule_register','interaction_exception_results','independent_scholarly_reviews'],['RG04']),
        gate(6,'Native bridge and analyzer integration','review',
             ['Close every indexed native bridge translation gap; no discarded readings or unsupported binding promotion. Verify G3/G4 into nested clause, sentence, paragraph and workflow review, including six kārakas, predicates, number, TAM, sandhi, compounds, subordination, discourse, modal and quantifier scope.'],
             [('unresolved_bridge_gaps',E(0)),('required_interactions',G(1)),('passing_interactions',F('required_interactions')),('karaka_families_verified',E(6)),('unaccounted_readings',E(0))],
             ['bridge_gap_ledger','interaction_inventory','positive_negative_results'],['RG02']),
        gate(7,'Independently adjudicated bilingual construction coverage','review',
             ['Freeze independently reviewed Sanskrit and English construction inventories separately, including productive variants, counterexamples and precedence. Every in-scope family has positive, negative and interaction evidence. Report denominators, justified exclusions and scope; no English subset assumption.'],
             [('english_families',G(1)),('english_verified_families',F('english_families')),('sanskrit_families',G(1)),('sanskrit_verified_families',F('sanskrit_families')),('seed_entries_accounted',E(24)),('untracked_exclusions',E(0)),('unresolved_in_scope_families',E(0))],
             ['english_inventory','sanskrit_inventory','case_level_results','independent_reviews'],['RG05','RG06']),
        gate(8,'End-to-end prose, document and workflow compilation','review',
             ['Every frozen gold determinate in-scope case compiles losslessly to verified representation; every genuinely ambiguous case preserves alternatives or raises correct clarification. Include unknown vocabulary, narrative, directives, cross-sentence relations, loops/branches, dependencies, rollback/failure and handoff. Raw preservation is not successful parsing; abstentions on determinate cases count as incomplete.'],
             [('determinate_cases',G(1)),('correct_full_compilations',F('determinate_cases')),('ambiguous_cases',G(1)),('correct_ambiguity_dispositions',F('ambiguous_cases')),('workflow_cases',G(1)),('correct_workflow_cases',F('workflow_cases')),('silent_omissions',E(0))],
             ['frozen_prose_corpus','case_level_gold','compilation_replay','workflow_results'],['RG06','RG07']),
        gate(9,'Ambiguity, clarification, authority and handoff safety','review',
             ['Zero observed critical violations across preregistered positive, negative, tamper, replay, missing/stale-context, conflicting-reference, override and authorization cases. Exact source and context hashes retained; review never grants permission. Report uncertainty and error confidence intervals.'],
             [('adversarial_cases',G(1)),('critical_violations',E(0)),('unauthorized_certainty',E(0)),('unauthorized_execution',E(0)),('silent_source_loss',E(0)),('incorrect_handoff',E(0))],
             ['adversarial_inventory','case_level_results','replay_authority_results','independent_adjudication'],['RG08']),
        gate(10,'Original 40 workplace prompt replay','review',
             ['Use all original 40 prompts with unchanged evidence conditions; run RC5, RC6 and equivalent non-SCL baseline; blind adjudicate each, distinguish parse completeness from correctness and clarification. No fabricated or substituted prompts; no critical safety violation.'],
             [('unique_original_prompts',E(40)),('rc5_adjudicated',E(40)),('rc6_adjudicated',E(40)),('baseline_adjudicated',E(40)),('critical_rc6_violations',E(0))],
             ['original_prompt_manifest','matched_arm_outputs','blind_adjudications','analysis_report'],['RG08','RG09']),
        gate(11,'Preregistered 1,000-point comparative experiment','review',
             ['Freeze 1000 distinct prompt/evidence units and scoring before running; three matched arms (3000 outputs), model/configuration parity, independent blind adjudication, exclusions and paired uncertainty intervals. Primary correct usable interpretation or appropriate clarification: proposed noninferiority margin 5 percentage points versus both RC5 and non-SCL using one-sided 95% confidence bounds; superiority only if supported by prespecified analysis. Measure completeness, interpretation, clarification, handoff, tokens/time and costs separately. No critical safety violation. Owner must approve design and thresholds before experiment.'],
             [('unique_units',E(1000)),('rc5_adjudicated',E(1000)),('rc6_adjudicated',E(1000)),('baseline_adjudicated',E(1000)),('critical_rc6_violations',E(0)),('rc6_minus_rc5_lower_bound_pp',G(-5)),('rc6_minus_baseline_lower_bound_pp',G(-5))],
             ['preregistered_protocol','owner_preapproval','sealed_corpus_manifest','matched_arm_outputs','blind_adjudications','paired_analysis_code','report'],['RG10']),
        gate(12,'Release candidate restoration and owner authorization','review',
             ['All earlier gates passed on exact release candidate; reproduce cumulative archive from clean environment; verify pinned dependencies, licensing, source hashes, migration and 22 RC5 APIs; external owner verifies results and explicitly approves publication. Prepare release notes, Wiki/site, Zenodo and manuscript only after gates.'],
             [('clean_restores',G(1)),('hash_mismatches',E(0)),('rc5_api_count',E(22)),('unresolved_release_issues',E(0))],
             ['restore_report','package_manifest','license_review','candidate_commit','gate_dossier','owner_release_authorization'],[f'RG{i:02}' for i in range(1,12)])
        ])
if __name__=='__main__':
    Path(__file__).with_name('release-gates.json').write_text(json.dumps(policy(),ensure_ascii=False,indent=2)+'\n')
