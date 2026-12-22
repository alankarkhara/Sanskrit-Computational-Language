"""Offline review via python -m rc6.workflow_cli; no effect endpoints."""
import json
import sys

from rc6.review import Document
from rc6.workflow import Person
from rc6.workplace import analyze_workplace


def main():
    data = json.load(sys.stdin)
    people = [Person(**{**p, "aliases": tuple(p["aliases"])}) for p in data["people"]]
    documents = [Document(**{**d, "aliases": tuple(d["aliases"]),
                             "features": tuple(d.get("features", ()))})
                 for d in data["catalog"]]
    result = analyze_workplace({"source": data["source"], "language": "english", "context": {}},
                               documents, session=data["session"], snapshot=data["snapshot"],
                               people=people)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
