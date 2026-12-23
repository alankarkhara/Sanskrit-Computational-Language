# CERT72 — Source-separated grammatical adjudication

Research continuation by Alankar Sukhdev Singh Khara. Local-first; not a release.

The apparent conflict is an evidence-scope problem. Kāśikā 8.4.63 explicitly
lists agnicit + śete and somasut + śete, each with aspirated palatal and
unassimilated dental alternatives. Siddhānta Kaumudī 120–121 and Laghu 76
exhibit a different pair in tat + śivaḥ: mandatory prior palatalization
and optional following aspiration. Whitney §203 supplies a general account
of final t assimilation and optional aspiration. The latter two sources
support a compositional inference for agnicit/somasut, not a claim that
the exact nonaspirated palatal lexical example occurs in their text.

The local relation uses 8.2.39 (d), 8.4.40 (j), 8.4.55 (c), then optional
8.4.63 (ś to ch). The Kāśikā cited example evidence view instead includes
the attested dental-retained alternative. It is restricted to those two
named examples and is not a claim that the commentary forbids a third
possible output. The union of these two bounded sets contains all three
native research outputs. The new source-specific interface verifies
actual intermediate states and choices, not merely final membership.
The default native report and experimental research report remain intact.

The API accepts explicit profile `kasika_cited_examples` or
`kaumudi_composition`; no default selection, no execution authority.
The latter is a bounded productive dental + ś+aṭ sound-boundary model,
not a Sanskrit lexicon, not a full sandhi engine. Unrelated sound
transformations, clusters, other boundaries and the am-extension are
outside scope or block exact verification. The former is restricted to
the two source examples only. No new Alankar law: this is an additive
implementation of AL-71-SOURCE-VARIANT, preserving the 172-entry register.

The prior 45 bounded substantive dispositions plus these two separately
identified proposals yield 47/47 developer-level bounded adjudications
under explicit source profiles. This does not establish a unique universal
normative inventory or guarantee other source editions/traditions agree.
Independent approvals remain zero; historical raw test scores unchanged.
No Rust rebuild or change, no GitHub interaction, commit, push or release.

Reproduce:
```sh
PYTHONPATH=. python research/rc6/cert72/run_native.py /path/to/scl-cert-runner
python -B -m unittest rc6.test_cert72 -v
python research/rc6/cert72/closure_ledger.py /path/to/native-profile-review.json
```

## Finite boundary argument

Let B be the shared prefix before the last dental, and R the suffix after
initial ś (SLP1 S). In the Kaumudī-composition model the forced sequence
B+t/d → B+d → B+j → B+c precedes the one Boolean aspiration decision.
Accept yields B+c+C+R; decline yields B+c+S+R. Therefore exactly two
outcomes exist in that declared relation. In the named Kāśikā evidence
model, the cited inventory consists of the aspirated B+c+C+R and the
retained B+t+S+R. These are two distinct finite relations with one shared
outcome and a three-member union. Scope-indexed representation is the
resolution; it is not a proof of universal exclusivity of either relation.

On a source-unspecified invocation, retain both profiles and demand caller
selection rather than collapse a source disagreement to a deterministic
answer. On an explicitly selected profile, present precisely that model's
witnessed candidates, retaining the other model and native evidence.
Substantive adjudication now covers all 47 proposals **within these
bounded source scopes**, not an unrestricted classical normative inventory.

## Implementation evidence for existing AL-71-SOURCE-VARIANT
Runtime: rc6/sandhi_profiles.py, exported by rc6/runtime.py. Dependencies:
NativeBackend, source_variants._native, selected edition rule identifiers
8.2.39/8.4.40/8.4.55/8.4.63 and cited commentary. Verification:
rc6/test_cert72.py, research/rc6/cert72/run_native.py and
test_closure_ledger.py. The old CERT71 register and hash-pinned source
files remain byte-identical. No Alankar count changes.

## Fresh verification and historical identity
21/21 exact native comparisons, replay and wrong-profile rejection pass.
15/15 new runtime tests and 5/5 closure-accounting tests pass.
RC5 419/419; RC6 491/491 in the pinned local environment. Existing native
executable enabled 2210 passed/81 ignored; forced 2244 passed/47 failed.
CERT67 supplemental 1320/1320, historical auxiliary 615/615 and Vedic 1/4
are carried forward, not rerun. The frozen historical aggregate remains
2167/2211. The 47 replacement mappings (56 unique passing diagnostics)
were checked on fresh transcripts; source manifest identity was verified
against preserved CERT70 tree 912bb1ff29bf14fe46cce8256bf98074978a37fa
rather than against the intentionally updated generated Python reference.
All historical fixture prefixes and replay source files still match; only
that documentation path differs from CERT67's manifest. The native code and
executables are unchanged. Initial Pāṇinian evidence 3983/3983 unchanged.
The local CI definition includes CERT72 tests, but GitHub CI was not invoked.
