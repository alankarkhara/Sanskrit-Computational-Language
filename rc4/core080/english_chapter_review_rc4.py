"""Bounded experimental RC4 chapter context. Review only, never authority."""
import argparse
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata

from .clause_interpretation_rc4 import _PAIRS, _quotes, interpret, span
from .english_scene_turns_rc4 import _named, _SCENE
from .english_speech_rc4 import _NAME
from .english_chapter_witnesses_rc4 import find_reporting_witnesses,find_addressee

MAX_CHAPTER=100_000
MAX_QUOTE=1_650
_BREAK=re.compile(r"\n[\t\r ]*\n")
_NARRATOR=re.compile(rf"(?m)^[ \t]*(?:My name is\s+(?P<name>{_NAME})\.|I,\s+(?P<appos>{_NAME}),\s+[a-z])")
_TITLED=re.compile(r"\b(?P<title>Mr|Mrs|Ms|Miss|Dr|Sir|Lady)\.?[ \t]+(?P<name>[A-Z][a-z]+)\b")
_ANONYMOUS={"anonymous_narrator","anonymous_speaker"}
_BLOCKED={"ambiguous","blocked_scope"}
ROLES=("speaker","addressee")


def _norm(text):
    return " ".join(re.findall(r"[^\W_]+",text.casefold()))


def _shift(value,k):
    """Shift source spans only, not strings or unrelated integers."""
    if isinstance(value,list):return [_shift(x,k) for x in value]
    if not isinstance(value,dict):return value
    if {"start","end","text"}<=value.keys():
        return {**value,"start":value["start"]+k,"end":value["end"]+k}
    return {a:_shift(x,k) for a,x in value.items()}


def _validate(source,target,excerpt):
    if not isinstance(source,str) or not 1<=len(source)<=MAX_CHAPTER:
        raise ValueError("chapter length outside review budget")
    if any(unicodedata.category(c).startswith("C") and c not in "\t\r\n" for c in source):
        raise ValueError("unsupported control character in chapter")
    def pair(value):
        return isinstance(value,(tuple,list)) and len(value)==2 and all(type(x) is int for x in value)
    if not pair(target) or not pair(excerpt):
        raise ValueError("expected half-open character spans")
    a,b=target
    l,r=excerpt
    if not 0<=l<=a<b<=r<=len(source) or not 3<=b-a<=MAX_QUOTE or r-l>4096:
        raise ValueError("quote or excerpt span out of bounds")
    if _PAIRS.get(source[a])!=source[b-1]:
        raise ValueError("target must include a matched pair of quote marks")
    local,_=_quotes(source[a:b])
    if local!=[(0,b-a,True)]:
        raise ValueError("target is not one complete quote")


def _view(source,target,window):
    l,r=window
    try:base=interpret(source[l:r])
    except ValueError as exc:
        if "segment budget" in str(exc):
            return dict(window=list(window),state="local_segment_budget",quote_detected=False,turn=None,reporting_witnesses=[],vocatives=[],source_role_anchors=[])
        raise
    a,b=target
    quotes=[q for q in base["quotes"] if q["complete"] and
            (q["source_span"]["start"]+l,q["source_span"]["end"]+l)==(a,b)]
    t=next((x for x in base["scene_turn_review"]["items"] if x["form"]=="direct" and
            (x["quote"]["start"]+l,x["quote"]["end"]+l)==(a,b)),None)
    quote_body=source[a+1:b-1]
    safe=bool(quotes) and not _quotes(quote_body)[0]
    reporting=_shift(find_reporting_witnesses(source[l:r],base["clause_hypotheses"],(a-l,b-l)),l) if safe else []
    anchors=[]
    if safe:
        from .english_quote_role_anchors_rc4 import source_anchors
        earlier=any(q["complete"] and 0<=a-l-q["source_span"]["end"]<=300 for q in base["quotes"])
        anchors=_shift(source_anchors(source[l:r],base["clause_hypotheses"],(a-l,b-l),earlier),l)
    return dict(window=list(window),state="review_only",quote_detected=bool(quotes),
                turn=_shift(t,l) if t and quotes else None,reporting_witnesses=reporting,
                vocatives=find_addressee(source,(a,b)) if safe else [],source_role_anchors=anchors)


def _windows(source,target,excerpt):
    a,b=target
    # Same chapter and target. Snap only inside each budget (never
    # cross a chapter or require surrounding text to be well formed).
    points=[0,*[m.end() for m in _BREAK.finditer(source)],len(source)]
    rem=3960-(b-a)
    for share in (0.89,0.55,0.23):
        lo=max(0,a-int(share*rem)); hi=min(len(source),b+rem-int(share*rem))
        left=next((p for p in points if lo<=p<=a),lo)
        right=next((p for p in reversed(points) if b<=p<=hi),hi)
        if left<=a and b<=right and right-left>=b-a:
            yield (left,right)


