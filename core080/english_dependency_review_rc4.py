"""Experimental, opt-in dependency evidence for English dialogue roles.

No model is fetched automatically. The deterministic core report is unchanged.
This sidecar never verifies identity, permits an action or replaces core labels.
"""
import argparse
import json
import re
from functools import lru_cache
from pathlib import Path

from .clause_interpretation_rc4 import MAX_TEXT, interpret, span
from .english_scene_turns_rc4 import _named, _SCENE, _BLANK
from .english_reporting_frames_rc4 import final_address

ENGINE="spacy"
PACKAGE="en_core_web_sm"
PIN_ENGINE="3.8.7"
PIN_MODEL="3.8.0"
FRAME_LIMIT=320
_LEMMAS=frozenset("say ask reply answer add cry explain tell shout scream utter whisper murmur remark announce "
                  "respond retort exclaim declare grumble mutter yell demand inquire plead beg entreat call "
                  "interrupt protest insist repeat suggest growl snap stammer admit object reassure remind warn".split())
_OBJECT_RECIPIENT=frozenset("tell ask reassure remind warn entreat".split())
_PREP_RECIPIENT=_LEMMAS-{"add","call","suggest","admit","object"}
_DISALLOWED_AUX=frozenset({"would","could","should","may","might","will","can","must"})
_MENTION_DEPS=frozenset({"compound","flat","name"})
_CONFLICTS=frozenset({"ambiguous","blocked_scope"})
_INNER_MARKS=re.compile(r'[“‘«‹"]')
_NEG_QUOTE_SWITCH=re.compile(r"\b(?:that|whether|if)\b",re.I)


@lru_cache(maxsize=1)
def _model():
    try:
        import spacy
        from importlib.metadata import version
        if version("spacy")!=PIN_ENGINE or version("en-core-web-sm")!=PIN_MODEL:
            raise ValueError("the dependency pilot needs the pinned spaCy and model versions")
        return spacy.load(PACKAGE)
    except (ImportError,OSError) as exc:
        raise ValueError("install the optional dependency pilot requirements first") from exc


def _normalize(s):
    return " ".join(s.casefold().split())


def _mentions(root,offset,source,lower,upper):
    """Only token-backed proper/person spans, never whole noun subtrees."""
    tokens={root.i:root}
    for c in root.children:
        if c.dep_ in _MENTION_DEPS and c.pos_=="PROPN":tokens[c.i]=c
    for ent in root.doc.ents:
        if ent.label_=="PERSON" and ent.start<=root.i<ent.end:
            if all(t.pos_ in {"PROPN","NOUN"} for t in ent):
                tokens.update((t.i,t) for t in ent)
    ordered=sorted(tokens)
    if ordered[-1]-ordered[0]+1!=len(ordered):tokens={root.i:root}
    elif root.pos_!="PROPN" and not any(t.ent_type_=="PERSON" for t in tokens.values()):return None
    if root.pos_!="PROPN" and root.ent_type_!="PERSON" and len(tokens)==1:return None
    lo=min(t.idx for t in tokens.values())+offset
    hi=max(t.idx+len(t.text) for t in tokens.values())+offset
    if not lower<=lo<hi<=upper:return None
    p=span(source,lo,hi)
    return p if _named(p) else None


def _roles(verb):
    for child in verb.children:
        if child.dep_=="nsubj":
            yield "speaker",child,"nsubj"
            for peer in child.conjuncts:yield "speaker",peer,"conjunct_subject"
        if child.dep_=="dative" or (child.dep_=="dobj" and verb.lemma_.lower() in _OBJECT_RECIPIENT):
            yield "addressee",child,child.dep_
            for peer in child.conjuncts:yield "addressee",peer,"conjunct_recipient"
        if child.dep_ in {"prep","dative"} and child.lower_ in {"to","unto"} and verb.lemma_.lower() in _PREP_RECIPIENT:
            for target in child.children:
                if target.dep_=="pobj":
                    yield "addressee",target,"reporting_to"
                    for peer in target.conjuncts:yield "addressee",peer,"conjunct_recipient"


def _allowed(verb,doc,side,original_length):
    """Require an overt finite reporting frame with no inference of transfer."""
    if verb.idx>=original_length:return "outside_source"
    if verb.dep_ not in {"ROOT","conj","parataxis"}:return "subordinate_or_nonlocal_reporting"
    if any(c.dep_ in {"neg","auxpass"} or (c.dep_=="aux" and c.lower_ in _DISALLOWED_AUX)
           for c in verb.children):return "negated_passive_or_modal_reporting"
    if any(c.dep_=="mark" and c.lower_ in {"if","unless","whether"} for c in verb.children):
        return "conditional_reporting"
    if any(c.dep_ in {"ccomp","xcomp"} and c.idx<original_length for c in verb.children):
        return "embedded_proposition_between_report_and_quote"
    if side=="pre" and any(t.idx>verb.idx and t.idx<original_length and t.pos_=="VERB"
                            and t.dep_ not in {"amod","acl"} for t in doc if t.i!=verb.i):
        return "later_verb_between_report_and_quote"
    return None


