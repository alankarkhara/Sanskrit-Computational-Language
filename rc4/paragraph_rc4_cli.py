"""Native SCL paragraph front door. Review uses local files; execute has synthetic effects only."""
import argparse,json
from pathlib import Path
from core080.paragraph_rc4 import parse_paragraph,review,execute,replay

def strict_object(items):
    result={}
    for k,v in items:
        if k in result:raise ValueError("duplicate JSON key: "+k)
        result[k]=v
    return result

def read(path):
    return json.loads(Path(path).read_text(),object_pairs_hook=strict_object,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("non-finite JSON constant")))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source");p.add_argument("snapshot");p.add_argument("--answers")
    p.add_argument("--proofs");p.add_argument("--keys");p.add_argument("--replay")
    a=p.parse_args()
    try:
        task=read(a.source) if a.source.endswith(".json") else parse_paragraph(Path(a.source).read_text())
        snapshot=read(a.snapshot);answers=read(a.answers) if a.answers else {}
        if a.replay or a.proofs:
            if not a.keys:raise ValueError("trusted public keys are required")
            keys=read(a.keys)
            if a.replay:out={"verified":replay(read(a.replay),task,snapshot,answers,keys["actors"],keys["authority"])}
            else:out=execute(task,snapshot,answers,read(a.proofs),keys["actors"],keys["authority"])
        else:out=review(task,snapshot,answers)
    except (ValueError,TypeError,AttributeError,KeyError,IndexError,OverflowError) as err:
        p.exit(2,json.dumps({"state":"invalid","reason":str(err)},ensure_ascii=False)+"\n")
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 1 if out.get("verified") is False else 0
if __name__=="__main__":raise SystemExit(main())
