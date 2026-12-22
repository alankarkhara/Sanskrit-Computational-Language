"""Explicit G4 contextual review CLI. No execution interface."""
import json,sys
from rc6.g4_ground import analyze
from rc6.g2_backend import BackendUnavailable
def main():
    q=json.load(sys.stdin)
    if not isinstance(q,dict) or not {"source","catalog","session","snapshot"}<=set(q) or set(q)-{"source","catalog","session","snapshot","encoding","participants","antecedents","vocabulary"}:
        r=dict(status="unsupported",reason="closed_request_fields",authorized=False,executed=False,truth_verified=False)
    else:
        try:r=analyze(**q)
        except BackendUnavailable as e:r=dict(status="backend_unavailable",reason=str(e),authorized=False,executed=False,truth_verified=False)
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
