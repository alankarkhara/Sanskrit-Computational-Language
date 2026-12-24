# RC6 logical file map

Use this map instead of treating checkpoint suffixes as competing production architectures. Existing source paths are preserved to keep all imports and historical evidence stable. The map is generated and checked for omissions.

## Source modules

### Public and compatibility surface (4)

- [__init__.py](../../rc6/__init__.py)
- [__main__.py](../../rc6/__main__.py)
- [runtime.py](../../rc6/runtime.py)
- [taxonomy.py](../../rc6/taxonomy.py)

### Pāṇinian registry, native engine and grammar operation adapters (34)

- [g1_registry.py](../../rc6/g1_registry.py)
- [g2_backend.py](../../rc6/g2_backend.py)
- [g2_cli.py](../../rc6/g2_cli.py)
- [morphology_c3.py](../../rc6/morphology_c3.py)
- [native_backend.py](../../rc6/native_backend.py)
- [native_clause_deriver.py](../../rc6/native_clause_deriver.py)
- [native_oracle.py](../../rc6/native_oracle.py)
- [panini_affix30.py](../../rc6/panini_affix30.py)
- [panini_c5.py](../../rc6/panini_c5.py)
- [panini_case.py](../../rc6/panini_case.py)
- [panini_catalog.py](../../rc6/panini_catalog.py)
- [panini_clause28.py](../../rc6/panini_clause28.py)
- [panini_cli.py](../../rc6/panini_cli.py)
- [panini_closure31.py](../../rc6/panini_closure31.py)
- [panini_compounds27.py](../../rc6/panini_compounds27.py)
- [panini_definitions.py](../../rc6/panini_definitions.py)
- [panini_inventory.py](../../rc6/panini_inventory.py)
- [panini_lexical28.py](../../rc6/panini_lexical28.py)
- [panini_meta28.py](../../rc6/panini_meta28.py)
- [panini_modality27.py](../../rc6/panini_modality27.py)
- [panini_morph30.py](../../rc6/panini_morph30.py)
- [panini_nominal28.py](../../rc6/panini_nominal28.py)
- [panini_pada27.py](../../rc6/panini_pada27.py)
- [panini_phonology29.py](../../rc6/panini_phonology29.py)
- [panini_predicate28.py](../../rc6/panini_predicate28.py)
- [panini_primitives.py](../../rc6/panini_primitives.py)
- [panini_recitation29.py](../../rc6/panini_recitation29.py)
- [panini_relations.py](../../rc6/panini_relations.py)
- [panini_residual30.py](../../rc6/panini_residual30.py)
- [panini_source_cert.py](../../rc6/panini_source_cert.py)
- [panini_structure27.py](../../rc6/panini_structure27.py)
- [panini_taddhita29.py](../../rc6/panini_taddhita29.py)
- [panini_vedic28.py](../../rc6/panini_vedic28.py)
- [sandhi_c4.py](../../rc6/sandhi_c4.py)

### Clause analyzer and bounded profiles (16)

- [c3_catalog.py](../../rc6/c3_catalog.py)
- [c3_cli.py](../../rc6/c3_cli.py)
- [c4_catalog.py](../../rc6/c4_catalog.py)
- [c4_cli.py](../../rc6/c4_cli.py)
- [c5_catalog.py](../../rc6/c5_catalog.py)
- [c5_cli.py](../../rc6/c5_cli.py)
- [clause.py](../../rc6/clause.py)
- [clause_c3.py](../../rc6/clause_c3.py)
- [clause_c4.py](../../rc6/clause_c4.py)
- [clause_c5.py](../../rc6/clause_c5.py)
- [clause_cli.py](../../rc6/clause_cli.py)
- [g3_clause.py](../../rc6/g3_clause.py)
- [g3_cli.py](../../rc6/g3_cli.py)
- [g4_cli.py](../../rc6/g4_cli.py)
- [g4_ground.py](../../rc6/g4_ground.py)
- [sanskrit_clause.py](../../rc6/sanskrit_clause.py)

### Sentence, paragraph and document analysis (7)

- [alankar42.py](../../rc6/alankar42.py)
- [alankar43.py](../../rc6/alankar43.py)
- [alankar44.py](../../rc6/alankar44.py)
- [alankar46.py](../../rc6/alankar46.py)
- [alankar47.py](../../rc6/alankar47.py)
- [alankar48.py](../../rc6/alankar48.py)
- [analyzer31.py](../../rc6/analyzer31.py)

### Workflow and special-rule services (8)

- [historical_review.py](../../rc6/historical_review.py)
- [plan32.py](../../rc6/plan32.py)
- [review.py](../../rc6/review.py)
- [sandhi_profiles.py](../../rc6/sandhi_profiles.py)
- [source_variants.py](../../rc6/source_variants.py)
- [workflow.py](../../rc6/workflow.py)
- [workflow_cli.py](../../rc6/workflow_cli.py)
- [workplace.py](../../rc6/workplace.py)

### Research tools and evidence processing (19)

