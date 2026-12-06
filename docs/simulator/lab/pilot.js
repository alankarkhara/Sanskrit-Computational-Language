"use strict";

// Optional, browser-only pilot. The only public handoff is a static link;
// a visitor reviews and copies plain text before choosing to post it.
(() => {
  const get = id => document.getElementById(id);
  const source = get("source");
  const panel = get("pilot-result");
  const outcome = get("pilot-outcome");
  const comparison = get("pilot-comparison");
  const preview = get("pilot-preview");
  const comment = get("pilot-comment");
  const excerpt = get("pilot-excerpt");
  const notice = get("pilot-copy-status");
  const notes = get("pilot-report");
  const feedback = get("pilot-feedback");
  const compareButton = get("pilot-compare");
  const categories = {
    ask: "Ask for clarification",
    answer: "Answer a status question",
    conflict: "Flag a conflict",
    review: "Offer an interpretation for review",
    withhold: "Withhold the workflow"
  };
  const ratings = {
    correct: "Yes, it matched",
    wrong_reading: "Wrong reading",
    wrong_question: "Wrong or missing question",
    unsupported: "Could not express my instruction"
  };
  const statuses = new Map([
    ["status_query","answer"], ["clarify_wording","ask"], ["clarify_date", "ask"], ["clarify_schedule", "ask"], ["clarification_required", "ask"], ["clarify", "ask"],
    ["clarify_source", "ask"], ["revise_time_conflict", "conflict"], ["conflict", "conflict"],
    ["confirm_interpretation", "review"], ["unsupported", "withhold"]
  ]);
  const questionKinds = new Set(["deadline_scope","condition_scope","success_trigger","operation",
    "object","actor","recipient","time","paragraph"]);
  let prediction = null;
  let first = null;
  let baseline = null;
  let current = null;
  let generation = 0;

  function clearReport() {
    generation++;
    feedback.value = "";
    comment.value = "";
    excerpt.value = "";
    preview.value = "";
    notice.textContent = "";
    notes.hidden = true;
  }

  function reset(preserveComparison = false) {
    if (!preserveComparison) baseline = null;
    prediction = null;
    first = null;
    current = null;
    get("pilot-prediction").value = "";
    compareButton.hidden = false;
    get("pilot-edit-status").hidden = !baseline;
    panel.hidden = true;
    clearReport();
  }

  function pause() {
    generation++;
    notice.textContent = "";
    panel.hidden = true;
  }

  function begin() {
    prediction = Object.hasOwn(categories, get("pilot-prediction").value)
      ? get("pilot-prediction").value : null;
    first = null;
    current = null;
    clearReport();
  }

  function describe(value) {
    const status = statuses.has(value.status) ? value.status : "other";
    const category = ["invalid_date","invalid_clock"].includes(value.dateClarification?.kind) ? "withhold" :
      value.review?.state === "not_ready" ? "withhold" : statuses.get(status) || "withhold";
    const diagnostic = value.details?.source_diagnostic;
    return {
      status, category,
      question: (status === "clarify_date" || status === "clarify_schedule") && category === "ask" ? "time" :
        questionKinds.has(value.question?.kind) ? value.question.kind : null,
      readings: Number.isSafeInteger(value.remaining_meanings) && value.remaining_meanings >= 0
        ? value.remaining_meanings : null,
      // Only a closed set of review states; no exception messages or questions.
      review: ["ready","not_ready"].includes(value.review?.state) ? value.review.state : null,
      diagnostic: typeof diagnostic === "string" && /^[a-z_]{1,48}$/.test(diagnostic) ? diagnostic : null,
      caseId: (globalThis.SCL_LAB_EXAMPLES || []).find(e => e.source === source.value)?.id || null
    };
  }

  function summary(result) {
    return categories[result.category] + " (" + [result.status,
      result.question ? "question: " + result.question.replaceAll("_"," ") : null,
      result.readings > 0 ? result.readings + (result.readings === 1 ? " reading" : " readings") : null
    ].filter(Boolean).join("; ") + ")";
  }

  function render(value) {
    current = describe(value);
    if (!first) {
      first = current;
      const actual = categories[first.category];
      outcome.textContent = prediction
        ? "You predicted: " + categories[prediction] + ". First result: " + actual +
          (prediction === first.category ? ". Your prediction matched." : ". Your prediction differed.")
        : "First result: " + actual + ".";
    }
    const edited = baseline && source.value !== baseline.source;
    comparison.hidden = !edited;
    if (edited) {
      comparison.textContent = "Before edit: " + summary(baseline) + ". After edit: " + summary(first) + "." +
        (baseline.category === first.category ? " Same outcome type; the reading may still differ." : "");
      get("pilot-edit-status").hidden = true;
    }
    compareButton.hidden = !!baseline;
    panel.hidden = false;
    updatePreview();
  }

  function updatePreview() {
    generation++;
    notice.textContent = "";
    if (!current || !Object.hasOwn(ratings, feedback.value)) {
      preview.value = "";
      notes.hidden = true;
      return;
    }
    const lines = [
      "SCL simulator feedback",
      "Version: RC4 Instruction Lab, feedback pilot 4",
      "Example: " + (current.caseId || "Custom or edited instruction"),
      "First result: " + summary(first),
      "Current result: " + summary(current)
    ];
    if (baseline && source.value !== baseline.source) lines.push("Before the edit: " + summary(baseline));
    if (prediction) lines.push("Prediction: " + categories[prediction]);
    if (current.review) lines.push("Review state: " + current.review);
    if (current.diagnostic) lines.push("Engine diagnostic code: " + current.diagnostic);
    lines.push("Feedback: " + ratings[feedback.value]);
    if (comment.value.trim()) lines.push("", "Expected behavior / note:", comment.value.trim());
    if (excerpt.value.trim()) lines.push("", "Anonymized text explicitly supplied for this report:", excerpt.value.trim());
    preview.value = lines.join("\n");
    notes.hidden = false;
  }

  compareButton.addEventListener("click", () => {
    if (!current) return;
    baseline = { ...current, source: source.value };
    reset(true);
    source.focus();
  });
  feedback.addEventListener("change", updatePreview);
  for (const field of [comment, excerpt]) field.addEventListener("input", updatePreview);
  get("pilot-copy").addEventListener("click", async () => {
    if (!preview.value || panel.hidden) return;
    const id = generation;
    try {
      await navigator.clipboard.writeText(preview.value);
      if (generation === id) notice.textContent = "Report copied. Nothing posted.";
    } catch {
      if (generation !== id) return;
      preview.focus();
      preview.select();
      notice.textContent = "Copy is unavailable. Select and copy the preview manually.";
    }
  });

  globalThis.SCLPilot = { reset, pause, begin, render };
})();
