# CERT69 — Source-linked developer adjudication
Research by Alankar Sukhdev Singh Khara. Local-first, not a release.

All 47 outstanding raw failures have been reviewed against 42 directly relevant commentary pages, plus supplementary dependencies. The source assessment, selected-edition rule identity, exact fixture evidence, and remaining review question are recorded individually. 33 are provisionally supported within the tested bounded scope; 14 have open scope/variant/precedence questions. No independent adjudication or normative certification is claimed. The source catalog records read pages separately from a supplementary search excerpt. The 4.2.115 statement in prior evidence is corrected by an additive note: local register and cited Kāśikā both identify bhavat ṭhak/chas as 4.2.115, not 4.2.114. Other edition-number differences are mapped by rule text, without replacing historical IDs.

The CERT67 native executable was found in its local build directory and rerun, not rebuilt. Enabled: 2210 passed/81 ignored. Forced: 2244 passed/47 failed. No changed historical results. Seven fresh exact bridge probes verify 3.2.130 (both source root cases, unspecified context, wrong root) and 6.1.25/8.2.47 context and precedence. The 3.2.130 membership-only limitation is narrowed by exact bridge probes. The 8.2.47 disease example has a textual discrepancy: that page gives pratizIna, but 6.1.25 gives pratiSIna, which the typed native path derives. Unspecified pratiSyAna lacks 6.1.25; this remains an explicit question, not a passing normative assertion. There is no new Rust grammar-engine change or new rule declaration.

Reconciliation remains 47/47 mapped to passing replacement evidence. The frozen historical aggregate 2167/2211 and raw forced counts are not adjusted. Earlier CERT67 Python/auxiliary/supplemental/Vedic reports are preserved as historical results rather than claimed as fresh. Initial 3983/3983 Pāṇinian evidence and 171 Alankar register entries are unchanged. No GitHub interaction, commit, push, tag or release announcement.

Run the local adjudication gate from source root (evidence paths from archive):
```sh
python research/rc6/cert69/adjudicate.py --manifest evidence/cert67-candidate-manifest.json --enabled evidence/enabled.log --forced evidence/forced.log
python -B -m unittest discover -s research/rc6/cert69 -v
PYTHONPATH=. python research/rc6/cert69/source_probes.py /path/to/scl-cert-runner
```
The audit gates are research tools; they cannot approve normative fixtures or authorize release. Independent reviewers must adjudicate exact scope and alternatives. Next: address the fourteen open scope questions, then build independently approved corrected normative suite without erasing frozen historical evidence.
