"""Acceptance gate for stable speech roles under meaning-preserving edits."""
import argparse
import json

from core080.clause_interpretation_rc4 import interpret,verify_report


def cases():
    for speaker,recipient in (("Anika","Omar"),("Ren","Sofia")):
        layouts=(
            ("post_subject",lambda x:f'"I noticed you!" {speaker} said to {recipient}{x}.'),
            ("post_inverted",lambda x:f'"I noticed you!" said {speaker} to {recipient}{x}.'),
            ("pre_subject",lambda x:f'{speaker} said to {recipient}{x}: "I noticed you!"'),
        )
        for layout,render in layouts:
            for variant,text in (
                    ("plain",""), ("manner"," softly"), ("supplement",", never lifting her voice"),
                    ("line_break",",\n looking away")):
                yield (f"{speaker}_{layout}_{variant}",render(text),speaker,recipient)
    for kind,text,speaker,recipient in (
            ("pronoun_complement",'"I noticed you!" she said to Omar, never looking away.',None,"Omar"),
            ("indirect_object",'"I noticed you!" Anika told Omar, speaking softly.',"Anika","Omar"),
            ("change_recipient",'"I noticed you!" Anika said to Lena, never looking away.',"Anika","Lena"),
            ("outer_comma",'"I noticed you", Anika said to Omar, never looking away.',"Anika","Omar"),
            ("topic_not_recipient",'"I noticed you!" Anika said about Sofia.',"Anika",None),
            ("possessive_not_person",'"I noticed you!" Anika said to Omar’s sister.',"Anika",None),
            ("coordinated_unresolved",'"I noticed you!" Anika said to Omar and Sofia.',"Anika",None),
            ("across_paragraph",'"I noticed you!"\n\nAnika said to Omar, never looking away.',None,None),
            ("conflicting_vocative",'"Sofia, I noticed you!" Anika said to Omar, turning away.',"Anika",None),
            ("inside_quoted_literal",''''The phrase "I noticed you, Omar" is an example.''',None,None),
            ("incomplete_quote",'''Anika said to Omar, "I noticed you''',None,None),
            ("negative_report",'"I noticed you!" Anika did not say to Omar.',None,None),
            ("subordinate_report",'"I noticed you!" If Anika said to Omar, nothing followed.',None,None),
    ):
        yield kind,text,speaker,recipient


def vocative_cases():
    yield ("affectionate_prefix", 'Ren said: "My dear Omar, you were right!"', "Ren", "Omar")
    yield ("polite_suffix", 'Ren said: "Could you step inside, Mr. Perez, please?"', "Ren", "Mr. Perez")
    yield ("conflicting_polite_suffix", '"Could you step inside, Mr. Perez, please?" Ren said to Omar.', "Ren", None)


def score():
    results=[]
    for key,source,speaker,to in (*cases(), *vocative_cases()):
        r=interpret(source)
        assert verify_report(r) and not r["executable_candidates"]
        assert not r["scene_turn_review"]["executable_candidates"]
        t=next(iter(r["scene_turn_review"]["items"]),None)
        actual=[((t.get(k) or {}).get("label") or {}).get("text") if t else None for k in ("speaker","addressee")]
        results.append(dict(id=key,expected=[speaker,to],observed=actual,passed=actual==[speaker,to]))
    return {"total":len(results),"passed":sum(x["passed"] for x in results),"results":results}


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--measure-only",action="store_true")
    opts=a.parse_args()
    s=score()
    print(json.dumps(s,indent=2))
    return int(s["passed"]!=s["total"] and not opts.measure_only)


if __name__=="__main__":
    raise SystemExit(main())
