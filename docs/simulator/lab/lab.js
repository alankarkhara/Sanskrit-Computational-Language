"use strict";

(() => {
  const get = (id) => document.getElementById(id);
  const node = (tag, text) => {
    const item = document.createElement(tag);
    if (text !== undefined) item.textContent = text;
    return item;
  };
  const input = get("source");
  const resultPanel = get("result");
  const heading = get("result-title");
  const examples = globalThis.SCL_LAB_EXAMPLES || [];
  const maxLength = 4096;
  let worker = null;
  let serial = 0;
  let pending = null;
  let watchdog = null;
  let answers = [];
  let labels = [];
  let current = null;

  function status(kind, label, title, message) {
    resultPanel.dataset.kind = kind;
    if (kind === "idle" || kind === "error" || kind === "busy") delete resultPanel.dataset.status;
    resultPanel.setAttribute("aria-busy", String(kind === "busy"));
    get("status").textContent = label;
    heading.textContent = title;
    get("summary").textContent = message;
  }

  function setControls() {
    const busy = pending !== null;
    get("char-count").textContent = input.value.length.toLocaleString("en") + " / 4,096 characters";
    get("analyze").disabled = busy || !input.value.trim() || input.value.length > maxLength;
    get("reset").disabled = !busy && !answers.length && current === null;
    get("back").disabled = busy || !answers.length;
    get("confirm").hidden = busy || !current || current.status !== "confirm_interpretation" ||
      typeof current.dialogue_digest !== "string" || !current.dialogue_digest;
  }

  function clearPanels() {
    get("choices").replaceChildren();
    for (const id of ["steps", "candidates"]) get(id).replaceChildren();
    for (const id of ["candidate-details", "evidence", "history", "steps"]) get(id).hidden = true;
    get("candidate-details").open = false;
    get("evidence").open = false;
    get("machine").textContent = "";
    get("history-list").replaceChildren();
    globalThis.SCLTraceView?.reset();
  }

  function forgetRequest() {
    pending = null;
    if (watchdog !== null) clearTimeout(watchdog);
    watchdog = null;
  }

  function reset(preserveComparison = false) {
    globalThis.SCLPilot?.reset(preserveComparison);
    forgetRequest();
    answers = [];
    labels = [];
    current = null;
    clearPanels();
    status("idle", "No check yet", "Ready to check", "Choose Check instruction to analyze this exact wording.");
    setControls();
  }

  function fail(error, focus = false) {
    forgetRequest();
    clearPanels();
    current = null;
    status("error", "Check failed", "The lab could not finish this check",
      "No result was assumed. Try checking again, or use the guided simulator.");
    if (error) {
      get("evidence").hidden = false;
      get("machine").textContent = typeof error === "string" ? error : JSON.stringify(error, null, 2);
    }
    setControls();
    if (focus) heading.focus();
  }

  function ensureWorker() {
    if (worker) return worker;
    const activeWorker = new Worker("worker.js?v=6");
    worker = activeWorker;
    activeWorker.addEventListener("message", ({ data }) => {
      if (worker !== activeWorker || !pending || !data || data.id !== pending.id) return;
      const { focus } = pending;
      forgetRequest();
      if (data.error || !data.result || typeof data.result !== "object") {
        fail(data.error, focus);
        return;
      }
      current = data.result;
      render(current);
      if (focus) heading.focus();
    });
    activeWorker.addEventListener("error", () => {
      if (worker !== activeWorker) return;
      const focus = pending?.focus;
      const waiting = pending !== null;
      activeWorker.terminate();
      worker = null;
      if (waiting) fail("The browser engine did not load or encountered an error.", focus);
    });
    return activeWorker;
  }

  function send(confirmDigest, focus = true) {
    if (!input.value.trim() || input.value.length > maxLength || pending) return;
    const id = ++serial;
    const source = input.value;
    const request = { id, source, answers: answers.slice() };
    if (confirmDigest) request.confirmDigest = confirmDigest;
    current = null;
    globalThis.SCLPilot?.pause();
    clearPanels();
    const busyTitle = confirmDigest ? "Reviewing the selected interpretation" : "Checking the instruction";
    status("busy", "Checking", busyTitle, "The first check may take longer while the browser loads the engine.");
    pending = { id, focus };
    setControls();
    try {
      const activeWorker = ensureWorker();
      activeWorker.postMessage(request);
      watchdog = setTimeout(() => {
        if (pending?.id !== id || worker !== activeWorker) return;
        activeWorker.terminate();
        worker = null;
        fail("The browser engine did not respond within two minutes.", focus);
      }, 120000);
    } catch {
      fail("Web Workers are unavailable in this browser, or engine initialization failed.", focus);
    }
  }

  function presentHistory() {
    const list = get("history-list");
    list.replaceChildren(...labels.map(text => node("li", text)));
    get("history").hidden = !labels.length;
  }

  function showCandidates(value) {
    const rows = Array.isArray(value.candidates) ? value.candidates :
      value.candidates && typeof value.candidates === "object"
        ? Object.entries(value.candidates).map(([label, candidate]) => ({ label, native: candidate?.native ?? candidate }))
        : [];
    if (typeof value.selectedNative === "string" && value.selectedNative.trim() &&
        !rows.some(row => row?.native === value.selectedNative)) rows.push({ label: "Selected interpretation", native: value.selectedNative });
    const safe = rows.filter(candidate => typeof candidate?.native === "string" && candidate.native.trim());
    if (!safe.length) return;
    get("candidate-details").hidden = false;
    for (const [i, candidate] of safe.entries()) {
      const label = typeof candidate.label === "string" ? candidate.label : "Reading " + (i + 1);
      const pre = node("pre");
      pre.tabIndex = 0;
      pre.setAttribute("aria-label", label);
      pre.append(node("code", candidate.native));
      get("candidates").append(node("h3", label), pre);
    }
  }

  function reviewSteps(review) {
    const steps = get("steps");
    if (!Array.isArray(review.steps) || !review.steps.length) return;
    steps.hidden = false;
    steps.append(node("h3", "Resolved steps"));
    const list = node("ol");
    for (const step of review.steps) {
      if (!step || typeof step !== "object") {
        list.append(node("li", String(step)));
        continue;
      }
      const textKeys = { actor: "Actor", operation: "Operation", verb: "Operation", object: "Object", recipient: "Recipient",
        at: "Scheduled (UTC)", start: "Earliest time (UTC)", end: "Cutoff (UTC)", after: "Scheduled after", needs: "Requires success of",
        guard: "Snapshot guard" };
      const fields = [];
      for (const [name, display] of Object.entries(textKeys)) {
        const value = step[name];
        if (value === null || value === undefined || value === "" || (Array.isArray(value) && !value.length)) continue;
        const isTimestamp = (name === "start" || name === "at" || name === "end") && Number.isSafeInteger(value);
        const instant = isTimestamp ? new Date(value * 1000) : null;
        const out = instant && Number.isFinite(instant.getTime()) ? instant.toISOString().replace(".000Z", "Z") :
          typeof value === "string" ? value :
          Array.isArray(value) && value.every(v => typeof v === "string") ? value.join(", ") : JSON.stringify(value);
        fields.push(display + ": " + out);
      }
      const row = node("li");
      const label = step.id || step.step_id || "Step";
      row.append(node("strong", String(label)), node("div", fields.join(" · ") || "See machine output for step fields."));
      list.append(row);
    }
    steps.append(list);
  }

  function showClarification(question) {
    if (!question || typeof question.id !== "string" || !Array.isArray(question.options)) return false;
    const options = question.options.filter(option => typeof option?.id === "string" && typeof option.description === "string");
    if (!options.length) return false;
    const choices = get("choices");
    for (const option of options) {
      const button = node("button", option.description);
      button.type = "button";
      button.dataset.value = option.id;
      button.addEventListener("click", () => {
        if (pending || current?.question !== question || !choices.contains(button)) return;
        answers.push({ question_id: question.id, option_id: option.id });
        labels.push(option.description);
        send();
      });
      choices.append(button);
    }
    return true;
  }

  function showDateClarification(value) {
    const timing = value.dateClarification;
    const span = timing.source_span;
    const noSchedule = timing.kind === "no_schedule";
    const clockOnly = timing.kind === "clock_without_date";
    const relative = timing.kind === "relative_without_clock";
    const explicitNow = timing.kind === "explicit_now";
    const needsDate = noSchedule || clockOnly || relative;
    const day = timing.date;
    if (timing.kind === "invalid_clock") {
      status("withheld", "Invalid clock time", "Check the clock time",
        timing.clock + " is not a valid time. Correct it and check again. No plan was generated.");
      return;
    }
    if (timing.kind === "invalid_date") {
      status("withheld", "Invalid date", "Check the calendar date",
        day + " is not a valid calendar date. Correct it and check again. No plan was generated.");
      return;
    }
    if (explicitNow) {
      const source = input.value;
      const utc = new Date(timing.snapshot_reference).toISOString().replace(".000Z","Z");
      status("clarify","Clarification needed","Use the simulator’s fixed clock?",
        "You said “" + span.text + ".” The lab can use its fictional time (" + utc + "), not your device clock. Nothing was scheduled.");
      const button = node("button","Use fictional now and recheck");
      button.type = "button";
      button.addEventListener("click", () => {
        if (pending || current !== value || source !== input.value) return;
        const revised = source.slice(0,span.start) + "at " + timing.snapshot_reference + source.slice(span.end);
        if (revised.length > maxLength) return;
        input.value = revised;
        reset(true);
        globalThis.SCLPilot?.begin();
        send();
      });
      get("choices").append(button);
      return;
    }
    const frame = timing.frame;
    status("clarify", "Clarification needed", noSchedule ? "When should this happen?" : clockOnly ? "What date and time zone for " + timing.clock + "?" :
        relative ? "What exact date, time and zone?" : "What time on " + day + "?",
      noSchedule
        ? "Recognized: " + frame.actor + " · " + frame.verb.toLowerCase() + " · " + frame.object +
          (frame.recipient ? " · recipient: " + frame.recipient : "") +
          ". Choose the lab’s fictional now, enter a date and time, or leave it unscheduled. Nothing was assumed."
        : clockOnly ? "The lab kept the clock time. Enter the date and zone it belongs to. No date or zone was assumed."
        : relative ? "Enter the calendar date you mean by “" + timing.relative + ",” plus a time and zone. The lab does not use your device date."
        : "SCL kept the date. Enter an exact time and time zone, or tell us that any time that day is acceptable. No time was assumed.");
    const choices = get("choices");
    const box = node("div");
    box.className = "date-clarification";
    const dateInput = node("input");
    dateInput.type = "date";
    dateInput.required = true;
    const dateLabel = node("label","Calendar date");
    dateLabel.append(dateInput);
    const clock = node("input");
    clock.type = "time";
    clock.required = true;
    clock.step = "1";
    if (clockOnly) clock.value = timing.clock;
    const zone = node("input");
    zone.type = "text";
    zone.placeholder = "UTC, -08:00 or America/Vancouver";
    zone.autocomplete = "off";
    zone.autocapitalize = "off";
    zone.spellcheck = false;
    zone.maxLength = 64;
    zone.required = true;
    const clockLabel = node("label","Local time");
    const zoneLabel = node("label","Time zone or UTC offset");
    clockLabel.append(clock);
    zoneLabel.append(zone);
    const exact = node("button","Use this time and recheck");
    const anytime = node("button",needsDate ? "Leave unscheduled" : "Any time that day");
    const now = node("button","Use fictional now and recheck");
    exact.type = anytime.type = now.type = "button";
    const notice = node("p");
    notice.setAttribute("role", "status");
    notice.className = "caption date-notice";
    const source = input.value;
    const stillCurrent = () => !pending && current === value && input.value === source &&
      source.slice(span.start,span.end) === span.text;
    function recheck(timestamp) {
      const offset = noSchedule ? timing.insert_at : span.start;
      if (!stillCurrent() || !Number.isSafeInteger(offset) || offset < span.start || offset > span.end) return;
      const revised = source.slice(0,offset) + (noSchedule ? " at " : "at ") + timestamp +
        source.slice(noSchedule ? offset : span.end);
      if (revised.length > maxLength) {
        notice.textContent = "The revised instruction is too long. Shorten it before checking.";
        return;
      }
      input.value = revised;
      reset(true);
      globalThis.SCLPilot?.begin();
      send();
    }
    exact.addEventListener("click", () => {
      if (!stillCurrent()) return;
      if ((needsDate && !dateInput.reportValidity()) || !clock.reportValidity() || !zone.reportValidity()) return;
      const name = zone.value.trim();
      const offset = /^[+-](?:[01][0-9]|2[0-3]):[0-5][0-9]$/.test(name) && name !== "-00:00";
      const named = /^[A-Za-z][A-Za-z0-9_+-]*(?:\/[A-Za-z0-9_+-]+)+$/.test(name);
      if (!offset && !named && name.toUpperCase() !== "UTC") {
        notice.textContent = "Use UTC, a known time zone like America/Vancouver, or a specific offset like -08:00.";
        return;
      }
      const suffix = offset ? name : named ? " in " + name : "Z";
      const exactTime = clock.value.length === 5 ? clock.value + ":00" : clock.value;
      const selectedDate = needsDate ? dateInput.value : day;
      if (!/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(selectedDate)) {
        notice.textContent = "Enter a date with a four-digit year.";
        return;
      }
      recheck(selectedDate + "T" + exactTime + suffix);
    });
    anytime.addEventListener("click", () => {
      if (!stillCurrent()) return;
      notice.textContent = needsDate
        ? "This action is left unscheduled. The original instruction is unchanged, and no timed plan was generated."
        : "No exact time selected for " + day + ". This lab cannot review an action scheduled for an entire day. The original instruction is unchanged, and no plan was generated.";
    });
    if (noSchedule) {
      const utc = new Date(timing.snapshot_reference).toISOString().replace(".000Z","Z");
      const hint = node("p","Fictional now: " + utc + ". This uses the lab’s fixed clock, not your device time.");
      hint.className = "caption date-notice";
      const corrections = [timing.actor_id_hint, timing.object_id_hint].filter(Boolean);
      if (corrections.length) {
        const ids = node("p","The lab’s IDs are case-sensitive. Try " + corrections.join(" and ") + " in your instruction.");
        ids.className = "caption date-notice";
        box.append(ids);
      }
      now.addEventListener("click", () => recheck(timing.snapshot_reference));
      box.append(dateLabel);
      box.append(clockLabel,zoneLabel,exact,anytime,now,hint,notice);
    } else {
      if (needsDate) box.append(dateLabel);
      box.append(clockLabel,zoneLabel,exact,anytime,notice);
    }
    choices.append(box);
  }

  function showReadStatus(value) {
    const inquiry = value.readStatus;
    const {actor, object, registered, unknown} = inquiry;
    const missing = unknown.length > 0;
    const needsSpelling = !missing && (actor !== registered.actor || object !== registered.object);
    let message;
    if (missing) {
      const fields = unknown.map(k => k === "actor" ? "actor “" + actor + "”" : "document “" + object + "”");
      message = unknown.includes("object") && /^(it|them|this|that)$/i.test(object)
        ? "Which document do you mean by “" + object + "”? Give its exact registered ID. No read was requested or scheduled."
        : "The fictional snapshot does not recognize " + fields.join(" or ") +
          ". Check the registered IDs. No read was requested or scheduled.";
    } else {
      message = (needsSpelling ? "If you mean the registered IDs " + registered.actor + " and " + registered.object + ": " : "") +
        "The fictional snapshot has no verified record that " + registered.actor + " read " + registered.object +
        ". That does not mean the read did not happen. Nothing was scheduled.";
    }
    status("status-answer","Status question",missing ? "Unknown registered ID" : "Cannot verify the read",message);
    function addChoice(label, wording) {
      const button = node("button",label);
      button.type = "button";
      const source = input.value;
      button.addEventListener("click", () => {
        if (pending || current !== value || source !== input.value) return;
        input.value = wording;
        reset(true);
        globalThis.SCLPilot?.begin();
        send();
      });
      get("choices").append(button);
    }
    if (needsSpelling) {
      addChoice("Check using the registered IDs", "Has " + registered.actor + " read " + registered.object + "?");
    } else if (!missing) {
      addChoice("I meant to request a new read", "Have " + actor + " read " + object + ".");
    }
  }

  function showWordingSuggestion(value) {
    const source = input.value;
    status("clarify","Clarification needed","Check this wording?",
      "The lab can offer the wording below. It will not use the rewrite unless you choose to check it.");
    const proposed = node("pre",value.wordingSuggestion);
    proposed.tabIndex = 0;
    const button = node("button","Use suggested wording and recheck");
    button.type = "button";
    button.addEventListener("click", () => {
      if (pending || current !== value || input.value !== source || value.wordingSuggestion.length > maxLength) return;
      input.value = value.wordingSuggestion;
      reset(true);
      globalThis.SCLPilot?.begin();
      send();
    });
    get("choices").append(proposed,button);
  }

  function render(value) {
    clearPanels();
    resultPanel.dataset.status = String(value.status || "unknown");
    let label;
    const question = value.question;
    const prompt = typeof question === "string" ? question :
      typeof question?.question === "string" ? question.question : null;
    const n = value.remaining_meanings;
    const remaining = Number.isSafeInteger(n) && n > 0 ? n + (n === 1 ? " reading remains. " : " readings remain. ") : "";
    if (value.review && typeof value.review === "object") {
      const ready = value.review.state === "ready";
      status(ready ? "review" : "withheld", ready ? "Ready for review" : "Review needs attention",
        ready ? "Ready for review, not approved" : "The snapshot review is not ready",
        ready ? "The selected interpretation is shown against the fictional snapshot. Nothing was approved or executed." :
          (typeof value.review.reason === "string" ? "Review reason: " + value.review.reason + ". " : "") +
          "The interpretation did not produce a ready plan against the fictional snapshot. See the machine output for details. Nothing was approved or executed.");
      reviewSteps(value.review);
    } else if (typeof value.questionBoundary === "string") {
      status("withheld","Question, not a command","The lab cannot answer that question",
        value.questionBoundary + " No read was requested or scheduled.");
    } else if (value.status === "clarify_wording" && typeof value.wordingSuggestion === "string") {
      showWordingSuggestion(value);
    } else if (value.status === "status_query" && value.readStatus) {
      showReadStatus(value);
    } else if (value.status === "revise_time_conflict" || value.status === "conflict") {
      status("conflict", "Conflict", "The deadlines and times conflict",
        (prompt ? prompt + " " : "") + "No timestamp or deadline was changed. Edit the wording or go back and choose a different scope.");
      if (Array.isArray(value.conflicts) && value.conflicts.length) {
        const steps = get("steps");
        steps.hidden = false;
        steps.append(node("h3", "Recorded conflict"));
        const list = node("ul");
        for (const c of value.conflicts) {
          const line = c && typeof c === "object" && c.at && c.cutoff
            ? (c.step ? c.step + ": " : "") + "Scheduled at " + c.at + "; must occur before " + c.cutoff + "."
            : typeof c === "string" ? c : JSON.stringify(c);
          list.append(node("li", line));
        }
        steps.append(list);
      }
    } else if (value.status === "confirm_interpretation") {
      status("review", "Interpretation found", "Check the interpretation before review",
        remaining + "Inspect the generated SCL reading if you like, then choose Review this interpretation. This is not approval.");
    } else if ((value.status === "clarify_date" || value.status === "clarify_schedule") && value.dateClarification) {
      showDateClarification(value);
    } else if ((value.status === "clarification_required" || value.status === "clarify") && showClarification(question)) {
      status("clarify", "Clarification needed", prompt || "Which reading did you intend?",
        remaining + "Your choice will narrow the workflow without approving it.");
    } else {
      label = value.status === "clarify_source" ? "Revise the wording" : "Not represented";
      status("withheld", label, value.status === "clarify_source" ? "RC4 needs a clearer instruction" : "RC4 withheld the workflow",
        (prompt ? prompt + " " : "") + "No partial plan was assumed or executed. Try specific actors, known object IDs, and explicit times.");
    }

    presentHistory();
    showCandidates(value);
    get("evidence").hidden = false;
    get("machine").textContent = JSON.stringify(value, null, 2);
    globalThis.SCLTraceView?.render(value, {
      heading: heading.textContent, message: get("summary").textContent
    });
    globalThis.SCLPilot?.render(value);
    setControls();
  }

  get("analyze").addEventListener("click", () => {
    globalThis.SCLPilot?.begin();
    answers = [];
    labels = [];
    send();
  });
  get("back").addEventListener("click", () => {
    if (!answers.length) return;
    answers.pop();
    labels.pop();
    send();
  });
  get("reset").addEventListener("click", () => {
    reset();
    input.focus();
  });
  get("confirm").addEventListener("click", () => {
    if (current?.status === "confirm_interpretation" && current.dialogue_digest) send(current.dialogue_digest);
  });
  input.addEventListener("input", () => reset(true));

  for (const example of examples) {
    const article = node("article");
    const group = node("p", example.group);
    group.className = "kicker";
    const source = node("p");
    source.className = "example-source";
    source.append(node("code", example.source));
    const button = node("button", "Load example");
    button.type = "button";
    button.className = "example-load";
    button.dataset.example = example.id;
    button.setAttribute("aria-label", "Load example: " + example.title);
    button.addEventListener("click", () => {
      input.value = example.source;
      reset();
      input.focus();
    });
    article.append(group, node("h3", example.title), node("p", example.description), source, button);
    get("example-list").append(article);
  }

  if (examples[0]) input.value = examples[0].source;
  setControls();
})();
