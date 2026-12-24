"use strict";
const examples = [
  ["RC6 · Context-bound workflow","contextual","Nora, read the brief. Then Liam, review it.","Inspect the bound document version, workflow dependency and replay."],
  ["RC6 · Unrestricted prose","free","Explain whether elegance implies scientific truth.","Exact English text reaches the local fallback receiver."],
  ["RC6 · Sanskrit clause","sanskrit","rāmaḥ pustakam paṭhati","Inspect grammatical evidence and candidate meanings, even when no whole-document wire is available."],
  ["RC6 · Conditional Sanskrit","sanskrit","yadi rāmaḥ pustakam paṭhati tarhi sītā patram paṭhati.","Inspect a complete bounded conditional construction."],
  ["RC6 · Embedded Sanskrit","sanskrit","sītā pustakam paṭhati iti rāmaḥ vadati.","Inspect the embedded statement and speaker."],
  ["One deadline, two scopes","workflow","Have Sita share noteA with Rama at 2027-01-02T10:00:00Z before 2027-01-02T11:00:00Z. Then have Rama read it at 2027-01-02T11:00:00Z.","Select each scope in turn. A read at the exact cutoff violates a strict ‘before’ if the cutoff also governs reading."],
  ["Which version of noteB?","workflow","Have Sita read noteB at 2027-01-02T10:00:00Z.","Both versions exist. Choose an identity; no permission changes."],
  ["Operation and condition scope","workflow","If cleared is true, have Rama send book to Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.","Watch how the next question changes after choosing a meaning for ‘send’."],
  ["Date without a time","workflow","Have Sita read noteA on 2027-01-02.","Try supplying a calendar zone. The engine keeps date precision; it does not guess a clock time."],
  ["An instruction with no schedule","workflow","Have Sita read noteB.","Compare this bare instruction with the scheduled version. This RC5 route may withhold formal interpretation."],
  ["An ordinary status question","workflow","Has Sita read noteB?","Compare with the timestamped status question below. Untimed prose is not converted into a read command."],
  ["A supported status question","workflow","Did Sita read noteB at 2027-01-02T10:00:00Z?","Choose the version. No trusted completion receipt is in the fictional snapshot."],
  ["Grammatical modifier attachment","workflow","Rama reads the new book.","Inspect what ‘new’ modifies in the reported interpretation."],
  ["Partial coverage","workflow","Have Sita read noteA at 2027-01-02T10:00:00Z. Discuss its significance.","The local reading is not a resolution of the whole paragraph."],
  ["Explicit math","math","Have Student calculate Computation task: divide 7 and 5.","Inspect the typed operation and its generated SCL for review. This lab does not run a computation workflow."],
  ["Unresolved math scope","math","Calculate twice the sum of seven and five or three.","Does ‘or three’ replace five or the whole expression? This wording is intentionally outside the formal demo. No reading is silently chosen."],
  ["Ordinary prose","workflow","Explain whether elegance implies scientific truth.","The text is preserved verbatim. No AI model is connected."]
];
const $ = id => document.getElementById(id);
const status = $("status"), out = $("result"), input = $("source"), snap = $("snapshot"), zone = $("zone");
let worker, id = 0, timer;
function add(parent,tag,text,cls) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (cls) element.className = cls;
  parent.append(element);
  return element;
}
function json(parent,value) { add(parent,"pre",JSON.stringify(value,null,2)).tabIndex=0; }
function human(value) { return String(value).replaceAll("_"," "); }
function native(parent,s) { if(s) { add(parent,"h4","Generated SCL"); add(parent,"pre",s).tabIndex=0; } }
function reading(parent,row,number,fallback) {
  const d=add(parent,"details",undefined,"reading");
  d.open=number===1;
  add(d,"summary",`Reading ${number}`);
  for(const [i,ev] of (row.semantic ?? row.events ?? []).entries()) {
    const review=row.reviews?.[i];
    add(d,"p",`${ev.label}: ${ev.intent === "status_query" ? "status question about " : ""}${ev.predicate}`);
    add(d,"p",Object.entries(ev.roles ?? {}).map(([k,v])=>`${k}: ${v.map(([a,b])=>`${a} (v${b})`).join(", ")}`).join(" · "),"caption");
    const at=ev.schedule?.at;
    if(at) add(d,"p",`Schedule: ${at.value ?? at.instant ?? JSON.stringify(at)}${at.precision === "date" ? " (date only)" : ""}${at.zone ? " · " + at.zone : ""}`,"caption");
    if(ev.deadline) add(d,"p",`${ev.deadline_exclusive ? "Strict cutoff" : "Deadline"}: ${ev.deadline.value} · ${ev.deadline.scope?.join(", ") ?? ""}`,"caption");
    if(ev.guard) { add(d,"p","Condition or success dependency:","caption"); json(d,ev.guard); }
    if(ev.modifiers?.length) { add(d,"p","Modifier attachment:","caption"); json(d,ev.modifiers); }
    if(review) add(d,"p",`Review: ${human(review.disposition)}${review.blockers?.length ? " · " + review.blockers.map(human).join("; ") : ""}`,"caption");
  }
  native(d,row.native_source ?? fallback);
}
function invalidate(message) {
  id++; clearTimeout(timer); out.replaceChildren(); $("trace").textContent="";
  $("machine").hidden=true; $("machine").open=false;
  $("check").disabled=false; status.textContent=message;
}
function fail(message) {
  worker?.terminate(); worker=null;
  invalidate(message);
}
function renderLegacy(r, parent) {
  
  const a=r.report, d=r.dialogue, w=a.whole_review;
  const routes={full_scl:"Full SCL review",hybrid_scl:"Hybrid review",ordinary_prose:"Plain-prose fallback"};
  add(parent,"h3","Inherited RC5 · "+routes[a.mode]);
  const blocked=r.active.length===1 && r.active[0].reviews?.some(x=>x.blockers?.some(b=>b==="scheduled_order_conflict"||b==="scheduled_time_conflicts_with_deadline"));
  if(r.question) {
    const f=add(parent,"fieldset");
    add(f,"legend",r.question.text);
    for(const item of r.question.options) {
      const b=add(f,"button",item.label); b.type="button";
      b.addEventListener("click",()=>request({action:"answer",token:r.question.token,answer:item.answer}));
    }
  } else if(d?.source_issue) {
    add(parent,"p",d.source_issue.message);
    add(parent,"p","Choose a zone in the fictional context, then check again. RC5 does not invent a clock time.","caption");
  } else if(blocked) add(parent,"p","Conflict in the selected reading. The lab has not changed any date, time, or scope.");
  else if(d?.status==="unique_candidate") add(parent,"p",r.answers.length ? "One intended reading remains. Check its review status below." : "One formal reading. Check its review status below.");
  else if(w) add(parent,"p","Inspect the engine’s interpretation below. No workflow was executed.");
  if(r.answers.length) {
    const list=add(parent,"ol"); list.setAttribute("aria-label","Clarification history");
    for(const a of r.answers) add(list,"li",a);
  }
  if(r.active.length) {
    add(parent,"p",`${r.active.length} remaining ${r.active.length===1?"reading":"readings"}`,"caption");
    r.active.forEach((row,i)=>reading(parent,row,i+1,w?.execution_input?.source ?? w?.native?.source));
  }
  if(a.mode==="hybrid_scl") {
    add(parent,"p","Only part of the text has a local hypothesis. The full paragraph remains unresolved.");
    for(const h of a.local_hypotheses) {
      const d=add(parent,"details"); add(d,"summary",`Local hypothesis at source characters ${h.start}–${h.end}`);
      add(d,"blockquote",h.source);
      if(h.review.review?.reason) add(d,"p",h.review.review.reason);
      h.review.review?.candidates?.forEach((row,i)=>reading(d,row,i+1,h.review.native?.source));
    }
    if(a.residual_spans.length) {
      const d=add(parent,"details"); add(d,"summary","Text outside the local hypotheses");
      for(const h of a.residual_spans) add(d,"blockquote",h.source);
    }
  }
  if(a.mode==="ordinary_prose") {
    add(parent,"p","RC5 did not produce a formal interpretation or run an action. No model was called.");
    if(r.boundary?.reason) add(parent,"p",r.boundary.reason,"caption");
    add(parent,"blockquote",a.source);
  }

}
function request(payload) {
  if(!worker) {
    worker=new Worker(new URL("worker.js",location.href));
    worker.onmessage=({data})=>{
      if(data.id!==id) return;
      clearTimeout(timer); $("check").disabled=false;
      if(data.error) invalidate(data.error); else render(data.result);
    };
    worker.onerror=()=>fail("The browser could not start the RC6 engine. Try reloading the lab.");
  }
  const current=++id;
  clearTimeout(timer);
  timer=setTimeout(()=>{if(current===id)fail("The local engine took too long. Try a shorter instruction or reload.");},90000);
  $("check").disabled=true;
  out.querySelectorAll("button").forEach(b=>b.disabled=true);
  status.textContent="Checking with the tagged RC6 engine…";
  worker.postMessage({...payload,id:current});
}
function layer(parent,title,value){
  const d=add(parent,"details",undefined,"layer");add(d,"summary",title);
  if(value==null || (Array.isArray(value)&&!value.length))add(d,"p","No evidence returned for this scope.");
  else json(d,value);
}
function render(r){
  out.replaceChildren();
  const a=r.report,d=a.document_review,c=a.contextual_review;
  const labels={legacy_full_scl:"Inherited full SCL review",rc6_bounded_review:"RC6 bounded SCL review",rc6_contextual_review:"RC6 context-bound workflow review",ordinary_fallback:"Unchanged English fallback",sanskrit_review_only:"Sanskrit diagnostic review"};
  status.textContent=labels[a.route]||human(a.route);
  const card=add(out,"div",undefined,"route"+(r.fallback?" fallback":""));
  add(card,"strong",r.replay_verified?"Whole-source replay verified":r.fallback?"Plain-prose route: source preserved": "Review evidence (no verified whole-source wire)");
  add(card,"p","Engine status: "+human(a.review_status));
  add(card,"p","Authorization: none · Execution: none","caption");
  if(r.fallback){
    add(out,"h3","Exact source passed to local fallback receiver");
    add(out,"div",r.fallback.source,"preserved");
    add(out,"p","No external model called. Local hypotheses, if any, remain review evidence.","caption");
  }
  if(c?.steps?.length){
    add(out,"h3","Context-bound workflow");
    for(const [i,s] of c.steps.entries()){
      const x=add(out,"div",undefined,"step");
      add(x,"strong",`${i+1}. ${s.actor?.id??"?"} · ${s.action} · ${s.object?.id??"?"}`);
      if(s.after_step!=null)add(x,"p","Depends on step "+s.after_step,"caption");
      json(x,s);
    }
  }
  if(a.wire && r.replay_verified)native(out,a.wire);
  add(out,"h3","Analysis by scope");
  layer(out,"Clause · Pāṇinian and Alankar evidence",d?{atomic:a.atomic_clause,leaves:d.clause,compatibility:d.compatibility?.clause}:null);
  layer(out,"Sentence · Composition and constructions",d?{sentences:d.sentence,construction:d.construction_review,embedded:d.construction_review_v2,composed:d.composed_review}:null);
  layer(out,"Paragraph · Context and reference",d?.paragraph);
  layer(out,"Workflow · Steps, guards and time",c??d?.workflow);
  layer(out,"Questions and competing interpretations",d?.questions);
  if(r.legacy)renderLegacy(r.legacy,out);
  else if(a.rc5_report)layer(out,"Inherited RC5 baseline",a.rc5_report);
  $("machine").hidden=false;$("trace").textContent=JSON.stringify(r,null,2);
}
function context(){
  const notes={contextual:"Nora and Liam; brief v1. If a zone is selected, the fixed clock is 2027-02-10 19:00 UTC.",free:"No fictional identities or calendar premises supplied.",workflow:"Sita, Rama, book, noteA and versions 1 and 2 of noteB; no grants or receipts.",math:"Student and Computation task; review only.",sanskrit:"Rama, Sita, book (pustaka), letter (patra). IAST input."};
  $("context-note").textContent=notes[snap.value];
  zone.disabled=!["workflow","contextual"].includes(snap.value);
}
function load(){
  const [,registry,source,tip]=examples[Number($("examples").value)];
  input.value=source;snap.value=registry;zone.value=registry==="contextual"?"America/Vancouver":"";
  $("example-tip").textContent=tip;context();invalidate("Example loaded. Choose Analyze with RC6.");
}
examples.forEach(([title],i)=>{const o=add($("examples"),"option",title);o.value=String(i);});
$("examples").addEventListener("change",load);
input.addEventListener("input",()=>invalidate("Source edited. Earlier results no longer apply."));
zone.addEventListener("change",()=>invalidate("Calendar changed. Analyze again."));
snap.addEventListener("change",()=>{context();invalidate("Context changed. Analyze again.");});
$("check").addEventListener("click",()=>{
  if(!input.value.trim())return invalidate("Enter source text first.");
  request({action:"check",source:input.value,snapshot:snap.value,zone:zone.disabled?null:zone.value||null});
});
load();
