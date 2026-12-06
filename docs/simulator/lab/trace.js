"use strict";

(() => {
  const $ = id => document.getElementById(id);
  const n = (tag, text) => {
    const el = document.createElement(tag); if (text !== undefined) el.textContent = text; return el;
  };
  const view = document.querySelector(".trace-layout");
  const tabs = document.querySelector(".trace-tabs");
  const keys = ["lab","trace"];
  const reading = $("trace-reading"), comparison = $("trace-compare");
  let payload = null;
  let remaining = [];
  const defaultSummary = $("trace-summary").textContent;

  function switchView(which, focus = false) {
    view.dataset.view = which;
    for (const key of keys) $(key+"-tab").setAttribute("aria-pressed",String(key === which));
    if (focus) $(which+"-tab").focus();
  }
  for (const key of keys) $(key+"-tab").addEventListener("click",() => switchView(key));
  tabs.addEventListener("keydown",e=>{
    if (!["ArrowRight","ArrowLeft","Home","End"].includes(e.key)) return;
    e.preventDefault();
    switchView(e.key==="Home" ? "lab" : e.key==="End" ? "trace" : view.dataset.view==="lab" ? "trace" : "lab", true);
  });
  tabs.hidden = false;

  function lines(s) {return s.replace(/\r\n/g,"\n").split("\n");}
  // Longest common subsequence keeps alignment correct when a line is inserted
  // or repeated. This comparison never changes the RC4 outputs.
  function changes(a,b) {
    const matrix=Array.from({length:a.length+1},()=>new Uint16Array(b.length+1));
    for(let i=a.length-1;i>=0;i--) for(let j=b.length-1;j>=0;j--)
      matrix[i][j]=a[i]===b[j] ? 1+matrix[i+1][j+1] : Math.max(matrix[i+1][j],matrix[i][j+1]);
    let i=0,j=0;const unchangedA=new Set(),unchangedB=new Set();
    while (i<a.length && j<b.length) {
      if(a[i]===b[j]) {unchangedA.add(i++);unchangedB.add(j++);}
      else if(matrix[i+1][j]>=matrix[i][j+1]) i++;
      else j++;
    }
    return [unchangedA,unchangedB];
  }
  function code(target, text, common) {
    const fragments=lines(text).map((line,i)=>{
      const el=n("span",line || " ");
      el.className=common && !common.has(i) ? "trace-code-row trace-changed" : "trace-code-row";
      return el;
    });
    target.replaceChildren(...fragments);
  }

  function spanRow(item) {
    if (!item.source_span?.text) return null;
    const s=item.source_span;
    const li=n("li");
    const quote=n("q",s.text);quote.className="trace-source-fragment";
    li.append(quote, n("span",` [${s.start}, ${s.end})`));
    if(item.rule_id) li.append(n("span"," · "), n("code",item.rule_id));
    if(item.value !== undefined) {
      const value=typeof item.value === "string" ? item.value : JSON.stringify(item.value);
      li.append(n("span"," → "),n("code",value));
    }
    if (item.antecedent_span?.text) li.append(n("span",` · refers back to “${item.antecedent_span.text}”`));
    if (item.role_definition?.sutra) li.append(n("span"," · role reference "+item.role_definition.sutra));
    return li;
  }
  function txtOption(label,value){const el=n("option",label);el.value=value;return el;}
  function labelOf(r){return r.label + (r.aliases.length>1 ? " (same structure: "+r.aliases.slice(1).join(", ")+")" : "");}

  function drawCode() {
    const chosen=remaining.find(r=>r.label===reading.value);
    const other=remaining.find(r=>r.label===comparison.value);
    $("trace-difference").hidden=!chosen||!other||chosen.label===other.label;
    if (!chosen) return;
    if (!$("trace-difference").hidden) {
      const [a,b]=changes(lines(chosen.native),lines(other.native));
      code($("trace-primary-code"),chosen.native,a);
      code($("trace-compare-code"),other.native,b);
    } else {
      code($("trace-primary-code"),chosen.native,null);
      $("trace-compare-code").replaceChildren();
    }
  }

  function selectReading(changeCompare=true) {
    const r=remaining.find(x=>x.label===reading.value);
    const witnesses=$("trace-witnesses");
    witnesses.replaceChildren();
    const diagnostic=payload.trace?.diagnostic;
    if (r) {
      const list=n("ol");list.className="trace-witness-list";
      for (const item of (r.witnesses||[])) {const li=spanRow(item);if(li)list.append(li);}
      witnesses.append(list.children.length ? list : n("p","No source-span witnesses were emitted for this reading."));
    } else if (payload.trace?.status_query_spans) {
      const list=n("ol");list.className="trace-witness-list";
      for(const span of payload.trace.status_query_spans) {
        const li=spanRow({source_span:span});if(li)list.append(li);
      }
      witnesses.append(n("p","The lab recognized a question about a past read, not a workflow command."),list);
    } else if (payload.dateClarification?.source_span) {
      const list=n("ol");list.className="trace-witness-list";
      const li=spanRow({source_span:payload.dateClarification.source_span});if(li)list.append(li);
      witnesses.append(n("p",payload.dateClarification.kind === "no_schedule"
        ? "The lab recognized the action here, but there is no schedule. No native SCL was emitted."
        : "The lab found this timing phrase in the clause RC4 could not schedule. No native SCL was emitted."),list);
    } else if (diagnostic?.source_span) {
      const list=n("ol");list.className="trace-witness-list";const li=spanRow(diagnostic);if(li)list.append(li);
      witnesses.append(n("p","RC4 stopped at this source fragment. It did not match it to a workflow."),list);
    } else witnesses.append(n("p","RC4 did not emit a source-span witness. See the decision below for its diagnostic."));
    $("trace-spans-note").hidden=!r;
    $("trace-primary").hidden=!r;
    $("trace-compare-wrap").hidden=remaining.length<2;
    $("trace-code-note").textContent=!r ? "No native SCL was emitted for this input." :
      payload.status==="revise_time_conflict" ? "These were proposals before review. RC4 stopped because the selected timing conflicts." :
      remaining.length>1 ? "These are remaining native proposals. Select a second reading to see which lines differ." :
      "Exact native SCL for this interpretation. It is not an approval or an execution record.";
    if(changeCompare) {
      comparison.replaceChildren(txtOption("No comparison",""));
      for (const other of remaining.filter(x=>x!==r)) comparison.append(txtOption(labelOf(other),other.label));
    }
    drawCode();
  }

  function render(value, explanation) {
    payload=value;
    remaining=Array.isArray(value.trace?.remaining) ? value.trace.remaining.filter(r=>typeof r.native==="string") : [];
    $("trace-live").hidden=false;
    $("trace-summary").textContent=value.status==="status_query" ?
      "This is a read-only status check against the fictional snapshot, not an RC4 workflow translation." : value.trace ?
      "Source evidence and code came from the same RC4 check. Changing the wording clears this trace." :
      "The engine did not provide source evidence for this response.";
    $("trace-reader").hidden=remaining.length<2;
    reading.replaceChildren(...remaining.map(r=>txtOption(labelOf(r),r.label)));
    const out=$("trace-decision");
    out.replaceChildren(n("strong",explanation.heading), n("p",explanation.message));
    const diagnostic=value.trace?.diagnostic;
    if(diagnostic?.code) {const p=n("p","Engine diagnostic: ");p.append(n("code",diagnostic.code));out.append(p);}
    if(Array.isArray(value.conflicts)&&value.conflicts.length) {
      const list=n("ul");
      for(const c of value.conflicts) list.append(n("li",`${c.step}: ${c.at} must be before ${c.cutoff}.`));
      out.append(list);
    }
    const answers=value.details?.history;
    if(Array.isArray(answers)&&answers.length){
      const list=n("ol");list.className="trace-history";
      for(const answer of answers) list.append(n("li",`${answer.field}: ${JSON.stringify(answer.value)}`));
      out.append(n("h4","Clarifications already applied"),list);
    }
    selectReading();
    if(remaining.length>1) {
      // Prefer the smallest non-identical contrast for the initial comparison.
      const first=remaining[0];
      const a=lines(first.native);
      const score=r=>{const b=lines(r.native);return a.length+b.length-2*changes(a,b)[0].size;};
      const nearest=remaining.slice(1).filter(r=>r.native!==first.native).sort((x,y)=>score(x)-score(y))[0];
      if(nearest){comparison.value=nearest.label;drawCode();}
    }
  }
  reading.addEventListener("change",()=>selectReading());
  comparison.addEventListener("change",drawCode);
  function reset(){
    payload=null;remaining=[];
    $("trace-live").hidden=true;
    $("trace-summary").textContent=defaultSummary;
    for(const id of ["trace-witnesses","trace-primary-code","trace-compare-code","trace-decision"]) $(id).replaceChildren();
    reading.replaceChildren();comparison.replaceChildren();
  }
  globalThis.SCLTraceView={render,reset};
})();
