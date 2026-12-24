# CERT87 — closed native fixture bridge expansion

Parent CERT86 (`0fa6114bea3427d2643ff5298d599626440469e3`), GitHub run 51483345368 succeeded.

Adds an additive research fixture translator for audited nominal-root constructors,
literal two-argument sanādi closures, nominal-root closures, source-specific
perfect and imperative assertion forwarding, semantic nested taddhita,
unconstrained labelled compounds, and explicit upapada vibhakti. The code
preserves source constraints and rejects required-surface constructors until the
native grammar exposes a matching constraint interface. The two labelled
compound helpers and create_artha_taddhita use an explicitly ignored `_text`
parameter in pinned test_utils, unlike create_krdanta or create_taddhitanta.
No output spelling is inserted into a native input. No arbitrary Rust evaluation.

The local narrow source census found 197 additional calls relative to the
CERT33 translator, CERT32 literal helper and inherited literal bridge.
No overlap with 539 retained CERT32/33 translations (including accent rows).
Census uses exact source locations and retained source tokens. All source
fixture and helper files are hash-bound. The original full 10,118-row
inventory has not been reconstructed: do not subtract 197 from the historical
1,053 residual count without reconciling that inventory.

| Stratum | Translated | Raw exact | Extra-only | Different |
|---|---:|---:|---:|---:|
| Enabled | 187 | 149 | 38 | 0 |
| Explicitly ignored | 10 | 6 | 1 | 3 |
| Total | 197 | 155 | 39 | 3 |

Fresh execution of all 197 requests on the retained compiled native runner
(SHA256 e7a8e3a24981e747a56495b1ab246e4bbac05df18cb93cfed8caa8d524db53bb)
returned derivations on 194 and no derivation on 3. The 39 extra-only outcomes
are not exact matches. All three no-derivation cases are ignored nested
bahuvrīhi-to-taddhita fixtures (6.4.130). These are not Vedic corpus records.
CI freshly builds the native runner and repeats all 197 complete output
comparisons, including the nonmatches. Raw outputs are not filtered or relabelled.

43 source rule labels are fixture provenance only. No new Pāṇinian rule IDs,
Alankar rules or normative certification are claimed. Strict Vedic 1430/1613,
combined diagnostic 1612/1613 and case accounting 1613/1613 remain separate.
All 22 RC5 interfaces unchanged. No public release or designation change.
Next native bridge batch: exact nested required-surface construction options
and source-bound constraints, with Rust compilation and positive/negative
interaction tests, then the unresolved strict Vedic root-to-stem cases.
