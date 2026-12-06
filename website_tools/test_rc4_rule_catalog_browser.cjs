"use strict";
// HTML/interaction regression for the website view, with an isolated local browser.
// Run `python -m http.server --bind 127.0.0.1 8765 --directory docs` first.
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright-core");
const origin = process.env.CATALOG_TEST_URL || "http://127.0.0.1:8765";
(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM || "/usr/bin/chromium",args:["--no-sandbox"]});
  try {
    for (const width of [390,1366]) {
      const page = await browser.newPage({viewport:{width,height:850}});
      const errors=[];
      page.on("pageerror", error => errors.push(error.message));
      await page.goto(origin+"/");
      await page.getByRole("navigation",{name:"On this page"}).getByRole("link",{name:"Rule Catalog"}).click();
      assert.match(page.url(),/\/rule-catalog\/$/);
      assert.equal(await page.locator("#panini tbody tr").count(),53);
      assert.equal(await page.locator("#rc4-predicates tbody tr").count(),29);
      assert.equal(await page.locator(".inventory tbody tr").count(),281);
      const find = page.getByRole("searchbox");
      await find.fill("required_status");
      assert.equal(await page.locator("#predicate-required_status").isVisible(),true);
      assert.equal(await page.locator("#predicate-fits_window").isVisible(),false);
      assert.ok((await page.locator("#catalog-status").innerText()).includes("match"));
      await find.fill("6.1.77");
      assert.ok(await page.locator("#panini tbody tr:visible").count());
      assert.ok(await page.locator("#inherited-grammar tbody tr:visible").count());
      await find.fill("pathati");
      assert.ok(await page.locator("#workflow-vocabulary tbody tr:visible").count());
      await find.fill("nonesuch-x123");
      assert.match(await page.locator("#catalog-status").innerText(),/^No matching/);
      assert.equal(await page.locator(".inventory tbody tr:visible").count(),0);
      await page.getByRole("button",{name:"Clear",exact:true}).click();
      assert.equal(await page.locator(".inventory tbody tr:visible").count(),281);
      await page.getByRole("link",{name:"Verified success",exact:true}).click();
      assert.match(page.url(),/#predicate-required_status$/);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth),true);
      await page.getByRole("link",{name:"Try the simulator",exact:true}).click();
      await page.getByRole("link",{name:"Rule Catalog",exact:true}).click();
      assert.match(page.url(),/\/rule-catalog\/$/);
      assert.deepEqual(errors,[]);
      await page.close();
      console.log(`PASS: source counts, search/reset, examples, links and layout at ${width}px`);
    }
    const fallback = await browser.newContext({javaScriptEnabled:false});
    const page = await fallback.newPage();
    await page.goto(origin+"/rule-catalog/");
    assert.equal(await page.locator(".inventory tbody tr:visible").count(),281);
    console.log("PASS: all tables remain readable without JavaScript");
  } finally {
    await browser.close();
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
