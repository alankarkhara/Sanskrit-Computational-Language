"""Connect RC4 finite inflections to a closed Sanskrit case-frame reviewer.

The output is grammatical evidence only. There is no conversion to a workflow,
no actor registry, no execution, and no inference of unstated participant IDs.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

from morphology.engine import nfc
from .clause_roles_rc4 import _FRAMES, _ROLE_DEF
from .nominal_productive_rc4 import nominal_analyses
from .verb_inflection_matrix_rc4 import compile_registry

SCHEMA = "scl.inflection-clause-review.rc4/1"
MAX_NODES, MAX_READINGS = 16000, 128
NUMBERS = ("ekavacana", "dvivacana", "bahuvacana")

# SCL-local argument profiles, not assertions of all senses of a Sanskrit root.
# Unprefixed nī is not conflated with the older prefixed ānayati workflow.
PROFILES = {
    "paṭh": ("read", _FRAMES["paṭhati"], {"active", "passive"}),
    "dā": ("give", _FRAMES["dadāti"], {"active"}),
    "nī": ("lead", (("kartā","prathamā",True),("karma","dvitīyā",True)), {"active","middle"}),
    "bhū": ("be", (("kartā","prathamā",True),), {"active","middle"}),
}
PASSIVE_READ = (("kartā","tṛtīyā",False),("karma","prathamā",True),
                ("adhikaraṇa","saptamī",False))
# Closed nominative personal forms; none carries a real-world identity.
PRONOUNS = {word:(lemma,p,n) for words,lemma,p in (
    (("ahaṃ","āvām","vayam"),"asmad","uttama"),
    (("tvam","yuvām","yūyam"),"yuṣmad","madhyama"),
) for word,n in zip(words,NUMBERS)}
PRONOUNS["aham"] = PRONOUNS["ahaṃ"]
# Distinguish an overt passive agent from a possibly instrumental artifact.
# Additional participants require caller-maintained, source-reviewed frames.
PASSIVE_AGENT_LEMMAS = frozenset({"rāma","sītā","bāla","bālā"})
READ_ACTOR_LEMMAS = PASSIVE_AGENT_LEMMAS | {"asmad","yuṣmad"}
READ_PATIENT_LEMMAS = frozenset({"pustaka","patra"})


def _digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",",":"), allow_nan=False).encode()).hexdigest()


def _require(value, message):
    if not value:
        raise ValueError(message)


def _tokens(source):
    _require(isinstance(source,str) and 1 <= len(source) <= 512, "expected one bounded IAST clause")
    spans=[dict(text=m.group(),start=m.start(),end=m.end()) for m in re.finditer(r"\S+",source)]
    _require(1 <= len(spans) <= 8, "expected one to eight separated IAST tokens")
    return spans, [nfc(s["text"]) for s in spans]


def _nominal(word):
    if word in PRONOUNS:
        lemma, person, number=PRONOUNS[word]
        return [dict(lemma=lemma, vibhakti="prathamā", vacana=number, puruṣa=person)]
    rows=nominal_analyses(word, {"bāla":"a_m","bālā":"ā_f","anna":"a_n"})
    if word.endswith("ṃ"):
        rows+=nominal_analyses(word[:-1]+"m", {"bāla":"a_m","bālā":"ā_f","anna":"a_n"})
    return list({(r["lemma"],r["vibhakti"],r["vacana"]):
                 {**r,"puruṣa":"prathama"} for r in rows}.values())


def _role_candidates(nominals, frame, verb, spans, operation):
    """Check number/person on the controller, not automatically on the agent."""
    options = []
    passive = verb["voice"] == "passive"
    for index, rows in nominals.items():
        eligible=[]
        for n in rows:
            for role, case, _ in frame:
                if n["vibhakti"]!=case:
                    continue
                if operation=="read" and role=="karma" and n["lemma"] not in READ_PATIENT_LEMMAS:
                    continue
                if operation=="read" and role=="kartā" and n["lemma"] not in (
                    PASSIVE_AGENT_LEMMAS if passive else READ_ACTOR_LEMMAS
                ):
                    continue
                if passive and role=="karma" and (n["vacana"], n["puruṣa"])!=(verb["vacana"],verb["puruṣa"]):
                    continue
                if not passive and role=="kartā" and (n["vacana"],n["puruṣa"])!=(verb["vacana"],verb["puruṣa"]):
                    continue
                sutra, _ = _ROLE_DEF[role]
                evidence={k:n[k] for k in ("lemma","vibhakti","vacana","puruṣa")}
                eligible.append((role, {**evidence,"span":spans[index],
                                        "role_definition_sutra":sutra,
                                        "historical_case_witness":"2.3.18" if passive and role=="kartā" else None}))
        if not eligible:
            return None
        options.append(eligible)
    return options


def review_clause(source, registry):
    """Interpret only the admitted forms, retaining every compatible reading."""
    spans, words = _tokens(source)
    indexed=defaultdict(list)
    for row in compile_registry(registry):
        indexed[tuple(row["surface"].split())].append(row)
    hits=[]
    for start in range(len(words)):
        for width in range(1, min(3,len(words)-start)+1):
            candidates=indexed.get(tuple(words[start:start+width]))
            if candidates:
                hits.append((start,start+width,candidates))
    _require(len(hits)==1, "expected exactly one supported finite span; split or clarify competing predicates")
    start,end,verbs=hits[0]
    verb_span={"text":source[spans[start]["start"]:spans[end-1]["end"]],
               "start":spans[start]["start"],"end":spans[end-1]["end"]}
    nominal={idx:_nominal(w) for idx,w in enumerate(words) if not start<=idx<end}
    readings, rejected=[], []
    nodes=0
    for verb in verbs:
        profile=PROFILES.get(verb["dhātu"])
        if profile is None or verb["voice"] not in profile[2]:
            rejected.append({"verb":verb,"reason":"inflected_form_has_no_licensed_clause_frame"})
            continue
        operation,frame,_=profile
        passive=verb["voice"]=="passive"
        if passive:
            frame=PASSIVE_READ
        # These roles can be absent in the bounded evidence model, but never
        # guessed. Do not let a missing theme turn a transitive clause "ready".
        missing_allowed=frozenset({"kartā","sampradāna"})
        must={r for r,_,required in frame if required and r not in missing_allowed}
        need={"kartā"} | ({"sampradāna"} if operation=="give" else set())
        options=_role_candidates(nominal,frame,verb,spans,operation)
        if options is None:
            rejected.append({"verb":verb,"reason":"case_or_agreement_does_not_license_all_tokens"})
            continue
        def explore(index, bound):
            nonlocal nodes
            nodes+=1
            _require(nodes<=MAX_NODES, "clause review budget exceeded; no partial result")
            if index==len(options):
                if must<=bound.keys():
                    unresolved=sorted(need-bound.keys())
                    readings.append(dict(verb={**verb,"span":verb_span},operation=operation,
                                         roles=dict(sorted(bound.items())),
                                         unexpressed_roles=unresolved,
                                         questions=[{"role":r,"question":"Who acts?" if r=="kartā" else "Who receives it?"}
                                                    for r in unresolved],
                                         grammatical_controller="karma" if passive else "kartā"))
                    _require(len(readings)<=MAX_READINGS,"too many readings; no partial result")
                return
            for role, value in options[index]:
                if role not in bound:
                    explore(index+1,{**bound,role:value})
        prior=len(readings)
        explore(0,{})
        if len(readings)==prior:
            rejected.append({"verb":verb,"reason":"no_complete_role_assignment"})
    readings=list({_digest(x):x for x in readings}.values())
    if not readings:
        status="unsupported"
    elif len(readings)>1 or rejected:
        status="multiple_or_partially_covered"
    elif readings[0]["unexpressed_roles"]:
        status="needs_clarification"
    else:
        status="single_supported_reading"
    payload=dict(schema=SCHEMA,source=source,registry_digest=_digest(registry),
                 state="review_only",status=status,readings=readings,excluded_readings=rejected,
                 executable_candidates=[],authority_inferred=False)
    return {**payload,"report_digest":_digest(payload)}


def verify_report(report, registry):
    """Check exact evidence by reanalysis; not runtime or semantic truth."""
    try:
        return type(report) is dict and report==review_clause(report["source"],registry)
    except (ValueError,TypeError,KeyError):
        return False


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("registry",type=Path)
    p.add_argument("clause")
    a=p.parse_args()
    try:
        r=review_clause(a.clause,json.loads(a.registry.read_text(encoding="utf-8")))
    except (ValueError,TypeError,OSError) as err:
        p.exit(2,str(err)+"\n")
    print(json.dumps(r,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
