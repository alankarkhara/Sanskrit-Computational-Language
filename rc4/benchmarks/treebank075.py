"""Strict CoNLL-U audit for SCL sentence parser; no fabricated reference sentences."""
from __future__ import annotations
import json
from pathlib import Path
from grammar.sentence import parse_sentence, SentenceError

class CorpusError(ValueError): pass

def load_conllu(path):
    text=Path(path).read_text(encoding="utf-8-sig")
    if not text.strip(): raise CorpusError("Empty external corpus")
    for block in text.strip().split("\n\n"):
        words=[]; metadata={}; gold=[]
        for raw in block.splitlines():
            line=raw.strip()
            if not line: continue
            if line.startswith("#"):
                if "=" in line: k,v=line[1:].split("=",1); metadata[k.strip()]=v.strip()
                continue
            parts=line.split("\t")
            if len(parts)!=10: raise CorpusError("Expected ten CoNLL-U fields")
            id_=parts[0]
            if "-" in id_ or "." in id_: continue
            if not id_.isdigit(): raise CorpusError("Bad token ID")
            words.append(parts[1]); gold.append((int(parts[6]) if parts[6].isdigit() else None,parts[7]))
        if words: yield {"id":metadata.get("sent_id","unknown"),"text":metadata.get("text"," ".join(words)),"tokens":words,"gold":gold}

def evaluate(path):
    total=eligible=analyzed=exact=correct_edges=gold_edges=pred_edges=0
    observations=[]
    for item in load_conllu(path):
        total+=1
        # The present SCL grammar requires verb-final whitespace tokens and a limited lexicon.
        candidate=" ".join(item["tokens"])
        try: result=parse_sentence(candidate)
        except (SentenceError,ValueError) as exc:
            observations.append({"id":item["id"],"status":"abstain","reason":str(exc)[:160]});continue
        eligible+=1; analyzed+=1
        analyses=result["payload"]["analyses"]
        if len(analyses)!=1:
            observations.append({"id":item["id"],"status":"ambiguous","analyses":len(analyses)});continue
        n=len(item["tokens"])
        predicted={(edge["head"]+1,edge["dependent"]+1,edge["role"]) for edge in analyses[0]["dependencies"]}
        # UD labels do not map bijectively onto Pāṇinian kāraka categories.
        # Report coverage only, never fabricate LAS/UAS by treating labels as equivalent.
        pred_edges+=len(predicted)
        observations.append({"id":item["id"],"status":"restricted-analysis","predicted_roles":len(predicted),"UD_comparable":False})
    return {"corpus":str(path),"sentences":total,"restricted_analyses":analyzed,
            "coverage":analyzed/total if total else 0,"UD_LAS":None,"UD_UAS":None,
            "reason":"No validated dependency label conversion or matching tokenization; explicit role mapping is required",
            "observations":observations}

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument("conllu");p.add_argument("--out");a=p.parse_args()
    result=evaluate(a.conllu);out=json.dumps(result,ensure_ascii=False,indent=2)
    if a.out:Path(a.out).write_text(out,encoding="utf8")
    else:print(out)
if __name__=="__main__": main()
