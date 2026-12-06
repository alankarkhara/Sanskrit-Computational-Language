/* Each example is an editable starting point, not a canned answer. */
globalThis.SCL_LAB_EXAMPLES = [
  {
    id: "one-read", group: "Basics", title: "One explicit read",
    description: "Try a single well-specified step. A unique interpretation still needs review.",
    source: "Have Sita read noteA at 2026-12-07T17:25:00Z."
  },
  {
    id: "deadline", group: "Deadlines and timing", title: "One deadline, two steps",
    description: "Try applying the 18:00 UTC cutoff to both steps, then to the share alone.",
    source: "Have Sita share noteB with Rama at 2026-12-07T17:30:00Z before 2026-12-07T18:00:00Z. Then have Rama read it at 2026-12-07T18:15:00Z after the share."
  },
  {
    id: "object", group: "Objects and actions", title: "Two notes, one pronoun",
    description: "After answering the deadline question, compare which registered note the second read targets.",
    source: "Have Sita read noteA and noteB at 2026-12-07T17:25:00Z before 2026-12-07T18:00:00Z. Then have Sita read it at 2026-12-07T18:15:00Z."
  },
  {
    id: "order-success", group: "Deadlines and timing", title: "Scheduled order or successful share?",
    description: "Compare the result when the second step depends on the first step succeeding, not just happening earlier on the schedule.",
    source: "Have Sita share noteB with Rama at 2026-12-07T17:30:00Z. Then have Rama read it at 2026-12-07T18:15:00Z after the share."
  },
  {
    id: "scheduled-offset", group: "Deadlines and timing", title: "Delay from a scheduled time",
    description: "An explicit five-minute delay sets a time. A separate clause makes success a requirement.",
    source: "Have Sita share noteB with Rama at 2026-12-07T17:30:00Z. Then have Rama read it 5 minutes after the scheduled time of step 1 after step 1 succeeds."
  },
  {
    id: "guard", group: "Conditions", title: "Where does the condition apply?",
    description: "Specify whether the existing supervisor condition governs the share or the following read as well.",
    source: "If supervisor_confirmed is true, have Sita share noteB with Rama at 2026-12-07T18:05:00Z. Then have Rama read it 5 minutes after the scheduled time of step 1 after step 1 succeeds."
  },
  {
    id: "new-paragraph", group: "Conditions", title: "A condition across a paragraph break",
    description: "Compare this with the previous example. The blank line ends the finite condition-scope carry, but not every other kind of reference.",
    source: "If supervisor_confirmed is true, have Sita share noteB with Rama at 2026-12-07T18:05:00Z.\n\nThen have Rama read noteB at 2026-12-07T18:15:00Z after step 1 succeeds."
  },
  {
    id: "send", group: "Objects and actions", title: "What does “send” mean?",
    description: "Access sharing and a transfer of custody are distinct effects. See which one the engine asks you to select.",
    source: "Have Sita send noteB to Rama at 2026-12-07T17:30:00Z."
  },
  {
    id: "read-status", group: "Questions and commands", title: "Has the read already happened?",
    description: "Ask about a past read without creating a new action. The fictional snapshot cannot verify that it happened.",
    source: "Has Sita read noteB?"
  },
  {
    id: "no-schedule", group: "Deadlines and timing", title: "An action without a schedule",
    description: "Keep the actor, action and document. Choose the lab’s fictional now, give an exact schedule, or leave it unscheduled.",
    source: "Have Sita read noteB."
  },
  {
    id: "date-only", group: "Deadlines and timing", title: "A date without a time",
    description: "Keep the calendar date and choose a time and zone, or leave the action unscheduled.",
    source: "Have Sita read noteA on 2026-12-07."
  },
  {
    id: "city-clock", group: "Deadlines and timing", title: "A named local time",
    description: "Compare the Vancouver clock in the source with the UTC time in the reviewed result.",
    source: "At 11:05 a.m. Vancouver time on Dec 7, 2026, please get Sita to share noteB with Rama."
  },
  {
    id: "undefined-object", group: "Boundaries", title: "An ID outside the fictional registry",
    description: "An explicit object ID can be parsed without being grounded in the review snapshot.",
    source: "Have Sita read noteZ at 2026-12-07T17:25:00Z."
  },
  {
    id: "no-clock", group: "Boundaries", title: "No trustworthy completion time",
    description: "A delay after an actual event is not the same as a delay after its scheduled time. No completion timestamp is invented.",
    source: "Have Sita share noteB with Rama at 2026-12-07T17:30:00Z. Then have Rama read it 45 minutes after the share."
  },
  {
    id: "unsupported", group: "Boundaries", title: "Outside the workflow grammar",
    description: "Try unrestricted prose and an unsupported action. The lab should withhold a native workflow rather than guess.",
    source: "Once the draft feels polished enough, publish it wherever it will be most useful."
  }
];
