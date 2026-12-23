# RC6 verification and release gates

The current source tree is additive to RC5. Certification levels are separate:
textual source reference; initial executed identifier evidence; bounded
operation; normative rule certification; independent real-world effectiveness.
Do not infer a higher level from a lower one.

## Reproduce regression

Use pinned RC5 requirements and vidyut==0.4.0. Build the native Rust runner
with the locked toolchain from the rc6-native tree (or the separately restored
Rust directory). Set SCL_NATIVE_BINARY to the freshly built executable,
PYTHONPATH to the project root and PYTHONTZPATH to the empty string.

    python -B -m unittest discover -s rc5 -p 'test*.py'
    python -B -m unittest discover -s rc6 -p 'test*.py'
    python -B -m unittest discover -s tests -p 'test*.py'
    python -B research/rc6/cert45/build_taxonomy.py
    python -B research/rc6/cert45/build_file_map.py
    python -B -m rc6.code_docs33 rc6 docs/rc6/RC6_PYTHON_CODE_REFERENCE.md

The separate native CI exercises CERT24–40, historical enabled grammar suites,
forced Kāśikā/Vedic diagnostics and native-source bridge extraction. Forced
tests are recorded as failures, not concealed by successful enabled CI.
Do not silently substitute a different binary or toolchain. The exact archive
restore and fixture-replay procedures remain in each research checkpoint,
including CERT33's twice-run raw surface-set comparison and source trace
requirements.

## Last completed pre-CERT45 baseline (CERT44)

- RC5: 419/419 enabled; RC6: 331/331 enabled.
- Supplemental native: 1320/1320 enabled.
- Kāśikā: 2133/2133 enabled; forced 2149/2211 (62 failures).
- Vedic: three forced full-match groups unresolved.
- CERT40: 3983/3983 selected IDs with initial evidence, not normative closure.
- Native bridge translation gaps and full Vedic match gaps remain.
- Historical and new Alankar register rows: 156, not independent linguistic laws.

Fresh CERT45 CI results accompany its checkpoint evidence. Taxonomy tests
verify exact historical aliases and complete scope assignments, original
register hash, reproducible file map and API inventory, and unchanged RC5
public objects. They are not new grammar derivations.

## RC6 release gate checklist

- Preserve RC5 public immutable release and historical source/attributions.
- All enabled old and new regression tests pass on pinned environments.
- Close corpus, bridge, normative specification/exception/precedence and
  independent certification gaps; maintain source licensing and attribution.
- Define and independently adjudicate English and Sanskrit construction
  inventories; report actual grammar coverage against those denominators.
- Expand unrestricted clause, sentence, paragraph and workflow review;
  preserve ambiguity and clarify rather than manufacture a unique meaning.
- Verify context-bound clarification, handoff, source preservation and separate
  authorization. No review output is an execution permit.
- Re-run original 40 workplace prompts and 1000-point matched comparison,
  with independently adjudicated results separate from developer diagnostics.
- Only after agreed gates, publish RC6 release notes, website/wiki, Zenodo and
  revised comparative manuscript. No RC6 tag or release from this checkpoint.

No unsupported claim of absolute unambiguous language, complete grammar,
or independent accuracy should be made from this inventory.

## CERT46 bounded construction tests

    python -B -m unittest rc6.test_cert46 -v

Developer-designed grammar diagnostics, not independent Sanskrit or English coverage certification. See [construction specification](RC6_CONSTRUCTIONS.md). Native code and evidence counts are unchanged.

## CERT47 bilingual embedded construction verification

    python -B -m unittest rc6.test_cert47 -v

Tests include typed relative-variable case changes, iti quotation force, paired adverbial scope, recursive inherited nonfinite meanings, restrictive descriptions, object control, explicit ellipsis/coreference evidence, lossy projection comparison and source-bound replay. The Sanskrit surface grammar is bounded unsandhied IAST; no new native rule certification is claimed.

## CERT48 interaction tests

    python -B -m unittest rc6.test_cert48 -v

Test explicit scoped premises, connected sandhi, grouped agreement and
distribution, genitive relation, compounds, participles, unresolved locative
absolute, nonfinites, nesting, alternative products, scope, replay and
opt-in document routing. The same previously registered rules are being
composed; no change to Pāṇinian evidence or Alankar counts.
