"""Deterministic logical file organization, no import-breaking moves."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
RC6=ROOT/'rc6'
GROUPS={
'Public and compatibility surface': '__init__ __main__ runtime taxonomy',
'Pāṇinian registry, native engine and grammar operation adapters':
'g1_registry g2_backend g2_cli native_backend native_clause_deriver native_oracle panini_affix30 panini_c5 panini_case panini_catalog panini_clause28 panini_cli panini_closure31 panini_compounds27 panini_definitions panini_inventory panini_lexical28 panini_meta28 panini_modality27 panini_morph30 panini_nominal28 panini_pada27 panini_phonology29 panini_predicate28 panini_primitives panini_recitation29 panini_relations panini_residual30 panini_source_cert panini_structure27 panini_taddhita29 panini_vedic28 morphology_c3 sandhi_c4',
'Clause analyzer and bounded profiles':
'clause clause_c3 clause_c4 clause_c5 clause_cli g3_clause g3_cli g4_ground g4_cli sanskrit_clause c3_catalog c3_cli c4_catalog c4_cli c5_catalog c5_cli',
'Sentence, paragraph and document analysis':'alankar42 alankar43 alankar44 alankar46 alankar47 alankar48 analyzer31 unified_prose contextual_workflow contextual_workflow_v2',
'Workflow and special-rule services':'workflow workflow_cli plan32 review workplace source_variants sandhi_profiles historical_review',
'Research tools and evidence processing':
'accent_translate33 audit_analyzer31 release_gates fixture_review bridge_translate32 bridge_translate33 bridge_translate87 bridge_translate88 cert26_profile certification code_docs33 gap_index33 kashika_cert kashika_cert3 native_audit32 native_audit33 vedic_probe vedic_inflection82 vedic_inflection83',
}
def generate():
    files={p.stem for p in RC6.glob('*.py')}
    used=set();text=['# RC6 logical file map','',
        'Use this map instead of treating checkpoint suffixes as competing production architectures. Existing source paths are preserved to keep all imports and historical evidence stable. The map is generated and checked for omissions.','',
        '## Source modules','']
    for group,names in GROUPS.items():
        names=names.split()
        if used.intersection(names) or not set(names)<=files:raise ValueError('duplicate or missing module '+group)
        used.update(names)
        text += [f'### {group} ({len(names)})','']
        text += [f'- [{n}.py](../../rc6/{n}.py)' for n in sorted(names)]
        text += ['']
    tests=sorted(x for x in files-used if x.startswith('test_'))
    if files-used!=set(tests):raise ValueError('unclassified modules: '+str(files-used-set(tests)))
    text += [f'### Regression modules ({len(tests)})','']
    text += [f'- [{n}.py](../../rc6/{n}.py)' for n in tests]
    text += ['', '## Directory boundaries','',
        '| Path | Purpose |', '|---|---|',
        '| rc6/ | RC6 runtime, analyzers, registry and test modules listed above |',
        '| rc6-native/ | Native Rust engine and certification runner in GitHub; restored archives may place Rust source separately |',
        '| rc5/, core080/, grammar/, morphology/, language/ | Inherited executable compatibility infrastructure; do not rename or delete |',
        '| proof_kernel/, formal/, tests/ | Inherited proof/validation code; evidence scope remains unchanged |',
        '| docs/rc6/ | Current concise architecture, taxonomy, file map, verification, generated reference; older C2–C5 inventories retained as historical snapshots |',
        '| docs/rc6/g1-source/ | Selected source corpus with provenance and attribution |',
        '| research/rc6/cert*/ | Immutable historical checkpoint evidence and reproduction tooling, not alternate current specifications |',
        '| docs/rc5/ | Original immutable RC5 documentation and rule accounting |',
        '| .github/workflows/ | Regression and evidence gates |','',
        'Do not commit Python caches, local restore trees or transient outputs in the runtime source directory. Public facade is rc6.runtime; old imports keep their original semantics.']
    return '\n'.join(text)+'\n'
if __name__=='__main__':
    (ROOT/'docs/rc6/RC6_FILE_MAP.md').write_text(generate())
