"""Offline C2 structured case, morphological generation, or Sanskrit bridge."""
import json,sys
from rc6.clause import Entity
from rc6.panini_case import license_cases, generate_nominals
from rc6.sanskrit_clause import analyze_sanskrit

def main():
    p=json.load(sys.stdin)
    mode=p["mode"]
    if mode=="case":out=license_cases(p["premises"])
    elif mode=="generate":out=generate_nominals(p["lemma"],p["number"],p["premises"])
    elif mode=="sanskrit":
        es=[Entity(e["key"],e["kind"],tuple(e["aliases"]),e["provenance"]) for e in p["entities"]]
        out=analyze_sanskrit(p["source"],es,session=p["session"],snapshot=p["snapshot"])
    else: raise ValueError("unknown C2 mode")
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
