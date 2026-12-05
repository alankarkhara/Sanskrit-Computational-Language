"""Run the reproducible RC3 verification gate from an extracted release."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent

def verify(out):
    out.mkdir(parents=True,exist_ok=False)
    manifest=(ROOT/"RC3_SHA256").read_text().splitlines()
    for line in manifest:
        digest,name=line.split("  ",1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("checksum mismatch: "+name)
    commands=[
        ("regression",["-W","error::ResourceWarning","-m","unittest","discover","-s","tests","-q"]),
        ("inherited",["validation_rc3/inherited.py"]),
        ("native",["validation_rc3/reproduce.py",str(out/"native")]),
        ("sequence",["validate_workflow.py",str(out/"workflows")]),
        ("saved_sequence",["replay_workflow_records.py"]),
        ("verbs",["validate_verbs.py","--save",str(out/"verbs.json")]),
        ("saved_verbs",["validate_verbs.py","--replay","verb_evidence.json"]),
        ("objects",["validate_objects.py","--save",str(out/"objects.json")]),
        ("saved_objects",["validate_objects.py","--replay","typed_examples/evidence.json"]),
        ("language",["core080_cli.py","language/rc3_rules.scl","--verify","release_evidence/rule_certificate.json"])]
    for name,args in commands:
        print("Running "+name,flush=True)
        with (out/(name+".log")).open("w") as log:
            proc=subprocess.run([sys.executable,*args],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        if proc.returncode:
            raise SystemExit((out/(name+".log")).read_text())
    result=dict(python=platform.python_version(),hashes=len(manifest),passed=[n for n,_ in commands])
    (out/"summary.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result),flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,help="new results directory outside the release tree")
    args=parser.parse_args()
    if args.output:
        output=args.output.resolve()
        if output.is_relative_to(ROOT):
            parser.error("choose an output directory outside the release tree")
        verify(output)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            verify(Path(tmp)/"verification")
