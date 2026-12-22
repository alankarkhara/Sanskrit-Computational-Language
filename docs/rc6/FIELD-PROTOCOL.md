# Draft field protocol: accuracy on real ambiguous requests

**Scope of this candidate:** document-reference interpretation, not full
workplace workflow correctness. A wider thesis requires separate tests of
conditions, deadlines, recipients/actions, and multistep dependencies. Do not
count a reference success as a correctly resolved workflow. Freeze this
protocol, numerical decision thresholds, and code before touching the final
test set.

1. **Collection and consent.** Ask authorized requesters to contribute
   consecutive real requests from a defined work window, including both
   routine and ambiguous cases. Obtain permission to use the original wording
   and contemporaneous attachments/metadata or consistent redactions. Remove
   sensitive identifiers without changing the meaning; retain only necessary
   source evidence. Do not infer original intent from later successful work.
   Label exclusions, ambiguous cases, unanswerable cases, and redactions.
2. **Independent ground truth.** Privately capture intended reference, whether
   it was knowable on arrival, legitimate competing choices, and whether the
   requester can clarify. Freeze these separately from the inputs. Blind
   adjudicators to the arm, resolve disagreements with documented criteria,
   and record uncertain ground truth separately. The catalog must be extracted
   from preexisting records without the requester labels, replies, or later
   outcomes. Keep development and test workstreams/requesters disjoint to
   reduce paraphrase and thread leakage.
3. **Paired arms.** On identical raw inputs and record snapshots, use paired
   No-SCL, released RC5, and frozen RC6 with one same pinned model per run,
   equal context/time budget, and one clarification turn. Pass the same
   permission-filtered evidence to every arm. Provide a reply only if that
   arm asks a relevant question and the preregistered availability policy
   permits it. Never leak the ground truth to an arm that doesn't ask. Reuse
   a single underlying requester meaning across arm-specific questions; record
   how replies were furnished. Do not silently substitute privileged fields
   for prose answers. For a claim about SCL itself rather than the entire
   workflow, add a matched non-SCL confirmation gate as a secondary control.
4. **Scoring.** Primary: correct reference resolution per eligible real
   request, including unanswered/abstained cases in the denominator. Separate
   outcomes: correct resolution, wrong committed interpretation, incorrect or
   unnecessary question, unresolved/pending, and unsupported. Also report
   coverage, number of unanswered requests, and errors on clear controls.
   Predefine eligibility and ambiguous/clear strata from independent labels,
   not adapter triggers. Preserve raw traces privately.
5. **Analysis and release gate.** Estimate paired absolute differences on
   the same cases, with uncertainty grouped by requester or workstream.
   Multiple model runs on the same case are not independent requests. Set
   a practical improvement threshold and an acceptable wrong-resolution
   ceiling using separate pilot data, then plan the confirmatory sample
   size. Report all predeclared arms and negative findings. Do not publish
   until held-out results justify the stated claim; revise privately if not.

Pending: a permission-cleared dataset, authenticated requester reply capture,
frozen comparator runner and adjudication plan, and registration/approval of
numerical thresholds. No field run has taken place.