def _role(r,state="unresolved"):
    return r or {"state":state,"label":None,"evidence":[]}


def _role_paths(views,role):
    return [v["turn"][role] for v in views if v["turn"]]


def _from_windows(views,short,role):
    original=_role(short["turn"][role] if short["turn"] else None)
    if original["state"] in _BLOCKED:return original
    options=[p for p in _role_paths(views,role) if p["label"]]
    groups={_norm(p["label"]["text"]):p for p in options}
    if original["label"]:
        # Do not overwrite local explicit candidates with a longer window.
        if any(k!=_norm(original["label"]["text"]) for k in groups):
            return {**original,"chapter_disagreement":True}
        return original
    if len(groups)>1:
        return dict(state="ambiguous",label=None,evidence=[p["label"] for p in groups.values()])
    if options and not any(p["state"] in _BLOCKED for p in _role_paths(views,role)):
        return {**options[0],"state":"chapter_window_candidate"}
    return original


def _add_narration(source,a,quotes,role):
    if role["state"]!="anonymous_narrator":return role
    seen={}
    # Never infer identity from a later naming phrase.
    starts=[x for x,_,_ in quotes]
    floor=0
    for h in _SCENE.finditer(source,0,a):
        j=bisect_right(starts,h.start())-1
        if j<0 or quotes[j][1]<=h.start():floor=h.end()
    for m in _NARRATOR.finditer(source,floor,a):
        j=bisect_right(starts,m.start())-1
        if j>=0 and quotes[j][1]>m.start():continue
        k="name" if m["name"] else "appos"
        p=span(source,m.start(k),m.end(k))
        if _named(p):seen[_norm(p["text"])]=p
    if len(seen)!=1:return role
    return {**role,"state":"chapter_named_narrator","label":next(iter(seen.values())),
            "evidence":[*role.get("evidence",[]),*seen.values()]}


def _titles(source,a,role):
    """An observed title variant is provenance, not an alternate guess."""
    if not role["label"]:return []
    parts=_norm(role["label"]["text"]).split()
    if len(parts)!=1:return []
    found={}
    for m in _TITLED.finditer(source,0,a):
        if m["name"].casefold()!=parts[0] or _SCENE.search(source[m.end():a]):continue
        p=span(source,m.start(),m.end())
        found.setdefault(_norm(p["text"]),p)
    return list(found.values()) if len(found)==1 else []


def _explicit_witnesses(chapter,views):
    """Supplement scene roles only when independent source witnesses agree."""
    subjects={}
    for v in views:
        for row in v.get("reporting_witnesses",[]):
            p=row["subject"]
            subjects.setdefault(_norm(p["text"]),row)
    def available(key):
        return not chapter[key]["label"] and chapter[key]["state"] not in _BLOCKED and not any(
            p["state"] in _BLOCKED for p in _role_paths(views,key))
    if len(subjects)==1 and available("speaker"):
        w=next(iter(subjects.values()))
        if _named(w["subject"]) or re.fullmatch(r"(?i:the)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}",w["subject"]["text"]):
            chapter["speaker"]=dict(state="chapter_reporting_subject",label=w["subject"],evidence=[w["frame"]])
    # Explicit direct address can be grounded independently of speaker identity.
    if len(subjects)<=1 and available("addressee"):
        names={}
        for v in views:
            for p in v.get("vocatives",[]):
                names.setdefault(_norm(p["text"]),p)
            for w in v.get("reporting_witnesses",[]):
                p=w.get("recipient")
                if _named(p):names.setdefault(_norm(p["text"]),p)
        identity=chapter["speaker"]["label"]
        reflexive=next((w for w in subjects.values() if w.get("reflexive_speech")),None)
        if reflexive and identity and _norm(reflexive["subject"]["text"])==_norm(identity["text"]):
            if not names or set(names)=={_norm(identity["text"])}:
                chapter["addressee"]=dict(state="chapter_explicit_self_address",label=identity,
                                         evidence=[reflexive["frame"],identity])
                return chapter
        if len(names)==1:
            who=next(iter(names.values()))
            if not identity or _norm(who["text"])!=_norm(identity["text"]):
                chapter["addressee"]=dict(state="chapter_overt_address",label=who,evidence=[who])
        elif names:
            chapter["addressee"]=dict(state="ambiguous",label=None,evidence=list(names.values()))
    return chapter


