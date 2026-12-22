"""Explicit G3 review path, never an authorization or execution interface."""
import json,sys
from rc6.g2_backend import BackendUnavailable
from rc6.g3_clause import Grammar
def main():
    q=json.load(sys.stdin)
    if not isinstance(q,dict) or "source" not in q or set(q)-{"source","encoding","participants","antecedents","vocabulary"}:
        r=dict(status="unsupported",reason="closed_request_fields",authorized=False,executed=False)
    else:
        try:
            g=Grammar()
            if "vocabulary" in q:
                r=g.analyze_connected(q.pop("source"),q.pop("vocabulary"),**q)
            else:r=g.analyze(**q)
        except BackendUnavailable as ex:r=dict(status="backend_unavailable",reason=str(ex),authorized=False,executed=False)
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
