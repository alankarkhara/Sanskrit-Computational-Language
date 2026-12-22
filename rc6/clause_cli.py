"""Offline JSON entrypoint, without receipts or execution."""
import json
import sys
from rc6.clause import Entity, analyze_frame, analyze_english, analyze_scl

def main():
    payload=json.load(sys.stdin)
    entities=[Entity(x["key"],x["kind"],tuple(x["aliases"]),x["provenance"]) for x in payload["entities"]]
    method=(analyze_scl if payload["clause"].startswith("SCL-C1 ") else analyze_english) if isinstance(payload["clause"],str) else analyze_frame
    print(json.dumps(method(payload["clause"],entities,session=payload["session"],snapshot=payload["snapshot"]),ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
