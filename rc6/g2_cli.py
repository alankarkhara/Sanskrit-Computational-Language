"""Optional G2 CLI: pinned backend generation, bounded inverse and registry lookup."""
import json,sys
from rc6.g1_registry import build,root_inventory,canonical_id
from rc6.g2_backend import Deriver,BackendUnavailable
def main():
    q=json.load(sys.stdin);mode=q.pop("command")
    if mode=="rule":
        key=canonical_id(q["id"])
        result=next((r for r in build() if r["canonical_id"]==key),None)
    elif mode=="root":
        result=next((r for r in root_inventory() if r["code"]==q["code"]),None)
    else:
        try:
            d=Deriver()
            if mode=="derive":result=d.derive(q)
            elif mode=="inverse":result=d.inverse_finite(**q)
            else:raise ValueError("unknown command")
        except BackendUnavailable as e:result=dict(status="backend_unavailable",reason=str(e),variants=[])
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
