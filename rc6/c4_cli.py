"""JSON stdin review of a connected clause, compound, or segmentation."""
import json,sys
from rc6.sandhi_c4 import analyze as split
from rc6.clause_c4 import analyze,compound_report
from rc6.clause import Entity
def main():
    q=json.load(sys.stdin)
    mode=q.pop("mode")
    if mode=="segmentation":out=split(**q)
    elif mode=="compound":out=compound_report(**q)
    elif mode=="clause":
        q["entities"]=[Entity(e["key"],e["kind"],tuple(e["aliases"]),e["provenance"]) for e in q["entities"]]
        out=analyze(**q)
    else:raise ValueError("unknown C4 mode")
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
