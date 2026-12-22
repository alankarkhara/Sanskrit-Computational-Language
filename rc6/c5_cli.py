import json,sys
from rc6.clause import Entity
from rc6.clause_c5 import analyze_tree,analyze_english,analyze_sanskrit
from rc6.panini_c5 import license_special
def main():
    q=json.load(sys.stdin);mode=q.pop("mode")
    if mode=="case":result=license_special(**q)
    else:
        q["entities"]=[Entity(e["key"],e["kind"],tuple(e["aliases"]),e["provenance"]) for e in q["entities"]]
        result={"tree":analyze_tree,"english":analyze_english,"sanskrit":analyze_sanskrit}[mode](**q)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