- [accent_translate33.py](../../rc6/accent_translate33.py)
- [audit_analyzer31.py](../../rc6/audit_analyzer31.py)
- [bridge_translate32.py](../../rc6/bridge_translate32.py)
- [bridge_translate33.py](../../rc6/bridge_translate33.py)
- [bridge_translate87.py](../../rc6/bridge_translate87.py)
- [bridge_translate88.py](../../rc6/bridge_translate88.py)
- [cert26_profile.py](../../rc6/cert26_profile.py)
- [certification.py](../../rc6/certification.py)
- [code_docs33.py](../../rc6/code_docs33.py)
- [fixture_review.py](../../rc6/fixture_review.py)
- [gap_index33.py](../../rc6/gap_index33.py)
- [kashika_cert.py](../../rc6/kashika_cert.py)
- [kashika_cert3.py](../../rc6/kashika_cert3.py)
- [native_audit32.py](../../rc6/native_audit32.py)
- [native_audit33.py](../../rc6/native_audit33.py)
- [release_gates.py](../../rc6/release_gates.py)
- [vedic_inflection82.py](../../rc6/vedic_inflection82.py)
- [vedic_inflection83.py](../../rc6/vedic_inflection83.py)
- [vedic_probe.py](../../rc6/vedic_probe.py)

### Regression modules (48)

- [test_analyzer31.py](../../rc6/test_analyzer31.py)
- [test_c3.py](../../rc6/test_c3.py)
- [test_c4.py](../../rc6/test_c4.py)
- [test_c5.py](../../rc6/test_c5.py)
- [test_cert1.py](../../rc6/test_cert1.py)
- [test_cert26.py](../../rc6/test_cert26.py)
- [test_cert27.py](../../rc6/test_cert27.py)
- [test_cert27_modality.py](../../rc6/test_cert27_modality.py)
- [test_cert27_pada.py](../../rc6/test_cert27_pada.py)
- [test_cert28.py](../../rc6/test_cert28.py)
- [test_cert29.py](../../rc6/test_cert29.py)
- [test_cert30.py](../../rc6/test_cert30.py)
- [test_cert31.py](../../rc6/test_cert31.py)
- [test_cert33.py](../../rc6/test_cert33.py)
- [test_cert36.py](../../rc6/test_cert36.py)
- [test_cert37.py](../../rc6/test_cert37.py)
- [test_cert38.py](../../rc6/test_cert38.py)
- [test_cert39.py](../../rc6/test_cert39.py)
- [test_cert41.py](../../rc6/test_cert41.py)
- [test_cert42.py](../../rc6/test_cert42.py)
- [test_cert43.py](../../rc6/test_cert43.py)
- [test_cert44.py](../../rc6/test_cert44.py)
- [test_cert45.py](../../rc6/test_cert45.py)
- [test_cert46.py](../../rc6/test_cert46.py)
- [test_cert47.py](../../rc6/test_cert47.py)
- [test_cert48.py](../../rc6/test_cert48.py)
- [test_cert71.py](../../rc6/test_cert71.py)
- [test_cert72.py](../../rc6/test_cert72.py)
- [test_cert84.py](../../rc6/test_cert84.py)
- [test_cert86.py](../../rc6/test_cert86.py)
- [test_cert87.py](../../rc6/test_cert87.py)
- [test_cert88.py](../../rc6/test_cert88.py)
- [test_certification.py](../../rc6/test_certification.py)
- [test_clause.py](../../rc6/test_clause.py)
- [test_fixture_review.py](../../rc6/test_fixture_review.py)
- [test_g1_g2.py](../../rc6/test_g1_g2.py)
- [test_g3.py](../../rc6/test_g3.py)
- [test_g4.py](../../rc6/test_g4.py)
- [test_kashika_cert.py](../../rc6/test_kashika_cert.py)
- [test_kashika_cert3.py](../../rc6/test_kashika_cert3.py)
- [test_native_backend.py](../../rc6/test_native_backend.py)
- [test_panini_case.py](../../rc6/test_panini_case.py)
- [test_panini_inventory.py](../../rc6/test_panini_inventory.py)
- [test_plan32.py](../../rc6/test_plan32.py)
- [test_release_gates.py](../../rc6/test_release_gates.py)
- [test_review.py](../../rc6/test_review.py)
- [test_workflow.py](../../rc6/test_workflow.py)
- [test_workplace.py](../../rc6/test_workplace.py)

## Directory boundaries

| Path | Purpose |
|---|---|
| rc6/ | RC6 runtime, analyzers, registry and test modules listed above |
| rc6-native/ | Native Rust engine and certification runner in GitHub; restored archives may place Rust source separately |
| rc5/, core080/, grammar/, morphology/, language/ | Inherited executable compatibility infrastructure; do not rename or delete |
| proof_kernel/, formal/, tests/ | Inherited proof/validation code; evidence scope remains unchanged |
| docs/rc6/ | Current concise architecture, taxonomy, file map, verification, generated reference; older C2–C5 inventories retained as historical snapshots |
| docs/rc6/g1-source/ | Selected source corpus with provenance and attribution |
| research/rc6/cert*/ | Immutable historical checkpoint evidence and reproduction tooling, not alternate current specifications |
| docs/rc5/ | Original immutable RC5 documentation and rule accounting |
| .github/workflows/ | Regression and evidence gates |

Do not commit Python caches, local restore trees or transient outputs in the runtime source directory. Public facade is rc6.runtime; old imports keep their original semantics.
