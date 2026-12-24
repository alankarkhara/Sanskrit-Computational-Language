"use strict";
// Local static runtime. An instruction is data, never evaluated as Python.
const vendor=new URL("../lab/vendor/pyodide/",self.location.href);
const sqlite="sqlite3-1.0.0-cp312-cp312-pyodide_2024_0_wasm32.whl";
let ready;
async function boot() {
  importScripts(new URL("pyodide.js",vendor).href);
  const py=await loadPyodide({indexURL:vendor.href});
  await py.loadPackage(["cryptography",new URL("../rc5/"+sqlite,self.location.href).href]);
  const response=await fetch(new URL("engine-rc6.zip",self.location.href),{credentials:"omit"});
  if(!response.ok) throw Error("Browser engine could not be downloaded.");
  py.unpackArchive(new Uint8Array(await response.arrayBuffer()),"zip",{extractDir:"/rc6web"});
  py.runPython("import sys, zoneinfo\nsys.path.insert(0, '/rc6web')\nzoneinfo.reset_tzpath(())\nfrom rc6_lab_bridge import dispatch as _review");
  return py;
}
self.onmessage=async ({data})=>{
  const id=data?.id;
  if(!Number.isSafeInteger(id)) return;
  let py;
  try { py=await (ready ??= boot()); }
  catch(error) {
    console.error("RC6 runtime startup failed:",error);
    self.postMessage({id,error:"The pinned RC6 engine could not load. Reload and try again."}); return;
  }
  try {
    py.globals.set("_input",JSON.stringify(data));
    const raw=py.runPython("try:\n    _output = _review(_input)\nfinally:\n    del _input\n_output");
    py.globals.delete("_output");
    self.postMessage({id,result:JSON.parse(raw)});
  } catch(error) {
    const last=String(error.message ?? error).trim().split("\n").at(-1);
    const reason=last?.startsWith("ValueError: ") ? last.slice(12,300) : "The tagged engine did not return a review.";
    self.postMessage({id,error:reason});
  }
};
