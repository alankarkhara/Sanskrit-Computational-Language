"""Offline RC6-C3 morphological and clause review entrypoint."""
import json,sys
from rc6.morphology_c3 import generate_nominal,nominal_analyses,verb_inventory,verb_analyses,derive_present
from rc6.clause_c3 import analyze_sanskrit,analyze_english
from rc6.clause import Entity

def main():
    p=json.load(sys.stdin)
    mode=p["mode"]
    if mode=="nominal_generate":out=generate_nominal(p["lemma"],p["case"],p["number"],p.get("declarations"))
    elif mode=="nominal_analyze":out=nominal_analyses(p["surface"],p.get("declarations"))
    elif mode=="verb_analyze":out=verb_analyses(p["surface"],p.get("declarations"))
    elif mode=="verb_inventory":out=list(verb_inventory(p.get("declarations")))
    elif mode=="derive_present":out=derive_present(p["root"],lakara=p["lakara"],voice=p["voice"],person=p["person"],number=p["number"])
    elif mode in ("sanskrit","english"):
        es=[Entity(x["key"],x["kind"],tuple(x["aliases"]),x["provenance"]) for x in p["entities"]]
        out=analyze_sanskrit(p["source"],es,session=p["session"],snapshot=p["snapshot"],participants=p.get("participants")) if mode=="sanskrit" else analyze_english(p["source"],es,session=p["session"],snapshot=p["snapshot"])
    else:raise ValueError("unknown C3 mode")
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