def _raw(nlp,source,p,side):
    doc=nlp(p["text"])
    pos=p["start"]
    symbolic=[]
    for token in doc:
        if token.pos_!="VERB" or token.lemma_.casefold() not in _LEMMAS:continue
        why=_allowed(token,doc,side,len(p["text"]))
        for role,root,relation in _roles(token):
            mention=_mentions(root,pos,source,p["start"],p["end"])
            if not mention:continue
            symbolic.append(dict(role=role,label=mention,frame=p,reporting_verb=span(source,pos+token.idx,pos+token.idx+len(token.text)),
                                 dependency=relation,frame_side=side,rejection=why))
    return symbolic


def _whole_report(source,nlp):
    base=interpret(source)
    turns=base["scene_turn_review"]["items"]
    quoted=base["quotes"]
    ordinary=[n["source_span"] for n in base["clause_hypotheses"] if n["context"]=="ordinary_text"]
    frames={}
    def raw(p,side):
        key=(p["start"],p["end"],side)
        if key not in frames:frames[key]=_raw(nlp,source,p,side)
        return frames[key]
    items=[]
    for q in quoted:
        a,b=q["source_span"]["start"],q["source_span"]["end"]
        if not q["complete"] or b-a<3:continue
        body=source[a+1:b-1]
        from .clause_interpretation_rc4 import _quotes
        if _INNER_MARKS.search(body) or _quotes(body)[0]:continue
        native=next((t for t in turns if t["quote"]==q["source_span"]),None)
        if native and native["form"]!="direct":continue
        pre=next((p for p in reversed(ordinary) if p["end"]<=a),None)
        post=next((p for p in ordinary if p["start"]>=b),None)
        candidates=[]
        if (pre and len(pre["text"])<=FRAME_LIMIT and not source[pre["end"]:a].strip()
                and pre["text"].endswith((",",":")) and not _SCENE.search(pre["text"])):
            candidates+=raw(pre,"pre")
        if (post and len(post["text"])<=FRAME_LIMIT and not source[b:post["start"]].strip()
                and not _BLANK.search(source[b:post["start"]]) and body[-1:] in {",","!","?"}
                and not _SCENE.search(post["text"])):
            candidates+=raw(post,"post")
        if not candidates:continue
        survivors={}
        for role in ("speaker","addressee"):
            options=[x for x in candidates if x["role"]==role and not x["rejection"]]
            distinct={_normalize(x["label"]["text"]):x for x in options}
            base_role=native[role] if native else None
            if base_role and base_role["state"] in _CONFLICTS:
                survivors[role]={"state":"native_scope_or_conflict","candidate":None}
                continue
            if base_role and base_role["label"]:
                incumbent=_normalize(base_role["label"]["text"])
                survivors[role]={"state":"native_kept" if not distinct or set(distinct)=={incumbent}
                                 else "native_kept_parser_disagreed","candidate":None}
                continue
            if len(distinct)!=1:
                survivors[role]={"state":"ambiguous" if distinct else "unresolved","candidate":None}
                continue
            survivors[role]={"state":"candidate_only","candidate":next(iter(distinct.values()))}
        sp=survivors["speaker"]["candidate"]
        ad=survivors["addressee"]["candidate"]
        sp_label=sp["label"] if sp else (native or {}).get("speaker",{}).get("label")
        ad_label=ad["label"] if ad else (native or {}).get("addressee",{}).get("label")
        grammar_vocative=final_address(source,body,a+1)
        if ad and (sp_label and _normalize(ad["label"]["text"])==_normalize(sp_label["text"])
                   or _named(grammar_vocative) and _normalize(grammar_vocative["text"])!=_normalize(ad["label"]["text"])):
            survivors["addressee"]={"state":"contradictory_textual_cues","candidate":None}
        if sp and ad_label and not ad and _normalize(ad_label["text"])==_normalize(sp["label"]["text"]):
            survivors["speaker"]={"state":"contradictory_textual_cues","candidate":None}
        # The parser may propose a recipient via an object edge, but if both
        # plausible coordinated recipients are present we leave it unresolved.
        items.append(dict(speech_scope=span(source,a+1,b-1),raw_candidates=candidates,roles=survivors,
                          authority_inferred=False,identity_verified=False))
    return {"state":"review_only","base":base,
            "dependency_review":{"engine":ENGINE,"engine_version":PIN_ENGINE,"model":PACKAGE,
                                 "model_version":PIN_MODEL,"items":items,"executable_candidates":[]},
            "executable_candidates":[]}


def review(source):
    """Opt-in public entry point. Accepts source text, not labels or parser overrides."""
    return _whole_report(source,_model())


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    args=parser.parse_args(argv)
    try:
        with args.source.open(encoding="utf-8",newline="") as handle:
            src=handle.read(MAX_TEXT+1)
        result=review(src)
    except (ValueError,OSError) as exc:
        parser.exit(2,f"{exc}\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
