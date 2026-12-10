# E4.46 verification record

Fresh local Python 3.13.5 regression tests, with tzdata 2026.6 loaded from an isolated wheel installation and `PYTHONTZPATH=''`:

- 16/16 new hybrid tests; combined integration group 43/43.
- Advanced E4 group 240/240; English integration group 17/17; remaining historical RC5 group 147/147.
- All 404 unique discovered RC5 test identities matched successful outputs in completed batches. Overlapping test runs are not added together.
- Inherited RC4 unit regression 1366/1366, executed with ResourceWarning treated as error. Combined distinct RC4 and RC5 unit test counts 1770/1770.
- 116-case transport diagnostic: 32 ordinary authored, 8 controlled authored, 8 mixed authored, 64 seeded Unicode fuzz, 4 long text. Observed routes: 100 ordinary, 8 full SCL, 8 hybrid. 116/116 exact source preservation and signed replay, zero authorizations/executions, 100/100 ordinary prompt byte equality. These are transport diagnostics, not independent semantic observations.

Initial focused execution without the correct pinned timezone database had three errors; installing tzdata 2026.6 resolved all three without changing assertions in this cycle. E4.45's earlier two calendar assertion corrections are documented separately. Full original 68-component release gate not freshly rerun after E4.43. No actual external inference or model token counts. No scientific superiority or unrestricted semantic accuracy established. See separate evidence archive for original logs and exact test identities, raw diagnostic JSONL, and CSV.
