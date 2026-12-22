# SCL RC6 CERT27 — bounded grammar operations (private research checkpoint)

Author and creator: Alankar Sukhdev Singh Khara.

Continues CERT26, not RC4/RC5. Parent development commit 878d8d01a587cc51ae5a80bcd7f465e25eb20193. RC5/main/release untouched. This checkpoint is not an RC6 release.

## Evidence

The pinned 3,983-identifier edition is in the preserved G1 source corpus. CERT27 contributes 187 distinct new identifiers with bounded typed execution evidence (188 traced identifiers across 177 diagnostic witness records). Combined native/typed union: 2,991/3,983 (75.0942%), up from 2,804; remaining 992. Native evidence remains 2,669 positive + one negative = 2,670, not 2,991. Typed rule applications include exclusions and intermediate operations, not full derivations. The ledger and source scope identify precisely which diagnostic witnesses came from the new batch. All full normative certification flags remain false. No independent adjudication occurred. Sources: preserved pinned sutrapatha TSV and its provenance, Kāśikā/English commentary consulted via Sanskrit Documents, Aṣṭādhyāyī Explorer, Granthālayaḥ and Sanskrit Vidya. Consult the actual pinned text when web editions differ; no copied modern commentaries are distributed here.

## Operations

- panini_compounds27: explicit compound relationships and exclusions, component order, gender and collective number. Does not analyze arbitrary compound strings.
- panini_structure27: declared number, concord, noun retention, accent/recitation descriptors, bounded metarules. Intermediate feminine-affix deletion is not a complete surface derivation.
- panini_modality27: contextual affix and lakāra licenses, including counterfactual, wish, doubt, disapproval, prohibition and request. Alternative readings are retained; ordinary/unhandled derivation branches remain unresolved. No interpretation creates task authority.
- panini_pada27: explicitly scoped active-agent pada licenses, exclusions and inherited pada, six bounded Chapter 7 morphology operations, collective number. Causative/reciprocal exclusions are not universal opposite-pada claims.
- G3 explicit typed modality integration uses the currently configured morphology backend for a bounded classical finite subset (Lat, Lrt, VidhiLin, Lot, Lrn); unresolved branches such as augmentless prohibitions remain unresolved. Compound and pada licenses exposed via opt-in methods. Does not add automatic unrestricted clause recognition, does not change the compatibility pathway. Native adapter was preserved, not exercised anew here.
- 7.1.103, 7.2.69, 7.4.39, 7.4.65 remain without initial union evidence (Chapter 7: 434/438; native 428/438).

## Restore / reproduce

Unzip into a fresh directory and run `python restore.py`. The script verifies nested archive hashes, handles the CERT24 wrapper, applies native CERT24/25 deltas and Python overlays and restores missing G1 source docs. It refuses to overwrite. A fresh restoration succeeded. Rust compiler absent in current runtime; native sources restored but not built. Earlier native oracle, forced Kāśikā, Vedic and supplemental corpus results are inherited, not rerun. Third-party corpus licenses remain as archived; full attribution audit still outstanding.

Install exact archived RC5 dependencies and vidyut==0.4.0; run in restored Python root:
```sh
export PYTHONPATH=. PYTHONTZPATH=''
python -m unittest discover -s rc5 -p 'test*.py'
python -m unittest discover -s rc6 -p 'test*.py'
python -m unittest discover -s tests -p 'test*.py'
```
Run witness generators with the three environment variables specified in tests to regenerate the JSON records. Run `evidence/build_ledger.py` with CERT26 ledger path and pinned sutrapatha TSV path. Evidence is developer-designed, not independent grammatical certification. RC5's initial unpinned timezone run had three errors; fresh required pinned configuration passed. No RC5 source was changed.

Release gate HOLD: native execution and independent normative review incomplete; 80% union needs 196 more identifiers, 90% 594, 100% 992. Native 100% requires 1,313 additional identifiers. Original workplace replay and 1,000-point comparative study remain outstanding.
