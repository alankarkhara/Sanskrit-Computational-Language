"use strict";

(() => {
  // There is no inferred decision logic in this browser adapter. Each accepted
  // option must occur in the current recorded question and its recorded child.
  function nextKey(states, key, choice) {
    const question = states?.[key]?.question;
    if (states?.[key]?.kind !== "clarify" || !Array.isArray(question?.options)) return null;
    if (!question.options.some(option => option.value === choice)) return null;
    if (!/^[a-z][a-zA-Z0-9_]*$/.test(choice)) return null;
    const child = key === "start" ? choice : key + "." + choice;
    return Object.hasOwn(states, child) ? child : null;
  }

  if (typeof module !== "undefined") module.exports = { nextKey };
  if (typeof document === "undefined") return;

  const data = globalThis.SCL_RC4_DATA;
  const byId = (id) => document.getElementById(id);
  const result = byId("result");
  const title = byId("result-title");
  const controls = { back: byId("back"), reset: byId("reset") };
  const history = [];
  let key = "start";
  let track;

  function setLink(id, candidate, host) {
    if (typeof candidate !== "string") return;
    const canonical = host === "doi.org" && candidate.startsWith("10.")
      ? "https://doi.org/" + candidate : candidate;
    try {
      const value = new URL(canonical);
      if (value.protocol === "https:" && value.hostname === host) byId(id).href = value.href;
    } catch { /* Keep the verified static fallback. */ }
  }

  function fillList(element, texts) {
    element.replaceChildren(...texts.map(text => {
      const li = document.createElement("li");
      li.textContent = text;
      return li;
    }));
  }

  function error() {
    result.dataset.kind = "error";
    byId("stage").textContent = "Example unavailable";
    title.textContent = "The recorded output could not be loaded";
    byId("summary").textContent = "No result has been inferred. Reload the page or consult the tagged release to reproduce the example.";
    byId("choices").replaceChildren();
    byId("facts").hidden = true;
    byId("evidence").hidden = true;
    byId("program").hidden = true;
    byId("path").hidden = true;
    controls.back.disabled = true;
    controls.reset.disabled = true;
  }

  function render(focusHeading = false) {
    const state = track.states[key];
    if (!state || !["clarify", "review", "conflict"].includes(state.kind) || typeof state.summary !== "string") {
      error();
      return;
    }
    if (state.kind === "clarify" && (!state.question?.prompt || !Array.isArray(state.question.options) ||
        state.question.options.length < 2 || state.question.options.some(o => !nextKey(track.states, key, o.value)))) {
      error();
      return;
    }
    result.dataset.kind = state.kind;
    byId("stage").textContent = ({
      clarify: history.length === 0 ? "Clarification 1 of 2" : "Clarification 2 of 2",
      review: "Ready for review",
      conflict: "Conflict"
    })[state.kind];
    title.textContent = state.kind === "clarify" ? state.question.prompt :
      state.kind === "review" ? "The plan is ready for review" : "The plan conflicts with the deadline";
    byId("summary").textContent = state.summary;

    const choices = byId("choices");
    choices.replaceChildren();
    if (state.kind === "clarify") {
      for (const option of state.question.options) {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = option.label;
        button.dataset.value = option.value;
        button.addEventListener("click", () => {
          // Ignore callbacks from controls replaced after Back or Reset.
          if (!button.isConnected || !choices.contains(button)) return;
          const child = nextKey(track.states, key, option.value);
          if (!child) return;
          history.push({ key, label: option.label });
          key = child;
          render(true);
        });
        choices.append(button);
      }
    }
    const facts = Array.isArray(state.facts) ? state.facts : [];
    fillList(byId("facts"), facts);
    byId("facts").hidden = !facts.length;
    byId("evidence").open = false;
    byId("evidence").hidden = state.native == null;
    byId("native").textContent = state.native == null ? "" : JSON.stringify(state.native, null, 2);
    const program = state.kind === "review" ? state.native?.native_scl_program : "";
    byId("program").open = false;
    byId("program").hidden = typeof program !== "string" || !program;
    byId("program-code").textContent = typeof program === "string" ? program : "";
    fillList(byId("path-list"), history.map(item => item.label));
    byId("path").hidden = !history.length;
    controls.back.disabled = !history.length;
    controls.reset.disabled = !history.length;
    if (focusHeading) title.focus();
  }

  const selector = byId("track");
  if (!Array.isArray(data?.tracks) || !data.tracks.length ||
      data.tracks.some(item => !item?.id || !item.label || typeof item.scenario !== "string" || !item.states?.start) ||
      new Set(data.tracks.map(item => item.id)).size !== data.tracks.length) {
    error();
    return;
  }

  function loadTrack(id) {
    const target = data.tracks.find(item => item.id === id);
    if (!target) return;
    track = target;
    history.length = 0;
    key = "start";
    selector.value = id;
    byId("scenario").textContent = track.scenario;
    byId("registry-panel").hidden = id !== "identity";
    render();
  }

  for (const item of data.tracks) {
    const option = document.createElement("option");
    option.value = item.id;
    option.textContent = item.label;
    selector.append(option);
  }
  selector.addEventListener("change", () => loadTrack(selector.value));
  byId("trackbar").hidden = false;
  if (typeof data.version === "string") byId("version").textContent = data.version;
  if (typeof data.commit === "string") byId("commit").textContent = data.commit;
  setLink("archive", data.doi, "doi.org");
  setLink("source", data.source, "github.com");
  controls.back.addEventListener("click", () => {
    if (!history.length) return;
    key = history.pop().key;
    render(true);
  });
  controls.reset.addEventListener("click", () => {
    history.length = 0;
    key = "start";
    render(true);
  });
  loadTrack(data.tracks[0].id);
})();
