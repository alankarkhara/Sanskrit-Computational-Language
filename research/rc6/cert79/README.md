# CERT79 — intensive stem inflection, bare ā, and historical perfect variants

SCL RC6 development research, creator Alankar Sukhdev Singh Khara. Cumulative parent CERT78, local-only. No release authorization.

## Implemented
- Thirteen source-tuple-scoped candidate routes for present-class leṬ. Eleven intensive stem entries (including prefixed and middle forms) follow Whitney §1008; dīdhaya follows §676; iyakṣa is a preformed desiderative stem (Macdonell). Inflection is native, but this is not a proof of productive intensive/desiderative stem derivation. Already formed intensive stems may bypass additional guṇa only in the optional historical present profile, under their exact technical identifiers.
- Optional strong present stem with bare-ā first singular (Whitney §§558,560; Macdonell §471). Original lopa alternatives remain available; kṛṇavā and hinavā newly match. Other roots in the source-scoped branch need further investigation.
- Optional perfect reduplication variants (Whitney §§810–811): palatal bhṛ, long mah/vṛdh reduplicant and weak śvi stem; middle śam. Active root-aorist pada options for pad and yudh, including the correct SLP1 yuD spelling (Whitney §836); optional middle kṛ/indh candidates. Candidate generation is not a claim that every emitted variant is independently attested.
- Scope and source-example tests, including ordinary Classical and non-leṬ isolation. Frozen row verifier enforces identity, prior candidate order, every prior surface output and exact candidate identity, with only explicitly listed lexical append routes.

## Fixed-row coverage
| Group | CERT78 | CERT79 | Total |
|---|---:|---:|---:|
| Present | 716 | 733 | 826 |
| Aorist | 537 | 539 | 605 |
| Perfect | 133 | 140 | 182 |
| Total | 1386 | 1412 | 1613 |

26 new strict matches, no lost previous outputs or exact candidates. All 1613 rows still produce native candidates. Separate CERT78 alternate replay is retained (45 rows, 35 additional matches, no lost prior alternate outputs or identities). 201 raw mismatches: 35 with alternative matches needing source adjudication and 166 without either match. Diagnostic union 1447/1613; not the strict score. All three aggregate forced Vedic tests still fail. 3983 initial Pāṇinian execution-evidence IDs inherited; no new Alankar rule entries. No independent scholarly certification is claimed by this checkpoint.

## Sources and reproducibility
Whitney, Sanskrit Grammar §§558,560,676,810–811,836,1008: https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney).
Macdonell, Vedic Grammar, §471 and desiderative inflection: https://archive.org/details/cu31924023050325.
Run the native Vedic diagnostics with SCL_CERT_VEDIC_ALL_OUTPUTS=1, SCL_CERT_VEDIC_ROW_AUDIT and SCL_CERT_VEDIC_ALTERNATE_AUDIT. Run verify_rows.py against parent and current JSONL, verify_alternates.py against current raw and alternate JSONL, and unit tests. See verification.json, row-result.json, alternate-result.json and residual-inventory.csv. Original raw source annotations and targets remain unchanged. Prior source gate remains separate from raw forced Kāśikā. No GitHub actions, release notes or release changes.
