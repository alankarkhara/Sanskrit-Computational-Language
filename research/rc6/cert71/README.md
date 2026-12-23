# CERT71 — Source-conditioned native variant review

Research continuation by Alankar Sukhdev Singh Khara. Local-first; not a release.

The additive runtime service implements **AL-71-SOURCE-VARIANT** (special
family). It preserves raw native derivations and distinct source-conditioned
branches, exposes selected candidates only conditional on a supplied meaning,
and never grants action or normative authority. Unknown context triggers
clarification. Two explicitly scoped sandhi examples distinguish the cited
Kāśikā subset from additional generated paths without rejecting the latter.

- 6.4.62: split actual Dhatupatha 01.0938 (seeing) and 01.0934 traces, preserving
  both optional ciNvat paths in each branch, in five inflection frames.
- 8.2.47: 6.1.24 and 6.1.25 precede n-substitution; Nyāsa distinguishes the
  prati-prefixed disease sense from a contact quality. The previous prefixed
  contact experiment is held, not treated as source-attested. Include
  unprefixed solidification and contact controls with kta and ktavatu.
- 8.2.58: ordinary gain and wealth/recognition are separate typed branches,
  retaining the untyped vidita path as legacy evidence. Distinguish the
  commentary provenance for ordinary gain from the classical trace.
- 8.4.63 and staged membership: exact cited examples and the additional
  generated palatal nonaspirated branch are retained as separate evidence
  views. No source establishes exhaustive exclusion of that third form.

Three previously open proposals now have bounded source-conditioned evidence
under the additive runtime, giving 45/47 substantive bounded dispositions
under the new scope. Two remain open on normative variant inventory. All five
have verified safe-handling routes (47/47 combined operational dispositions
with CERT70's 42 bounded diagnostics). This does NOT mean 47/47 independent
approvals, 47/47 raw historical test closure, or unrestricted grammar. Neither
the historical ledger nor CERT70's raw diagnostic expectations are rewritten.

The existing Rust executable is reused, not modified or rebuilt. No change to
legacy interfaces or their outputs. The full selected-source initial evidence
count remains 3983/3983. Alankar register now contains 172 entries, adding one
special rule; all 171 prior entries and 22 original public RC5 APIs are retained.

Run from source root:
```sh
PYTHONPATH=. python research/rc6/cert71/run_native.py /path/to/scl-cert-runner
python -B -m unittest rc6.test_cert71 -v
python research/rc6/cert71/closure_ledger.py /path/to/native-review.json
```

Source references are in source-review.json. See native-review.json in archive
evidence for exact observations and replay results. Independent reviewers must
still adjudicate source/profile scope and corrected normative suite; raw
historical forced failures remain separate. No GitHub interaction or release.

## Fresh verification
Pinned local Python environment (vidyut==0.4.0, PYTHONTZPATH='' and
SCL_NATIVE_BINARY set): RC5 419/419, RC6 476/476 (17 new CERT71 runtime
unit tests). Six additional closure-ledger tests pass. Existing native
binary: 36/36 exact comparisons, successful replay, changed-context replay
rejected; enabled 2210 passed / 81 ignored; forced 2244 passed / 47 failed.
Earlier bare-interpreter regression attempts are retained as diagnostic
logs; the pinned environment and additive documentation/hash lineage
correction resolved those failures. CERT47's original registered test bytes
are preserved in test_cert47.frozen.py; prior register digests remain
untouched. The cumulative active count assertion alone was updated for the
new Alankar rule (and historical hash verification uses the frozen copy).
Prior supplemental 1320/1320, historical auxiliary 615/615 and Vedic 1/4
are carried forward from CERT67, not freshly rerun.

The local CI configuration now includes the native review and closure-ledger
gate. GitHub was not contacted and CI was not triggered.
