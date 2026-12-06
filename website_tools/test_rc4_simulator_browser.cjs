/* Test the built static site in an isolated Chromium instance. No account sessions.
   Run with PLAYWRIGHT_MODULE=/path/to/playwright-core; override CHROMIUM if needed. */
"use strict";
const assert = require("node:assert/strict");
const http = require("node:http");
const { readFile } = require("node:fs/promises");
const { resolve, extname, sep } = require("node:path");
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "playwright-core");
const docs = resolve(__dirname, "../docs");
const ct = {".html":"text/html", ".css":"text/css", ".js":"text/javascript",
            ".jpg":"image/jpeg", ".svg":"image/svg+xml", ".png":"image/png"};
const server = http.createServer(async (req, res) => {
  try {
    const p = new URL(req.url, "http://localhost").pathname;
    const target = resolve(docs, "." + p + (p.endsWith("/") ? "index.html" : ""));
    if (!target.startsWith(docs + sep)) throw Error();
    const value = await readFile(target);
    res.writeHead(200, {"Content-Type": (ct[extname(target)] || "application/octet-stream")});
    res.end(value);
  } catch {
    res.writeHead(404); res.end();
  }
});
const wait = (page, text) => page.getByText(text, {exact:true}).first().waitFor();
(async () => {
  await new Promise(r => server.listen(0, "127.0.0.1", r));
  let browser;
  try {
    const url = "http://127.0.0.1:" + server.address().port;
    browser = await chromium.launch({executablePath:process.env.CHROMIUM || "/usr/bin/chromium", args:["--no-sandbox"]});
    for (const width of [390, 1366]) {
      const page = await browser.newPage({viewport:{width,height:900}});
      const issues = [];
      const external = [];
      page.on("pageerror", error => issues.push(String(error)));
      page.on("response", response => {if (response.status() >= 400 && !response.url().endsWith("favicon.ico")) issues.push(response.url());});
      await page.route("**/*", route => {
        if (route.request().url().startsWith(url + "/")) return route.continue();
        external.push(route.request().url()); return route.abort();
      });
      await page.goto(url + "/");
      await page.getByRole("link", {name:"Try RC4 simulator", exact:true}).click();
      assert.match(page.url(), /\/simulator\/$/);
      const states = page.locator("#result");
      const pick = (v) => page.locator("#choices [data-value=" + JSON.stringify(v) + "]").click();
      const kind = async (k) => assert.equal(await states.getAttribute("data-kind"), k);
      await kind("clarify");
      await page.getByRole("heading", {name:/Step-by-step guide/i}).waitFor();
      assert.ok(await page.locator("#guide").count());
      assert.equal(await page.locator("#program").isVisible(),false);
      const track = async (id) => {
        const b = page.locator("[data-track=" + JSON.stringify(id) + "]");
        if (await b.count()) return b.click();
        const option=page.locator("select option[value=" + JSON.stringify(id) + "]");
        assert.equal(await option.count(),1);
        return page.locator("#track").selectOption(id);
      };
      const native = async () => {
        await page.locator("#evidence summary").click();
        return JSON.parse(await page.locator("#native").innerText());
      };
      for (const [id, left, right] of [["deadline","scheduled","success"],["identity","noteA","noteB"]]) {
        await track(id);
        await kind("clarify");
        await pick("all_steps");
        await kind("conflict");
        const conflict = await native();
        assert.equal(conflict.status, "revise_time_conflict");
        assert.equal(conflict.conflicts[0].cutoff, "2026-12-07T18:00:00Z");
        assert.equal(conflict.conflicts[0].at, "2026-12-07T18:15:00Z");
        assert.equal(await page.locator("#choices button").count(),0);
        await page.locator("#back").click();
        await kind("clarify");
        await pick("share_only");
        await kind("clarify");
        for (const value of [left,right]) {
          await pick(value);
          await kind("review");
          const data = await native();
          assert.equal(data.review_state, "ready");
          assert.match(data.native_scl_program, /^\(pariccheda english_workflow/);
          assert.equal(await page.locator("#program").isVisible(),true);
          await page.locator("#program summary").click();
          assert.match(await page.locator("#program-code").innerText(), /kartā/);
          if (value === "success") assert.match(data.native_scl_program, /\(apekṣā step1\)/);
          if (value === "scheduled") assert.doesNotMatch(data.native_scl_program, /\(apekṣā step1\)/);
          const step = data.steps.at(-1);
          assert.equal(step.at,1796667300);
          assert.equal(step.end,null);
          assert.equal(step.object,id === "identity" ? value : "noteB");
          assert.deepEqual(step.needs,value === "success" ? ["step1"] : []);
          assert.equal(await page.locator("#choices button").count(),0);
          await page.locator("#back").click();
          await kind("clarify");
        }
        await page.locator("#reset").click();
        await kind("clarify");
        assert.equal(await page.locator("#back").isDisabled(),true);
      }
      await page.locator("#choices button").first().focus();
      await page.keyboard.press("Enter");
      await kind("clarify");
      assert.equal(await page.locator("#result-title").evaluate(e => e === document.activeElement),true);
      const noOverflow=await page.evaluate(()=>document.documentElement.scrollWidth <= window.innerWidth);
      assert.ok(noOverflow,"page overflow at "+width);
      assert.deepEqual(external,[]);
      assert.deepEqual(issues,[]);
      console.log("PASS: 10 states, Back, Reset, keyboard, no overflow or external requests at " + width + " px");
      await page.close();
    }
  } finally {
    if (browser) await browser.close();
    server.close();
  }
})().catch(error => {console.error(error); process.exitCode=1;});
