# Private SCL RC6 candidate: Workplace reference clarification

**Status:** review-only prototype, not a release or evidence of field accuracy.
**Unchanged RC5 base:** `9a10bd0844e95ae1fa00c59686cae86beea49b69`.

`rc6.workplace.analyze_workplace` first calls the original RC5 prose analysis.
Existing native and hybrid routes take precedence. On ordinary prose, the
adapter can use a contemporaneous, requester-scoped registry to recover a
narrow document reference (weekday, exact numeric version, or feature).
It links each option to a document record and each match to an exact source
span; the remainder of the instruction is not inferred. A unique match is
a candidate, not agreement or authority. With two or more distinguishable
matches it proposes a question, not a decision. Unsupported or unevidenced
wording falls back to the unchanged RC5 report. No model call changes the
candidate and no code performs any workplace action.

The host must provide an independently populated, permission-filtered catalog
and current time scope. A weekday does not establish which week; absent that
scope the host must not supply a weekday-qualified catalog. The confirmation
lookup is a host seam, not a live identity service: it must authenticate the
requester, confidentiality, the current snapshot and the answer. The fixture
uses an in-memory mock; arbitrary model text or a supplied option ID is not a
receipt. No real data or real participant replies are included. Complex
references, pronouns, multi-document cases, deadline and permission scope
remain out of scope, and unsupported language may evade the narrow heuristic.
Treat a proposed question as review material only, not full-workflow parsing.

From the RC5 checkout after applying the patch:

```sh
python -m unittest rc6.test_review rc6.test_workplace
python -m rc6 < docs/rc6/demo.json
```

The second command returns two grounded choices from a fictional record
snapshot. Remove one matching record and it can return a reference candidate;
remove the snapshot and it falls back. The existing 500 controlled synthetic
cases and 40 fictional workplace-style diagnostics are not confirmatory data.

A separate bounded workflow review path now captures supported complete
sentences and paragraphs with source spans, record bindings, explicit timing
and step dependencies. See [the grammar roadmap and coverage audit](GRAMMAR-ROADMAP.md)
for the implementation limits, verification commands and release criteria.
