"""Signed synthetic example, including replay via the public CLI."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from core080.grounded089 import Ed25519PrivateKey,pubkey,sign
from core080.paragraph_rc4 import approval,execute,parse_paragraph,replay,review

ROOT=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    d=a.output.resolve();d.mkdir(parents=True,exist_ok=False)
    ex=ROOT/"rc4_examples"
    source=ex/"scope_and_time.scl";sp=ex/"snapshot.json";ap=ex/"answers.json"
    task=parse_paragraph(source.read_text());snap=json.loads(sp.read_text());answers=json.loads(ap.read_text())
    plan=review(task,snap,answers)
    if plan["state"]!="ready":raise ValueError("unexpected clarification")
    # Public, deterministic test keys only.
    k=lambda s:Ed25519PrivateKey.from_private_bytes(hashlib.sha256(("PUBLIC SCL RC4 DEMO "+s).encode()).digest())
    owners={x:pubkey(k(x)) for x in ("Rama","Sita")}
    authority=pubkey(k("Authority"))
    proofs=dict(policy=sign(k("Authority"),approval("policy",plan)),
                actors={x:sign(k(x),approval("actor",plan,x)) for x in owners})
    record=execute(task,snap,answers,proofs,owners,authority)
    if not replay(record,task,snap,answers,owners,authority):raise ValueError("replay failed")
    for name,obj in [("plan",plan),("record",record),("keys",dict(actors=owners,authority=authority)),("proofs",proofs)]:
        (d/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
    args=[sys.executable,str(ROOT/"paragraph_rc4_cli.py"),str(source),str(sp),"--answers",str(ap),
          "--keys",str(d/"keys.json"),"--replay",str(d/"record.json")]
    result=subprocess.run(args,capture_output=True,text=True,check=True)
    if json.loads(result.stdout)!={"verified":True}:raise ValueError("CLI replay failed")
    print(result.stdout)
if __name__=="__main__":main()
