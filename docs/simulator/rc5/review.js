"use strict";
const examples = [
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
function render(r) {
  out.replaceChildren();
  const a=r.report, d=r.dialogue, w=a.whole_review;
  const routes={full_scl:"Full SCL review",hybrid_scl:"Hybrid review",ordinary_prose:"Plain-prose fallback"};
  status.textContent=routes[a.mode];
  const blocked=r.active.length===1 && r.active[0].reviews?.some(x=>x.blockers?.some(b=>b==="scheduled_order_conflict"||b==="scheduled_time_conflicts_with_deadline"));
  if(r.question) {
    const f=add(out,"fieldset");
    add(f,"legend",r.question.text);
    for(const item of r.question.options) {
      const b=add(f,"button",item.label); b.type="button";
      b.addEventListener("click",()=>request({action:"answer",token:r.question.token,answer:item.answer}));
    }
  } else if(d?.source_issue) {
    add(out,"p",d.source_issue.message);
    add(out,"p","Choose a zone in the fictional context, then check again. RC5 does not invent a clock time.","caption");
  } else if(blocked) add(out,"p","Conflict in the selected reading. The lab has not changed any date, time, or scope.");
  else if(d?.status==="unique_candidate") add(out,"p",r.answers.length ? "One intended reading remains. Check its review status below." : "One formal reading. Check its review status below.");
  else if(w) add(out,"p","Inspect the engine’s interpretation below. No workflow was executed.");
  if(r.answers.length) {
    const list=add(out,"ol"); list.setAttribute("aria-label","Clarification history");
    for(const a of r.answers) add(list,"li",a);
  }
  if(r.active.length) {
    add(out,"p",`${r.active.length} remaining ${r.active.length===1?"reading":"readings"}`,"caption");
    r.active.forEach((row,i)=>reading(out,row,i+1,w?.execution_input?.source ?? w?.native?.source));
  }
  if(a.mode==="hybrid_scl") {
    add(out,"p","Only part of the text has a local hypothesis. The full paragraph remains unresolved.");
    for(const h of a.local_hypotheses) {
      const d=add(out,"details"); add(d,"summary",`Local hypothesis at source characters ${h.start}–${h.end}`);
      add(d,"blockquote",h.source);
      if(h.review.review?.reason) add(d,"p",h.review.review.reason);
      h.review.review?.candidates?.forEach((row,i)=>reading(d,row,i+1,h.review.native?.source));
    }
    if(a.residual_spans.length) {
      const d=add(out,"details"); add(d,"summary","Text outside the local hypotheses");
      for(const h of a.residual_spans) add(d,"blockquote",h.source);
    }
  }
  if(a.mode==="ordinary_prose") {
    add(out,"p","RC5 did not produce a formal interpretation or run an action. No model was called.");
    if(r.boundary?.reason) add(out,"p",r.boundary.reason,"caption");
    add(out,"blockquote",a.source);
  }
  $("machine").hidden=false;
  $("trace").textContent=JSON.stringify(r,null,2);
}
function request(payload) {
  if(!worker) {
    worker=new Worker(new URL("worker.js",location.href));
    worker.onmessage=({data})=>{
      if(data.id!==id) return;
      clearTimeout(timer); $("check").disabled=false;
      if(data.error) invalidate(data.error); else render(data.result);
    };
    worker.onerror=()=>fail("The browser could not start the RC5 engine. Try reloading the lab.");
  }
  const current=++id;
  clearTimeout(timer);
  timer=setTimeout(()=>{if(current===id)fail("The local engine took too long. Try a shorter instruction or reload.");},90000);
  $("check").disabled=true;
  out.querySelectorAll("button").forEach(b=>b.disabled=true);
  status.textContent="Checking with the tagged RC5 engine…";
  worker.postMessage({...payload,id:current});
}
function load() {
  const [,registry,source,tip]=examples[Number($("examples").value)];
  input.value=source; snap.value=registry; zone.value=""; zone.disabled=registry==="math";
  $("example-tip").textContent=tip;
  invalidate("Example loaded. Choose Check with RC5.");
}
examples.forEach(([title],i)=>{const o=add($("examples"),"option",title);o.value=String(i);});
$("examples").addEventListener("change",load);
input.addEventListener("input",()=>invalidate("Text edited. Earlier answers no longer apply. Check the instruction again."));
zone.addEventListener("change",()=>invalidate("Calendar context changed. Check the instruction again."));
snap.addEventListener("change",()=>{zone.disabled=snap.value==="math";invalidate("Registry changed. Check the instruction again.");});
$("check").addEventListener("click",()=>{
  if(!input.value.trim())return invalidate("Enter an instruction first.");
  request({action:"check",source:input.value,snapshot:snap.value,zone:zone.disabled ? null : zone.value || null});
});
load();
