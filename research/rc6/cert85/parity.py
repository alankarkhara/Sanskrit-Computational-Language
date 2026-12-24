"""Compare fresh native historical profile variants with retained Python contracts.
Public cases are productive probes, never corpus-driven. Optional private audit
input replays all previously generated requests without copying original rows.
"""
import argparse,json,subprocess,sys
from dataclasses import asdict
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from rc6.vedic_inflection82 import Request,generate_nonfinite
from rc6.vedic_inflection83 import generate_prefixed
from build_profiles import build

def request(frame):
    return {"mode":"historical_inflection","chandasi":True,"frame":frame}

def expected(frame):
    if frame["kind"]=="nonfinite":
        return generate_nonfinite(frame["stem"],frame["construction"])
    q=Request(**{k:v for k,v in frame.items() if k not in ("kind","prefix")})
    return generate_prefixed(q,frame.get("prefix"))

def native_variants(report):
    trace=report.get("prefix_trace")
    return [dict(v,prefix_trace=trace,historical_hypothesis=True,independently_adjudicated=False) for v in report["variants"]]

def public_cases():
    for profile,(stem,kind),p,n,voice,terminal in product(
        build(),[("paca","thematic"),("vid","athematic"),("gA","root_vowel"),("BU","athematic"),("ho","athematic"),("Sro","athematic"),("go","athematic")],
        (1,2,3),(1,2,3),("active","middle"),("both","s","visarga")):
        q=asdict(Request(stem,kind,p,n,voice,profile,terminal))
        frame=dict(q,kind="finite",prefix=None)
        try:out=native_variants(expected(frame));status="derived" if out else "no_derivation_returned"
        except ValueError:out=[];status="unsupported_request"
        yield request(frame),status,out
    for prefix,stem in product(("anu","A","aBi","sam","ud"),("pac","nam","iD","vid")):
        for p,n,voice in ((3,1,"active"),(2,2,"active"),(3,3,"middle")):
            f=dict(asdict(Request(stem,"athematic",p,n,voice)),kind="finite",prefix=prefix)
            out=native_variants(expected(f));yield request(f),"derived",out
    for construction in ("infinitive_ase","active_participle_at","infinitive_am"):
        f={"kind":"nonfinite","stem":"pac","construction":construction}
        yield request(f),"derived",native_variants(expected(f))
    base=dict(asdict(Request("paca","thematic",3,1,"active")),kind="finite",prefix=None)
    for bad in (dict(base,stem="pāc"),dict(base,stem=""),dict(base,stem="a"*65),
                dict(base,person=True),dict(base,number=4),dict(base,voice="unknown"),
                dict(base,terminal_s="auto"),dict(base,prefix="pra"),dict(base,prefix=""),
                dict(base,expected_surface="pacAti"),dict(base,authorized=True),
                dict(base,stem_kind="unknown"),dict(base,profile="unknown"),
                {"kind":"nonfinite","stem":"pac","construction":"unknown"},
                {"kind":"nonfinite","stem":"pac","construction":"infinitive_am","person":3},
                {"kind":"unknown","stem":"pac"}):
        yield request(bad),"unsupported_request",[]
    for q in (dict(request(base),chandasi=False),dict(request(base),svaras=True),
              dict(request(base),expression="(tiN fake)"),dict(request(base),words=["pac"]),
              dict(request(base),scl_context="anything"),dict(request(base),frame=None)):
        yield q,"unsupported_request",[]

def private_cases(paths):
    retained=0;existing_nominal=0
    for path in paths:
        for row in Path(path).read_text().splitlines():
            for r in json.loads(row)["requests"]:
                if r["lane"]=="competing_native_nominal":
                    existing_nominal+=1
                    continue
                f=dict(r["request"])
                f["kind"]="nonfinite" if "construction" in f else "finite"
                if f["kind"]=="finite":f["prefix"]=r.get("prefix")
                old=r["report"]
                fresh=expected(f)
                if native_variants(old)!=native_variants(fresh):raise ValueError("frozen Python profile drift")
                out=native_variants(old)
                retained+=1
                yield request(f), "derived" if out else "no_derivation_returned",out
    if paths and not retained:raise ValueError("no audited historical requests supplied")

def verify(binary,cases):
    inputs="".join(json.dumps(q)+"\n" for q,_,_ in cases)
    run=subprocess.run([str(Path(binary).resolve()),"--jsonl"],input=inputs,text=True,capture_output=True,check=True,timeout=120)
    lines=run.stdout.splitlines()
    if len(lines)!=len(cases):raise ValueError("native response count mismatch")
    for i,(line,(_,status,variants)) in enumerate(zip(lines,cases)):
        result=json.loads(line)
        if result.get("authorized") is not False or result.get("executed") is not False:
            raise ValueError(f"authority escalation at {i}")
        if result.get("schema")!="scl.rc6.native-derivation/1":raise ValueError("wrong native schema")
        report=result["report"]
        if report["status"]!=status or report["variants"]!=variants:
            raise ValueError(f"native parity mismatch at {i}: expected {status} {variants!r}; got {report!r}")
    return len(cases)

def main():
    p=argparse.ArgumentParser();p.add_argument("--binary");p.add_argument("--private-audit",action="append",default=[]);p.add_argument("--plan",action="store_true")
    a=p.parse_args()
    pub=list(public_cases());priv=list(private_cases(a.private_audit));cases=pub+priv
    result={"public_cases":len(pub),"private_frozen_requests":len(priv),
            "public_derived":sum(s=="derived" for _,s,_ in pub),"public_empty":sum(s=="no_derivation_returned" for _,s,_ in pub),
            "public_rejected":sum(s=="unsupported_request" for _,s,_ in pub),
            "native_verified":False,"authorization":False,"strict_corpus_score_promoted":False}
    if not a.plan:
        if not a.binary:raise ValueError("fresh compiled native runner required")
        result["native_passed"]=verify(a.binary,cases);result["native_verified"]=True
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
