# SCL RC6-G4 — grounded clause review and Pāṇinian certification checkpoint
Private research checkpoint, December 21, 2026 (Vancouver).
No public GitHub release, paper edit, external reviewer sign-off or
third-party redistribution clearance. Release gate: HOLD.

## Reproduce
Follow the nested G3-base README and cumulative G2/C5 overlays from the
pinned RC5 checkout; then copy this checkpoint's overlay.
Use the G2 hash-pinned vidyut==0.4.0 wheel and the pinned textual data.
From the integrated source tree:
```
PYTHONTZPATH='' python -m unittest discover -s rc5 -p 'test_*.py'
PYTHONTZPATH='' python -m unittest discover -s rc6 -p 'test_*.py'
PYTHONPATH=. python "$PACKAGE/evidence/certify_traces.py"
PYTHONPATH=. python "$PACKAGE/evidence/build_ledger.py"
PYTHONPATH=. python "$PACKAGE/evidence/replay_grounding.py"
python -m rc6.g4_cli < "$PACKAGE/demo.json"
```
The expanded sweep is a probe domain, not an independently validated gold
dataset; requests may include linguistically inadmissible combinations.
The second script replays every exact certificate afresh, then builds
all 3,983 ledger rows.

## Results
- All previously observed 917 external rule IDs replayed with exact
  prior witness surface, rule step and intermediate result.
- Expanded 238,600 requests: 147,114 prefixed verbal, 35,664 sanādi
  verbal, 39,550 taddhita seed and 16,272 nominal seed.
  205,781 nonempty, 32,819 empty, 421,782 returned derivational variants;
  no caught errors. Empty results do not certify impossibility.
- 238 additional canonical rule IDs; 1,155 independently re-executed
  exact trace witnesses. Union with 34 native bounded direct IDs is
  1,166/3,983 (29.27%), with 2,817 neither directly mapped nor observed.
  Inherited native source-linked count remains 129. 1,155 trace witnesses
  are not the same as verified complete rule semantics.
- 1,032 bounded rule-contract evaluations across 21 IDs (including the
  inherited 2.3.1 condition), all passing. Overlapping grids may evaluate
  one boundary under several rule IDs; these are not 1,032 independent
  linguistic examples. No complete sūtra scholarly certification yet.
- 3,983/3,983 certification ledger rows with ten explicit obligations,
  no automatic promotion to full. 4 locally declared dependency records
  remain incomplete; 3,979 otherwise unreviewed.
- G4 grounds finite G3 clause candidates to an explicit catalog: exact
  aliases, declared types, explicit pronoun/participant IDs, number and
  stated group membership. Retains every structural interpretation,
  even where the catalog lacks a reference. Never verifies truth,
  authority, or executes a request. No guessed group members.
- Diagnostic replay on the prior 40 Sanskrit inputs and a fictional
  catalog expanded to 12 entities: 22 grounded single candidates, 9
  needs-evidence, 9 unsupported; all four intended negative controls
  remain rejected. Not a held-out corpus or workplace benchmark, or
  a directly comparable C5 accuracy claim (extra types and entities).
- 419 RC5 and 167 RC6 regression tests, all 586 pass (17 additions).
  39 additional targeted legacy rule tests pass separately.

## Next
Full certification is not achieved. The new ledger makes the work
measurable but cannot replace traditional grammar analysis or external
expert/gold review. The G4 adapter is catalog-relative and uses the bounded
G3 lexical profile, not open vocabulary. General clause-composition,
discourse, paragraph, workflow and unrestricted Sanskrit analysis remain
pending. The next grammar milestone is natural multi-clause composition;
the certification track should proceed in parallel by reviewing the
Chapter 2 and Chapter 1 rules and dependency/exception graph.
