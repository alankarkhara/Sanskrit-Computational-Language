"""Offline JSON review entry point. Does not accept confirmation receipts."""
import json
import sys

from rc6.review import Document, review

packet = json.load(sys.stdin)
catalog = [Document(**{**d, "aliases": tuple(d["aliases"]), "features": tuple(d.get("features", ()))})
           for d in packet["catalog"]]
json.dump(review(packet["source"], catalog, session=packet["session"], snapshot=packet["snapshot"]),
          sys.stdout, ensure_ascii=False, indent=2)
print()
