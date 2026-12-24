# CERT91 — explicit source constructors and Vedic root routes

Parent CERT90 16dc61f8686a74a032d1b215c319ea0d49b878af. GitHub run
51491957742 succeeded in both verify and rc6-development jobs
(159129732937, 159129733282), latter artifact 17730820020. The fresh CI
confirmed 298/320 historical raw exact, 12 extra-only, 6 different,
2 missing-only and 2 unsupported. The strict Vedic row comparison returned
1,430 exact and 183 mismatch with no status transitions.

## Source-bound constructor repair

The upstream helpers for 7.1.37 explicitly use Subanta::new with masculine
nominative singular slots on a ktvA kṛdanta; discarding these slots or
substituting Subanta::avyaya is not an equivalent request. Add a nested-only
explicit source-subanta marker: exactly three inflection slots and an
indeclinable pratipadika; reject duplicate flags, partial slots and regular
nominal bases. Add source-avyaya to express Subanta::avyaya on a basic or
derived pratipadika (without changing the base's lexical identity),
and source-text/source-nipata for literal typed Pada construction in vAkya.
The old requests and default constructor behavior remain unchanged. CI
requires both repaired requests to match and three negative controls to
reject. Local Rust compiler unavailable: this is implemented, not yet
native-verified.

## Bridge expansion

233 additional source identities out of the 316 CERT90 residual:
10,035 / 10,118 (99.18%) with plans. Eighty-three identities remain;
five ignored 3.4.96 requests have an explicitly empty root and cannot be
reconstructed from the expected forms. There are 228 enabled and five
ignored new identities. Distinguish 9 paired positive/negative apavada
assertions and 3 universal trace predicates from simple surface checks.
The archive runner predates CERT88–91. Diagnostic raw results: 162 exact
(including paired obligations), 16 extra-only, 1 different (ignored
dAmaliw), 54 unsupported (including the 3 trace predicates with new typed
constructors). New features require fresh native replay; no new score claim.

## CERT90 residual comparison

The archived raw results are reproduced for all 22 nonexact requests.
11 of the 12 extra-only requests agree with the source Tester under its
documented 8.4.59 or final-stop exclusions. The remaining extra compound
mAdrabAhukeya has a separate 5.4.154 choice and is retained with full rule
codes and decisions, not erased as noise. All 8 other nonmatches are
ignored sandhi cases, including three contradictory fixture inputs; their
source tokens and historical results remain intact. Two unsupported
enabled constructors are addressed separately above. No historical score
change. Fresh CI compares the unaltered raw requests, the corrected
constructor requests and the new expansion.

## Explicit Vedic root derivation

An opt-in derivation-only native mode vedic_root accepts one explicit
mula root with as-written upadeśa, optional explicit antargana, sanadi and
prefixes, plus a closed stem/person/number/profile frame. No target token,
preformed stem output substitution or arbitrary context inference.
Present Lat uses the original default stem route; Lun/Lit explicitly select
the corresponding leT stem builder. Existing VedicSubjunctive research
profile, not a new grammatical rule. All 397 candidate occurrences for
183 residual rows are expressed in the new mode using the pinned
historical candidate descriptions, not the targets. Six native admission
controls and 397 route probes; trace each native output set independently
and compare to the historical union without promoting any result.
This is root-route instrumentation, not evidence that the 183 derivations
are solved. No public release or authorization.

Reproduce:
```
PYTHONPATH=. python -B -m unittest discover -s research/rc6/cert91 -p test_cert91.py -v
python -B research/rc6/cert91/replay91.py --binary FRESH_RUNNER --output /tmp/cert91.json
python -B research/rc6/cert91/vedic_root.py --binary FRESH_RUNNER --output /tmp/vedic-root.json
```