def _hybrid(speaker,external,views):
    """External advice fills only a missing role with corroborated speech scope."""
    if not external or not external.get("label"):return speaker,"no_external_name"
    if speaker["label"]:
        same=_norm(speaker["label"]["text"])==_norm(external["label"]["text"])
        return speaker,"agrees_with_scl" if same else "different_name_kept_separate"
    if speaker["state"] in _BLOCKED or any(p["state"] in _BLOCKED for p in _role_paths(views,"speaker")):
        return speaker,"scl_scope_or_conflict"
    mention=external.get("mention")
    if not mention:return speaker,"no_source_reporting_mention"
    raw=[p["subject"] for v in views for p in v.get("reporting_witnesses",[])]
    if len({_norm(p["text"]) for p in raw})>1:
        return speaker,"conflicting_reporting_subjects"
    witness=next((d for p in _role_paths(views,"speaker") if p["state"] in _ANONYMOUS
                 for d in p.get("evidence",[]) if isinstance(d,dict) and "start" in d
                 and d["start"]==mention["start"] and d["end"]==mention["end"]),None)
    if not witness:
        aligned=[p for v in views for p in v.get("reporting_witnesses",[])
                 if p["subject"]["start"]==mention["start"] and p["subject"]["end"]==mention["end"]]
        # Finding a new pronoun reporting slot is not evidence that the
        # model picked its antecedent correctly. Keep the model separate.
        if aligned and all(p.get("expanded_pronoun") for p in aligned):
            return speaker,"reporting_pronoun_without_independent_identity"
        witness=next((p["subject"] for p in aligned),None)
    if not witness:return speaker,"reporting_mention_not_corroborated"
    if external.get("cluster_conflict"):return speaker,"conflicting_character_cluster"
    return dict(state="hybrid_candidate",label=external["label"],
                evidence=[witness,external["label"]],verified=False),"scl_scope_corroborated"


def review_chapter(source,target,excerpt,booknlp=None):
    """Compare the same quote in a frozen excerpt and its parent chapter."""
    _validate(source,target,excerpt)
    target=tuple(target);excerpt=tuple(excerpt)
    short=_view(source,target,excerpt)
    windows=list(dict.fromkeys((excerpt,*_windows(source,target,excerpt))))
    views=[short,*[_view(source,target,x) for x in windows if x!=excerpt]]
    chapter={key:_from_windows(views,short,key) for key in ROLES}
    chapter=_explicit_witnesses(chapter,views)
    quotes,_=_quotes(source)
    if not any(v["turn"] and v["turn"]["speaker"]["state"] in _BLOCKED for v in views):
        chapter["speaker"]=_add_narration(source,target[0],quotes,chapter["speaker"])
    for key in ROLES:
        chapter[key]={**chapter[key],"observed_title_variants":_titles(source,target[0],chapter[key])}
    external=None
    if booknlp is not None:
        # The caller supplies an already aligned, source-validated adapter.
        from .english_booknlp_bridge_rc4 import proposal
        external=proposal(source,target,booknlp)
    result,why=_hybrid(chapter["speaker"],external,views)
    return dict(schema="scl.chapter-dialogue.rc4/4",state="review_only",
                source_sha256=sha256(source.encode()).hexdigest(),quote=span(source,*target),
                excerpt=short,windows=views,chapter=chapter,booknlp=external,
                hybrid=dict(speaker=result,addressee=chapter["addressee"],reason=why),
                authority_inferred=False,executable_candidates=[])


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--quote",nargs=2,type=int,required=True)
    parser.add_argument("--excerpt",nargs=2,type=int,required=True)
    parser.add_argument("--booknlp-directory",type=Path)
    parser.add_argument("--booknlp-stem")
    a=parser.parse_args(argv)
    if bool(a.booknlp_directory)!=bool(a.booknlp_stem):
        parser.error("give both BookNLP directory and stem")
    try:
        with a.source.open(encoding="utf-8",newline="") as fd:source=fd.read(MAX_CHAPTER+1)
        if a.booknlp_directory:
            from .english_booknlp_bridge_rc4 import read_output
            provider=read_output(source,a.booknlp_directory,a.booknlp_stem)
        else:provider=None
        print(json.dumps(review_chapter(source,a.quote,a.excerpt,provider),ensure_ascii=False,indent=2))
    except (OSError,ValueError) as exc:
        parser.exit(2,str(exc)+"\n")
    return 0

if __name__=="__main__":raise SystemExit(main())
