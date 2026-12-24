const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const root=path.resolve(__dirname,".."),vendor=path.join(root,"docs/simulator/lab/vendor/pyodide");
const {loadPyodide}=require(path.join(vendor,"pyodide.js"));
(async()=>{
 const py=await loadPyodide({indexURL:vendor+"/"});
 await py.loadPackage(["cryptography",path.join(root,"docs/simulator/rc5/sqlite3-1.0.0-cp312-cp312-pyodide_2024_0_wasm32.whl")]);
 py.unpackArchive(new Uint8Array(fs.readFileSync(path.join(root,"docs/simulator/rc6/engine-rc6.zip"))),"zip",{extractDir:"/rc6web"});
 py.runPython("import sys, zoneinfo\nsys.path.insert(0, '/rc6web')\nzoneinfo.reset_tzpath(())\nfrom rc6_lab_bridge import dispatch as review");
 function run(x){py.globals.set("msg",JSON.stringify(x));return JSON.parse(py.runPython("review(msg)"));}
 let r=run({action:"check",source:"Nora, read the brief. Then Liam, review it.",snapshot:"contextual",zone:"America/Vancouver"});
 assert.equal(r.report.route,"rc6_contextual_review");assert.equal(r.replay_verified,true);
 let source="  Explain whether elegance implies scientific truth.\n";
 r=run({action:"check",source,snapshot:"free",zone:null});
 assert.equal(r.report.route,"ordinary_fallback");assert.equal(r.fallback.source,source);assert.equal(r.fallback.exact,true);
 r=run({action:"check",source:"Have Sita read noteB at 2027-01-02T10:00:00Z.",snapshot:"workflow",zone:null});
 assert.equal(r.report.route,"legacy_full_scl");assert.ok(r.legacy.question);
 let q=r.legacy.question;
 r=run({action:"answer",token:q.token,answer:q.options[0].answer});assert.ok(r.legacy.answers.length);
 r=run({action:"check",source:"rāmaḥ pustakam paṭhati",snapshot:"sanskrit",zone:null});
 assert.ok(r.report.atomic_clause.candidates.length);
 r=run({action:"check",source:"yadi rāmaḥ pustakam paṭhati tarhi sītā patram paṭhati.",snapshot:"sanskrit",zone:null});
 assert.equal(r.replay_verified,true);
 r=run({action:"check",source:"Have Student calculate Computation task: divide 7 and 5.",snapshot:"math",zone:null});
 assert.equal(r.report.route,"legacy_full_scl");assert.equal(r.report.executed,false);
 assert.equal(run({action:"taxonomy"}).total,172);
 console.log("RC6 WASM runtime: contextual review, exact fallback, inherited clarification, Sanskrit, math and taxonomy passed.");
})().catch(e=>{console.error(e);process.exitCode=1});
