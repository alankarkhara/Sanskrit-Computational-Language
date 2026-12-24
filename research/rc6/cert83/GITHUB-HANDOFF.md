# Development handoff — not release authorization

Target branch: development/rc6-cert23. Preserve full Git history and public RC5.
Latest locally accounted research: CERT83. This archive is a cumulative
research snapshot, not a Git checkout or a replacement for remote history.
No GitHub operation, CI trigger, commit, tag, merge, or release was performed.

Before pushing the accumulated development batch:
1. Obtain one authenticated checkout and check HEAD and the last pushed
   verified checkpoint. Require clean working tree and matching lineage.
2. Compare cumulative research against that exact base. Apply the source
   and tests selectively; do not commit evidence executables, caches,
   generated large artifacts, or modify unrelated public RC5 interfaces.
3. Run full clean Rust and Python builds and RC5/RC6 regression suites,
   supplemental native, enabled and forced Kāśikā, source-scoped obligations,
   and Vedic corpus. Replay CERT73–83 research evidence and validate hashes.
   Report raw strict and separately scored source-conditioned results.
4. Verify register conservation and new rule declarations where applicable,
   run anti-ambiguity and authority-boundary tests. Review unresolved strict
   failures (183), raw forced Kāśikā failures (47), source annotation
   conflicts and encoding erratum; never silently change expected results.
5. If development criteria pass, commit and push to the development branch
   only and verify CI. Explicitly record failing research diagnostics; they
   are not a basis for blocking reproducible *research* publication if
   accepted by the owner, nor a basis for approving RC6 release.

RC6 release additionally requires independent normative/authority review
of the exact implementation revision and outstanding source disagreements,
full analyzer/workflow validation, the 40-prompt real-world rerun and
1,000-data-point comparative study, and release gate signoff. Consult
docs/rc6/RC6_RELEASE_GATES.md. No public release notes, tag, merge, or
announcement until the agreed gates are satisfied.
