"""Execute the source-scoped forced Kāśikā regression gate.

The raw forced suite is always executed and retained. A raw failure can
be resolved in this distinct gate only using its versioned, source-linked
replacement obligations. This never changes raw fixture status, grants
normative certification, or authorizes release.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "cert68"))
from reconcile import parse

def read(path):
    return json.loads(Path(path).read_text())

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify_sources(root, m):
    for field in ("frozen_fixture_hashes", "reconciliation_source_hashes"):
        for rel, expected in m[field].items():
            path = (root / rel).resolve()
            if not path.is_relative_to(root) or sha(path) != expected:
                raise ValueError("pinned source changed: " + rel)
    for rel, spec in m["frozen_prefixes"].items():
        data = (root / rel).read_bytes()[:spec["bytes"]]
        if len(data) != spec["bytes"] or hashlib.sha256(data).hexdigest() != spec["sha256"]:
            raise ValueError("frozen fixture prefix changed: " + rel)

def check_probe_report(report, frozen, kind):
    """Require all non-superseded source checks; reject missing or extra IDs."""
    rows = report["rows"]
    by_id = {r["id"]: r for r in rows}
    expected = {r["id"]: r for r in frozen["rows"]}
    if len(rows) != len(by_id) or set(by_id) != set(expected):
        raise ValueError(kind + " probe inventory mismatch")
    for key, row in by_id.items():
        old = expected[key]
        if kind == "cert69":
            if old["pass"] is True:
                if row["pass"] is not True or row["paths"] != old["paths"]:
                    # exact paths may change legitimately, but require explicit review
                    raise ValueError("CERT69 exact path changed: " + key)
        elif kind == "cert70":
            if row["expected"] != old["expected"] or row["groups"] != old["groups"] or row["sources"] != old["sources"]:
                raise ValueError("CERT70 case changed: " + key)
            if old["state"] == "bounded_diagnostic_pass":
                if row["state"] != "bounded_diagnostic_pass" or row["discrepancies"]:
                    raise ValueError("CERT70 supported case regressed: " + key)
            # Held/discrepant historical cases are not passes. They are
            # tested via explicit contextual/profile alternatives in CERT71/72.
            for f in ("authorized", "executed", "independently_approved", "normative_authorized"):
                if row[f] is not False:
                    raise ValueError("CERT70 authority escalation")
        else:
            if row["expected"] != old["expected"] or row["passed"] is not True or row["actual"] != row["expected"]:
                raise ValueError(kind + " exact case failed or changed: " + key)
            for f in ("authorized", "executed", "independently_approved", "normative_authorized"):
                if row["report"][f] is not False:
                    raise ValueError(kind + " authority escalation")
    return by_id

def evaluate(m, register, citations, closure, enabled, forced, supported70, checks71, checks72):
    """Evaluate all declared obligation IDs, with no ignored or missing rows."""
    inventory = m["raw_suite_ids"]
    if len(inventory) != 2291 or len(set(inventory)) != len(inventory) or set(inventory) != set(enabled) or set(inventory) != set(forced):
        raise ValueError("raw suite inventory changed")
    if set(forced.values()) - {"ok", "FAILED"} or set(enabled.values()) - {"ok", "ignored"}:
        raise ValueError("skip in forced suite or failed enabled suite")
    if any(forced[id] != "ok" for id in inventory if enabled[id] == "ok"):
        raise ValueError("enabled pass contradicted")
    proposals = {r["id"]: r for r in register["rows"]}
    known = set(m["known_raw_failure_ids"])
    if len(proposals) != 47 or len(register["rows"]) != 47 or set(proposals) != known:
        raise ValueError("replacement inventory changed")
    source = {r["historical_id"]:r for r in citations["rows"]}
    resolved = {r["historical_id"]:r for r in closure["rows"]}
    if set(source) != known or len(source) != len(citations["rows"]) or set(resolved) != known or len(resolved) != len(closure["rows"]):
        raise ValueError("source or closure inventory changed")
    if closure["bounded_substantive"] != 47 or closure["independent_approvals"] or closure["historical_scores_adjusted"] or closure["universal_normative_inventory_certified"] or closure["release_authorized"]:
        raise ValueError("invalid bounded closure")
    failed = {i for i in inventory if forced[i] == "FAILED"}
    if failed - known:
        raise ValueError("new raw failure(s): " + ", ".join(sorted(failed - known)))
    rows=[]
    for i in inventory:
        if i not in known:
            if forced[i] != "ok": raise ValueError("unresolved direct test: "+i)
            rows.append({"id":i,"raw":"pass","gate":"direct_pass"})
            continue
        spec, cite, close = proposals[i], source[i], resolved[i]
        if spec["scope"] != "developer_diagnostic_only" or not cite["sources"] or close["independent_approval"] is not False or cite["independent_approval"] is not False:
            raise ValueError("invalid source scope: "+i)
        tests = spec["replacement_tests"]
        if not tests or len(set(tests)) != len(tests) or any(t in known or forced.get(t) != "ok" or enabled.get(t) != "ok" for t in tests):
            raise ValueError("replacement failed, ignored, or recursive: "+i)
        g = i.split("::",1)[1]
        g = g.removeprefix("sutra_").replace("_",".") if g.startswith("sutra_") else g
        evidence70 = sorted(k for k,v in supported70.items() if g in v["groups"])
        evidence71 = close.get("case_ids",[])
        evidence72 = close.get("cert72_cases",[])
        for label,ids,probe in (("CERT71",evidence71,checks71),("CERT72",evidence72,checks72)):
            if any(k not in probe or probe[k]["passed"] is not True
                   or probe[k]["actual"] != probe[k]["expected"] for k in ids):
                raise ValueError(label+" source probe missing or failed: "+i)
        if close["cert71"] == "bounded_contextual" and not evidence71:
            raise ValueError("missing contextual source probes: "+i)
        if close["cert72"] == "bounded_source_profile_adjudication" and not evidence72:
            raise ValueError("missing source-profile exact probes: "+i)
        rows.append({"id":i,"raw":"pass" if forced[i]=="ok" else "fail",
                     "gate":"source_scoped_pass", "native_replacements":tests,
                     "source_pages":[s["page"] for s in cite["sources"]],
                     "cert70_probes":evidence70,"cert71_probes":evidence71,
                     "cert72_probes":evidence72,"independent_approval":False})
    return {"schema":m["schema"],"source_scoped_gate_passed":len(rows),
            "source_scoped_gate_total":len(inventory),"raw_forced_passed":len(inventory)-len(failed),
            "raw_forced_failed":len(failed),"raw_forced_total":len(inventory),
            "direct_obligations":len(inventory)-len(known),"source_scoped_obligations":len(known),
            "unique_native_replacement_tests":len({t for p in proposals.values() for t in p["replacement_tests"]}),
            "independent_approvals":0,"historical_score_adjusted":False,
            "normative_certification":False,"release_authorized":False,"rows":rows}

def run(args):
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    m=read(HERE/"gate-manifest.json")
    verify_sources(ROOT,m)
    # Build with Cargo so this is fresh code, not just an old transcript.
    native=ROOT/"rc6-native"
    env=dict(os.environ,PYTHONPATH=str(ROOT),PYTHONDONTWRITEBYTECODE="1")
    def execute(cmd,name,cwd=ROOT,expected=(0,)):
        p=subprocess.run(cmd,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=420)
        (out/name).write_text(p.stdout)
        if p.returncode not in expected:
            raise RuntimeError(f"{name}: exit {p.returncode}; see transcript")
        return p.stdout
    cargo=["cargo"]
    opts=["--locked"]+(["--offline"] if args.offline else [])
    execute(cargo+["build"]+opts+["-p","scl-cert-runner","--bins"],"build.log",native)
    base=cargo+["test"]+opts+["-p","scl-cert-runner","--test","kashika","--","--test-threads=1"]
    enabled=parse(execute(base,"enabled.log",native))
    forced=parse(execute(base+["--include-ignored"],"forced.log",native,(0,101)))
    binary=str(native/"target/debug/scl-cert-runner")
    reports={}
    for n,script in ((69,"source_probes.py"),(70,"run_probes.py"),(71,"run_native.py"),(72,"run_native.py")):
        reports[n]=json.loads(execute([sys.executable,"-B",str(HERE.parent/f"cert{n}"/script),binary],f"cert{n}-probes.json"))
    # CERT69 source probe script asserts its seven targeted cases directly.
    if reports[69]["new_targeted_native_probes_passed"]!=7 or len(reports[69]["rows"])!=8 or sum(r["pass"] is True for r in reports[69]["rows"])!=7:
        raise ValueError("CERT69 probe inventory")
    # CERT70 historical held and discrepant cases are retained, not scored as passing.
    p70=check_probe_report(reports[70],read(HERE.parent/"cert70/probe-results.json"),"cert70")
    p70={k:v for k,v in p70.items() if v["state"]=="bounded_diagnostic_pass"}
    if len(p70)!=35: raise ValueError("CERT70 supported probe count changed")
    # Recompute prior closure from fresh exact reports, not from cached decisions.
    p71=execute([sys.executable,"-B",str(HERE.parent/"cert71/closure_ledger.py"),str(out/"cert71-probes.json")],"cert71-closure.json")
    if json.loads(p71)!=read(HERE.parent/"cert71/closure-result.json"):
        raise ValueError("CERT71 closure changed")
    p72=execute([sys.executable,"-B",str(HERE.parent/"cert72/closure_ledger.py"),str(out/"cert72-probes.json")],"cert72-closure.json")
    closure=json.loads(p72)
    if closure!=read(HERE.parent/"cert72/closure-result.json"):
        raise ValueError("CERT72 closure changed")
    checks71={r["id"]:r for r in reports[71]["rows"]}
    checks72={r["id"]:r for r in reports[72]["rows"]}
    # Verify the explicitly superseding source-group routes for all 11
    # CERT70 nonpass observations; do not count those old cases as passes.
    closures_by_group={}
    for row in closure["rows"]:
        g=row["historical_id"].split("::",1)[1]
        g=g.removeprefix("sutra_").replace("_",".") if g.startswith("sutra_") else g
        closures_by_group[g]=row
    for row in reports[70]["rows"]:
        if row["id"] not in p70:
            for g in row["groups"]:
                c=closures_by_group[g]
                if not (c.get("case_ids") or c.get("cert72_cases")):
                    raise ValueError("unresolved historic source probe: "+row["id"])
    result=evaluate(m,read(HERE.parent/"cert68/reconciliation-register.json"),
              read(HERE.parent/"cert69/adjudication-result.json"),closure,enabled,forced,p70,checks71,checks72)
    result["fresh_source_probes"]={"cert69":7,"cert70_supported":35,"cert70_historical_nonpass":11,"cert71":36,"cert72":21}
    result["bridge_sha256"]=sha(binary)
    result["transcript_sha256"]={p.name:sha(p) for p in out.iterdir() if p.is_file()}
    (out/"gate-result.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--offline",action="store_true")
    run(parser.parse_args())
