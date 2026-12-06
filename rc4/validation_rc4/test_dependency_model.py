"""Run explicit contrasts against the pinned real parser (optional)."""
import json

from core080.clause_interpretation_rc4 import verify_report
from core080.english_dependency_review_rc4 import review

EXAMPLES=(
 ("Before Ava left, Dora grumbled to Liam, “I might see you later.”", ("Dora","Liam")),
 ("Dora did not grumble to Liam, “I might see you later.”", (None,None)),
 ("Dora and Lena grumbled to Liam, “I might see you later.”", (None,"Liam")),
 ("Dora grumbled to Liam, “I might see you later, Ana.”", ("Dora",None)),
 ("Dora grumbled to Liam, “I heard her say ‘I might see you later.’”", (None,None)),
 ('Dora grumbled, “I saw you.” Liam grumbled, “I will go.”', ("Dora",None)),
)

rows=[]
for index,(text,expected) in enumerate(EXAMPLES):
    r=review(text)
    assert verify_report(r["base"]) and not r["executable_candidates"]
    assert not r["dependency_review"]["executable_candidates"]
    items=r["dependency_review"]["items"]
    actual=tuple(((items[0]["roles"][k]["candidate"] or {}).get("label") or {}).get("text") if items else None
                 for k in ("speaker","addressee"))
    assert actual==expected,(index,expected,actual)
    rows.append(dict(id=index+1,passed=True))
print(json.dumps(rows,indent=2))
