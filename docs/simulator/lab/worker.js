"use strict";
// Strictly data-only interface to the pinned, same-origin Python runtime.
const base = new URL("./vendor/pyodide/", self.location.href);
let loading;
async function boot() {
  importScripts(new URL("pyodide.js", base).href);
  const py = await loadPyodide({indexURL: base.href});
  await py.loadPackage("cryptography");
  const response = await fetch(new URL("engine-v6.zip", self.location.href), {credentials:"omit"});
  if (!response.ok) throw Error("Could not load the pinned RC4 engine.");
  py.unpackArchive(new Uint8Array(await response.arrayBuffer()), "zip", {extractDir:"/rc4web"});
  py.runPython("import sys\nsys.path.insert(0, '/rc4web')\nfrom scl_lab_bridge import analyze as _analyze");
  return py;
}

self.onmessage = async ({data}) => {
  const id = data?.id;
  if (!Number.isSafeInteger(id)) return;
  try {
    if (typeof data.source !== "string" || !data.source.trim() || data.source.length > 4096)
      throw Error("Enter between 1 and 4,096 characters of English workflow text.");
    if (!loading) loading = boot();
    const py = await loading;
    // Deliberately do not concatenate user-provided content into executable code.
    py.globals.set("_scl_input", JSON.stringify({source:data.source,answers:data.answers ?? [],
      confirmDigest:data.confirmDigest ?? null}));
    const raw = py.runPython("try:\n    _scl_result = _analyze(_scl_input)\nfinally:\n    del _scl_input\n_scl_result");
    py.globals.delete("_scl_result");
    self.postMessage({id, result:JSON.parse(raw)});
  } catch (error) {
    // Preserve a concise engine rejection while avoiding input dumps and stack traces.
    const lines=String(error.message || error).trim().split("\n");
    const message=lines.at(-1)?.replace(/^ValueError:\s*/,"");
    self.postMessage({id,error:message?.slice(0,320) || "The local engine did not return a result. Reload and try again."});
  }
};
