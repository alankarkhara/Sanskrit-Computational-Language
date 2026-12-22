"""Opt-in bridge from inherited controlled Sanskrit reading to C1.
Every candidate is retained as syntax evidence; unbridged alternatives block
a resolved semantic result. No Sanskrit sentence is treated as authorization.
"""
from grammar.clause_tam_rc4 import analyze_clause
from rc6.panini_case import license_cases
from rc6.clause import analyze_frame
from morphology.engine import nfc

ROLE_MAP={"kartā":"karta","karma":"karman","sampradāna":"sampradana","karaṇa":"karana",
          "apādāna":"apadana","adhikaraṇa":"adhikarana"}
SUPPORTED={"paṭhati":"read","preṣayati":"send"}

def analyze_sanskrit(source,entities,*,session,snapshot):
    out=dict(schema="scl.rc6.c2.sanskrit-bridge/1",source=source,status="unsupported",
             grammar=None,cases=[],clause=None,authorized=False,executed=False)
    try:
        grammar=analyze_clause(source,workflow_roles=True)
    except (ValueError,TypeError,KeyError,RecursionError):
        return dict(out,reason="outside_inherited_sanskrit_fragment")
    out["grammar"]=grammar
    # The grammar's candidate menu is itself the unresolved representation.
    # Do not filter it to the sole bridgeable alternative.
    if len(grammar["analyses"])!=1:
        return dict(out,status="grammar_ambiguous",reason="preserve_all_grammar_readings")
    a=grammar["analyses"][0]; v=a["finite_verb"]; b=a["bindings"]
    pred=v.get("predicate"); passive=v.get("voice")=="passive"
    expected={"kartā","karma","sampradāna"} if pred=="preṣayati" else {"kartā","karma"}
    if (pred not in SUPPORTED or v.get("force")!="statement" or v.get("lakāra")!="laṭ"
        or v.get("tense")!="present" or v.get("vacana")!="ekavacana" or v.get("puruṣa")!="prathama"
        or (passive and pred!="paṭhati") or (not passive and v.get("voice") not in (None,"active"))
        or set(b)!=expected or a.get("unexpressed_workflow_roles")
        or any(x.get("vacana")!="ekavacana" for x in b.values())):
        return dict(out,reason="outside_exact_bridge_scope")
    expressed_role="karma" if passive else "kartā"
    for role,binding in sorted(b.items()):
        p=dict(role=ROLE_MAP[role],expressed=role==expressed_role,
               motion_goal=False if role=="karma" else None,route=None,
               nominal_only=True if role==expressed_role else False)
        report=license_cases(p)
        out["cases"].append({"role":role,"surface":binding["surface"],"observed":binding["vibhakti"],"report":report})
        if binding["vibhakti"] not in report["cases"]:
            return dict(out,reason="case_rule_bridge_inconsistency")
    frame=dict(speech_act="assert",predicate=SUPPORTED[pred],roles={ROLE_MAP[r]:x["lemma"] for r,x in b.items()},
               polarity="positive",modality="actual",quantifiers=[],time=None,guard=None)
    # Voice/tense and original offsets remain in the grammar report; the C1
    # projection is not a full Sanskrit truth-conditional representation.
    out["clause"]=analyze_frame(frame,entities,session=session,snapshot=snapshot,source=source)
    out["status"]=out["clause"]["status"]
    out["boundary"]="bounded active/passive grammatical reading and C1 operational projection; not complete discourse or world-state interpretation"
    return out
