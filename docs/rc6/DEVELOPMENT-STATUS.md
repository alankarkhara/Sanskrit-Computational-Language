# SCL RC6 development — CERT23 (not a release)
Checkpoint date: December 22, 2026. RC6 announcement, tags, release and manuscript remain on hold.

This branch preserves the public RC5 baseline and its later documentation. The RC6
Python modules include C1–C5 and G1–G4, the certainty and workflow review layers,
and the opt-in native bridge. The separate rc6-native Rust workspace contains
Vidyut-based grammar source and cumulative CERT6–23 tests. Vidyut (Ambuda) is MIT;
see rc6-native/LICENSE-VIDYUT.md and the source manifests. SCL's existing license
continues to govern its own code. The Vedic diagnostic source TSVs are intentionally
omitted pending independent source-corpus licensing review; their exact hashes
and retrieval instructions are retained. No binaries, private research archives,
manuscripts, raw corpus logs, or new release assets are committed.

## Evidence (from the verified private checkpoint, not new CI)
- 3,983 edition-specific IDs indexed; 2,645 positive execution-evidenced + 1
  separately verified negative execution (5.4.5) = 2,646 (66.43%).
- 2,579 evidenced IDs did not appear in the original RC5 register of 119 references.
  This does not mean 2,579 implemented from scratch.
- 1,337 residual; 143 more needed for 70%; Chapter 5 combined 555/555,
  Chapter 7 417/438; 6.2 188/199.
- Strict independent normative certification 0/3,983. Finite witness coverage
  is not universal grammatical coverage, real-world accuracy or independent sign-off.
- CERT23 enabled 43/43, earlier CERT6–22 enabled 489/489; supplemental 1320/1320.
  Forced Kashika 2149 passed/62 failed; forced Vedic groups 0/3 full-match.
  Python RC6 suite 198/198; bridge 8593 exact/1525 untranslated; native context 30/30.
  One older accent fixture was corrected (6.2.174); five new cases intentionally ignored.
- RC5 419 historical compatibility tests previously passed; release-wide fresh
  compatibility remains a gate. The original 40 workplace replay had only
  three fully grounded cases. G4 diagnostics 22 grounded single/9 evidence needed/
  9 unsupported are different, development-only cases.
- The G3/G4 default clause path still uses pinned Vidyut Python 0.4.0; CERT23
  native derivations are opt-in, not yet fully wired into clause analysis.

## Build and verify
From repo root install requirements-rc5.txt and vidyut==0.4.0.
Set PYTHONTZPATH='' and PYTHONDONTWRITEBYTECODE=1.
From rc6-native run cargo build --locked -p scl-cert-runner --bins
using the pinned tested Rust 1.100.1 toolchain. Run cargo test --locked
-p scl-cert-runner --test cert23 -- --test-threads=1, and the corresponding
individual cert6–cert22 and supplemental suites. Force kashika explicitly
to expose the known failures. Vedic tests require the omitted source TSVs.
Set SCL_NATIVE_BINARY to the built native runner's absolute path.
From repo root run python -m unittest discover -s rc5 and
python -m unittest discover -s rc6.
The full private checkpoint retains exact paired traces, scripts, prior ledger
history, provenance and binaries; the public compact ledger records distinct IDs.
Full historical reproduction requires that checkpoint, not solely this tree.
Private checkpoint SHA256:
695d0cb537929441876d49102b930c7e91b769042be4b93b2ae18da568f96628.

## Next development
Close 6.2.35,49–53,55,61,105,110,199; then remaining Chapter 7 IDs and broader
morphology. Prioritize actual language parsing and direct native-to-clause
integration. Build a separate SCL grammar register (RC5 128 heterogeneous rows).
Expand lexical/semantic, sandhi, reference, multi-clause, paragraph, and
workflow coverage while preserving alternatives and fail-closed clarification.
Repeat held-out 40-workplace and 1,000-case baseline comparisons with the
same evidence. Do not claim ambiguity elimination or certification until
the published obligations are satisfied. No RC6 tag/release or main merge
until separate authorized final development and verification.
