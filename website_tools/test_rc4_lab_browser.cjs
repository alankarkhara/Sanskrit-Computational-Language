"use strict";
const assert = require("node:assert/strict");
const wordingCases = require("./rc4_lab_wording_cases.json");
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "playwright-core");
const origin = process.env.LAB_TEST_ORIGIN || "http://127.0.0.1:8766";
const lab = origin + (process.env.LAB_TEST_PREFIX || "") + "/simulator/lab/";
const checks = {
  "one-read":"confirm_interpretation","deadline":"clarification_required",
  "object":"clarification_required","order-success":"clarification_required",
  "scheduled-offset":"confirm_interpretation","guard":"clarification_required",
  "new-paragraph":"confirm_interpretation","send":"clarification_required",
  "city-clock":"confirm_interpretation","undefined-object":"confirm_interpretation",
  "read-status":"status_query","no-schedule":"clarify_schedule","date-only":"clarify_date","no-clock":"clarify_source","unsupported":"unsupported",
};
(async () => {
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM||"/usr/bin/chromium", args:["--no-sandbox"]});
  try {
    for(const width of [390,1366]) {
      const p=await browser.newPage({viewport:{width,height:900}});
      const issues=[];
      p.on("pageerror",e=>issues.push(e.message));
      p.on("console",m=>{if(m.type()==="error"&&!m.text().includes("favicon")) issues.push(m.text())});
      await p.route("**/*",r=>{
        const q=r.request();
        if(!q.url().startsWith(origin+"/")||q.method()!=="GET"){issues.push("Unexpected network request");return r.abort();}
        return r.continue();
      });
      await p.goto(lab);
      const machine=p.locator("#machine");
      const result=async()=>JSON.parse(await machine.textContent());
      const rendered=async()=>p.waitForFunction(()=>{
        const raw=document.querySelector("#machine")?.textContent;
        return raw?.length>0 && document.querySelector("#result").dataset.kind!=="busy";
      },{}, {timeout:55000});
      const checkText=async()=>{await p.locator("#analyze").click();await rendered();return result();};
      const select=async(id)=>p.locator("#example-list [data-example="+JSON.stringify(id)+"]").click();
      const pick=async(v)=>{await p.locator("#choices [data-value="+JSON.stringify(v)+"]").click();await rendered();return result();};
      const review=async()=>{await p.locator("#confirm").click();await rendered();return result();};
      for (const [id,status] of Object.entries(checks)) {
        await select(id);
        assert.equal((await checkText()).status,status,id);
      }
      await select("deadline");
      await checkText();
      const trace = p.locator("#parser-trace");
      const showTrace = async()=>{
        if(width<928) await p.locator("#trace-tab").click();
        assert.equal(await trace.isVisible(),true);
      };
      const showLab = async()=>{
        if(width<928) await p.locator("#lab-tab").click();
        assert.equal(await p.locator("#source").isVisible(),true);
      };
      await showTrace();
      assert.equal(await p.locator("#trace-reading option").count(),4);
      assert.match(await p.locator("#trace-witnesses").innerText(),/SCL-EN-EXPLICIT-ACTOR/);
      assert.match(await p.locator("#trace-witnesses").innerText(),/refers back to “noteB”/);
      assert.match(await p.locator("#trace-primary-code").innerText(),/pariccheda/);
      if(width<928) assert.equal(await p.locator("#source").isVisible(),false);
      await showLab();
      assert.equal(await p.locator("#choices button").count(),2);
      assert.equal((await pick("option2")).status,"revise_time_conflict");
      await p.locator("#back").click();
      await rendered();
      const narrowed=await pick("option1");
      assert.equal(narrowed.trace.remaining.length,2);
      await showTrace();
      assert.equal(await p.locator("#trace-reading option").count(),2);
      assert.ok(await p.locator("#trace-difference").isVisible());
      const differences = [await p.locator("#trace-primary-code .trace-changed").allTextContents(),
        await p.locator("#trace-compare-code .trace-changed").allTextContents()].flat();
      assert.ok(differences.some(x=>x.includes("(apekṣā step1)")));
      await showLab();
      const chosen=await pick("option2");
      assert.match(chosen.selectedNative,/\(apekṣā step1\)/);
      const reviewed=await review();
      assert.equal(reviewed.review.state,"ready");
      assert.deepEqual(reviewed.review.steps.at(-1).needs,["step1"]);
      assert.equal(reviewed.details.authority_inferred,false);
      assert.deepEqual(reviewed.details.executable_candidates,[]);
      await p.locator("#source").fill("Have Rama review noteB whenever it feels ready.");
      assert.equal(await machine.textContent(),"");
      const unsupported=await checkText();
      assert.equal(unsupported.status,"unsupported");
      await showTrace();
      assert.match(await p.locator("#trace-witnesses").innerText(),/whenever it feels ready/);
      assert.equal(await p.locator("#trace-primary").isVisible(),false);
      await showLab();
      await p.locator("#source").fill("Have Sita read noteA at 2026-12-07T17:26:00Z.");
      const fresh=await checkText();
      assert.match(fresh.selectedNative,/17:26:00Z/);
      const ready=await review();
      assert.equal(ready.review.state,"ready");
      assert.equal(ready.review.steps[0].object,"noteA");
      const dateOnly = "Have Sita read noteA on 2026-12-07 before 2026-12-08T00:00:00Z.";
      await p.locator("#source").fill(dateOnly);
      const missingClock=await checkText();
      assert.equal(missingClock.status,"clarify_date");
      assert.equal(missingClock.dateClarification.date,"2026-12-07");
      assert.equal(missingClock.selectedNative,undefined);
      assert.deepEqual(missingClock.trace.remaining,[]);
      assert.deepEqual(missingClock.details.executable_candidates,[]);
      assert.equal(await p.locator("#confirm").isVisible(),false);
      await showTrace();
      assert.match(await p.locator("#trace-witnesses").innerText(),/on 2026-12-07/);
      assert.equal(await p.locator("#trace-primary").isVisible(),false);
      await showLab();
      await p.getByRole("button",{name:"Any time that day"}).click();
      assert.match(await p.locator(".date-notice").innerText(),/no plan was generated/);
      assert.equal(await p.locator("#source").inputValue(),dateOnly);
      await p.getByLabel("Local time",{exact:true}).fill("09:30");
      await p.getByLabel("Time zone or UTC offset").fill("America/Vancouver");
      await p.getByRole("button",{name:"Use this time and recheck"}).click();
      await rendered();
      assert.equal((await result()).status,"confirm_interpretation");
      assert.equal(await p.locator("#source").inputValue(), "Have Sita read noteA at 2026-12-07T09:30:00 in America/Vancouver before 2026-12-08T00:00:00Z.");
      const local=await review();
      assert.equal(local.review.state,"ready");
      assert.equal(new Date(local.review.steps[0].at*1000).toISOString(),"2026-12-07T16:30:00.000Z"); // Pinned tzdata 2026.6: Vancouver UTC-07.
      await p.locator("#source").fill("Have Sita read noteA at 2026-02-30.");
      const invalid=await checkText();
      assert.equal(invalid.dateClarification.kind,"invalid_date");
      assert.equal(await p.getByLabel("Local time",{exact:true}).count(),0);
      await p.locator("#source").fill("Have Sita read noteA at 2026-12-07. Then have Rama read noteB on 2026-12-08.");
      assert.equal((await checkText()).dateClarification.date,"2026-12-07");
      await p.getByLabel("Local time",{exact:true}).fill("08:00");
      await p.getByLabel("Time zone or UTC offset").fill("UTC");
      await p.getByRole("button",{name:"Use this time and recheck"}).click();
      await rendered();
      assert.equal((await result()).dateClarification.date,"2026-12-08");
      assert.match(await p.locator("#source").inputValue(),/08:00:00Z.*on 2026-12-08/);
      await p.locator("#source").fill("Have Sita read noteA at 2026-12-07T17:30:00Z before 2026-12-08.");
      assert.equal((await checkText()).dateClarification,undefined);
      await select("undefined-object");
      await checkText();
      assert.equal((await review()).review.state,"not_ready");
      await p.locator("#source").fill("Have sita read noteb");
      const lowercase=await checkText();
      assert.equal(lowercase.status,"clarify_schedule");
      assert.equal(lowercase.dateClarification.object_id_hint,"noteB");
      assert.equal(lowercase.dateClarification.actor_id_hint,"Sita");
      assert.equal(lowercase.dateClarification.frame.object,"noteb");
      await select("no-schedule");
      const unscheduled=await checkText();
      assert.deepEqual(unscheduled.dateClarification.frame,
        {actor:"Sita",verb:"read",object:"noteB",recipient:null});
      assert.equal(unscheduled.selectedNative,undefined);
      assert.deepEqual(unscheduled.trace.remaining,[]);
      assert.deepEqual(unscheduled.details.executable_candidates,[]);
      assert.equal(await p.locator("#confirm").isVisible(),false);
      await p.getByRole("button",{name:"Leave unscheduled",exact:true}).click();
      assert.match(await p.getByText(/no timed plan was generated/).innerText(),/left unscheduled/);
      assert.equal(await p.locator("#source").inputValue(),"Have Sita read noteB.");
      await p.getByRole("button",{name:"Use fictional now and recheck",exact:true}).click();
      await rendered();
      assert.equal((await result()).status,"confirm_interpretation");
      const clockChoice=await review();
      assert.equal(clockChoice.review.state,"ready");
      assert.equal(new Date(clockChoice.review.steps[0].at*1000).toISOString(),"2026-12-07T16:00:00.000Z");
      await p.locator("#source").fill("Have Sita share noteB with Rama before 2026-12-07T18:00:00Z.");
      assert.equal((await checkText()).status,"clarify_schedule");
      await p.getByLabel("Calendar date",{exact:true}).fill("2026-12-07");
      await p.getByLabel("Local time",{exact:true}).fill("17:15");
      await p.getByLabel("Time zone or UTC offset").fill("UTC");
      await p.getByRole("button",{name:"Use this time and recheck",exact:true}).click();
      await rendered();
      assert.equal(await p.locator("#source").inputValue(),
        "Have Sita share noteB with Rama at 2026-12-07T17:15:00Z before 2026-12-07T18:00:00Z.");
      assert.equal((await result()).status,"confirm_interpretation");
      await p.locator("#source").fill("Have Sita read noteB at dusk.");
      assert.equal((await checkText()).dateClarification,undefined);
      await p.locator("#source").fill("has Sita read noteb");
      await p.getByLabel("What should SCL do?").selectOption("answer");
      const past=await checkText();
      assert.equal(past.status,"status_query");
      assert.equal(past.readStatus.registered.object,"noteB");
      assert.equal(past.readStatus.evidence,"no_verified_read_receipt");
      assert.match(await p.locator("#summary").innerText(),/If you mean.*no verified record/);
      assert.match(await p.locator("#pilot-outcome").innerText(),/Your prediction matched/);
      assert.deepEqual(past.details.executable_candidates,[]);
      assert.equal(past.selectedNative,undefined);
      assert.equal(await p.locator("#confirm").isVisible(),false);
      assert.equal(await p.getByLabel("Calendar date",{exact:true}).count(),0);
      await showTrace();
      assert.match(await p.locator("#trace-witnesses").innerText(),/past read, not a workflow command/);
      assert.equal(await p.locator("#trace-primary").isVisible(),false);
      await showLab();
      await p.getByRole("button",{name:"Check using the registered IDs"}).click();
      await rendered();
      assert.match(await p.locator("#summary").innerText(),/^The fictional snapshot has no verified record.*did not happen/);
      await p.getByRole("button",{name:"I meant to request a new read"}).click();
      await rendered();
      assert.equal((await result()).status,"clarify_schedule");
      await p.locator("#source").fill("Did Rama read noteZ?");
      assert.deepEqual((await checkText()).readStatus.unknown,["object"]);
      assert.match(await p.locator("#summary").innerText(),/does not recognize/);
      await p.locator("#source").fill("Did Rama read noteB?");
      assert.match((await checkText()).readStatus.evidence,/no_verified_read_receipt/);
      await p.locator("#source").fill("Has Sita read noteB? Then have Sita read noteA at 2026-12-07T17:30:00Z.");
      assert.notEqual((await checkText()).status,"status_query");
      assert.equal((await result()).selectedNative,undefined);
      // Blind one-word variants plus deliberately unsupported controls.
      for (const [label, source, status, timingKind] of wordingCases) {
        await p.locator("#source").fill(source);
        const outcome=await checkText();
        assert.equal(outcome.status,status,label);
        if(timingKind) assert.equal(outcome.dateClarification.kind,timingKind,label);
        if(status!=="confirm_interpretation") assert.equal(outcome.selectedNative,undefined,label);
        assert.deepEqual(outcome.details.executable_candidates,[],label);
        if(status==="status_query") assert.equal(outcome.readStatus.evidence,"no_verified_read_receipt",label);
      }
      await p.locator("#source").fill("Could you have Sita read noteB?");
      assert.match((await checkText()).wordingSuggestion,/^Have Sita read noteB\.$/);
      await p.getByRole("button",{name:"Use suggested wording and recheck"}).click();
      await rendered(); assert.equal((await result()).status,"clarify_schedule");
      await p.locator("#source").fill("Have Sita read noteB at 17:30.");
      await checkText();
      assert.equal(await p.getByLabel("Local time",{exact:true}).inputValue(),"17:30");
      await p.getByLabel("Calendar date",{exact:true}).fill("2026-12-07");
      await p.getByLabel("Time zone or UTC offset").fill("UTC");
      await p.getByRole("button",{name:"Use this time and recheck",exact:true}).click();
      await rendered(); assert.match((await result()).selectedNative,/17:30:00Z/);
      await p.locator("#source").fill("Have Sita read noteB right now.");
      await checkText();
      await p.getByRole("button",{name:"Use fictional now and recheck",exact:true}).click();
      await rendered(); assert.match((await result()).selectedNative,/08:00:00-08:00/);
      await p.locator("#source").fill("Can Sita read noteB?");
      await checkText();
      assert.match(await p.locator("#summary").innerText(),/ability or permission/);
      // Capture only opt-in report data. The typed object ID must not leak.
      await p.locator("#source").fill("Have Sita read privateMarker at 2026-12-07.");
      await p.getByLabel("What should SCL do?").selectOption("ask");
      await checkText();
      assert.match(await p.locator("#pilot-outcome").innerText(),/Your prediction matched/);
      assert.equal(await p.locator("#pilot-report").isVisible(),false);
      await p.getByLabel("How did it do?").selectOption("wrong_question");
      await p.locator("#pilot-comment").fill("It should ask whether any time works.");
      let feedbackText=await p.locator("#pilot-preview").inputValue();
      assert.match(feedbackText,/feedback pilot 4/);
      assert.match(feedbackText,/Wrong or missing question/);
      assert.match(feedbackText,/It should ask whether any time works/);
      assert.doesNotMatch(feedbackText,/privateMarker|2026-12-07|Have Sita/);
      await p.getByText("Add a fictional or anonymized example (optional)",{exact:true}).click();
      await p.locator("#pilot-excerpt").fill("Have Sita read noteA on a fictional date.");
      feedbackText=await p.locator("#pilot-preview").inputValue();
      assert.match(feedbackText,/fictional date/);
      assert.doesNotMatch(feedbackText,/privateMarker/);
      assert.equal(await p.getByRole("link",{name:"Open public GitHub discussion"}).getAttribute("href"),
        "https://github.com/alankarkhara/Sanskrit-Computational-Language/discussions/4");
      if(width===1366) {
        await p.context().grantPermissions(["clipboard-read","clipboard-write"]);
        await p.getByRole("button",{name:"Copy report",exact:true}).click();
        await p.getByText("Report copied. Nothing posted.",{exact:true}).waitFor();
        assert.equal(await p.evaluate(()=>navigator.clipboard.readText()),feedbackText);
      }
      await p.getByRole("button",{name:"Edit and compare",exact:true}).click();
      assert.equal(await p.locator("#pilot-report").isVisible(),false);
      assert.equal(await p.locator("#pilot-excerpt").inputValue(),"");
      assert.equal(await p.locator("#pilot-edit-status").isVisible(),true);
      await p.locator("#source").fill("Have Sita read privateMarker at 2026-12-07T17:30:00Z.");
      await p.getByLabel("What should SCL do?").selectOption("review");
      await checkText();
      assert.match(await p.locator("#pilot-comparison").innerText(),
        /Before edit: Ask for clarification.*After edit: Offer an interpretation for review/);
      await p.getByLabel("How did it do?").selectOption("correct");
      assert.doesNotMatch(await p.locator("#pilot-preview").inputValue(),/privateMarker|fictional date/);
      assert.match(await p.locator("#pilot-preview").inputValue(),/Before the edit:/);
      assert.equal(await p.evaluate(()=>localStorage.length+sessionStorage.length),0);
      await select("date-only");
      await checkText();
      assert.equal(await p.locator("#pilot-comparison").isVisible(),false);
      await p.locator("#reset").click();
      assert.equal(await p.locator("#confirm").isVisible(),false);
      assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
      assert.deepEqual(issues,[]);
      await p.close();
      console.log(`PASS ${width}px: 15 fresh examples and ${wordingCases.length} wording variants, date-only clarification, read-status distinction, editable text, conflict/confirmation, unknown ID, source spans, native line differences, trace tabs, opt-in prediction/comparison/report, no external requests`);
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
