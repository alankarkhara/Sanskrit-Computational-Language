# CERT70 — Source-variant and precedence adjudication

Research continuation by Alankar Sukhdev Singh Khara. Local-first; not a release.

CERT69's fourteen open developer source questions are tested with 46 new exact native bridge comparisons, including required/forbidden rule traces, precedence, semantic context and negative controls. Nine proposals gain bounded support, bringing the total to 42/47; five remain open. Of the 46 comparisons, 35 pass at their declared bounded diagnostic scope, seven match but remain held for source scope, and four disagree with the source-linked expected set. The audit must preserve all observed alternatives and cannot authorize execution, a normative fixture or release. Source assessment and expected sets are developer-designed, not independent adjudication.

Five open proposals: 6.4.62 (darśana context); 8.2.47 (untyped disease ambiguity); 8.2.58 (missing untyped vitta alternative); 8.4.63 and its separately staged membership proposal (normative inventory of third optional variant). See review-result.json for case-level rationale and source-index.json for references.

Initial Pāṇinian evidence remains 3983/3983, Alankar entries 171. No new rule declaration or Rust engine modification. The existing native binary was freshly rerun, not rebuilt: enabled 2210 passed, 81 ignored; forced 2244 passed, 47 failed. Frozen historical aggregate 2167/2211 unchanged. All 47 replacement mappings and 56 distinct passing replacement tests remain preserved; they are not counted as historical passes. Independent approvals 0/47. RC5 419/419, RC6 459/459, supplemental 1320/1320, auxiliary 615/615 and Vedic 1/4 are preserved CERT67 evidence, not freshly rerun here.

From the source root:
```sh
PYTHONPATH=. python research/rc6/cert70/run_probes.py /path/to/scl-cert-runner
python research/rc6/cert70/review_remaining.py
python -B -m unittest discover -s research/rc6/cert70 -v
```
No GitHub interaction, commit, push, tag or release action performed.
