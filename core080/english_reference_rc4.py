"""English role, time and ambiguity hypotheses over the RC4 clause review layer."""
from __future__ import annotations
import re
from .paragraph_rc4 import rule
from .role_frame_rc4 import role_frame

_NAME=r"(?:(?:Mr|Mrs|Ms|Dr|Prof)\.\s+)?[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}"
_PERSON=rf"(?:{_NAME}|(?i:she|he|they))"
_OBJECT=r"(?:(?i:the|a|an|this|that)\s+[A-Za-z-]+(?:\s+[a-z-]+){0,3}|(?i:it|them))"
_PRED={
  "read":"read","reads":"read","write":"write","writes":"write","wrote":"write","written":"write",
  "cook":"cook","cooked":"cook","cooks":"cook","sign":"sign","signed":"sign","signs":"sign",
  "sent":"send","sends":"send","send":"send","succeed":"succeed","succeeded":"succeed","succeeds":"succeed",
}
_V="|".join(sorted(_PRED,key=len,reverse=True))
_ACTIVE=re.compile(rf"(?P<actor>{_PERSON})\s+(?P<verb>(?i:{_V}))\s+(?P<patient>{_OBJECT}|{_NAME})")
_PASSIVE=re.compile(rf"(?P<patient>{_OBJECT}|{_NAME})\s+(?i:was|were|is|are)\s+"
                    rf"(?P<verb>(?i:read|written|cooked|signed|sent|succeeded))"
                    rf"(?:\s+(?i:by)\s+(?P<actor>{_NAME}))?")
_TELL=re.compile(rf"(?P<a>{_NAME})\s+(?i:told)\s+(?P<b>{_NAME})\s+(?:(?i:that)\s+)?"
                 rf"(?P<pronoun>(?i:she|he|they))\s+(?P<modal>(?i:could|would|might|should))\s+"
                 rf"(?P<verb>(?i:read|write|cook|sign|send))(?:\s+(?P<object>{_OBJECT}))?")
_EXCLUSIVE=re.compile(rf"(?:(?i:only)\s+(?P<name1>{_NAME})|(?P<name2>{_NAME})\s+(?i:was the one who))\s+"
                      rf"(?P<modal>(?i:could|would|might|should))\s+(?P<verb>(?i:read|write|cook|sign|send))"
                      rf"(?:\s+(?P<object>{_OBJECT}))?")
_CONJ=re.compile(r"(?i)\bafter\s+")
_APPOSITIVE=re.compile(r",\s+(?=(?i:a|an)\s+(?i:man|woman|person|engineer|teacher|researcher|officer|scientist)\b)")
_INANIMATE=r"(?i:the\s+(?:spacecraft|rover|vehicle|project|system|device|robot))"
_TOPIC=re.compile(rf"(?P<actor>{_INANIMATE})\s+(?i:could|might|would|can)\s+.+")
_PRIORITY=re.compile(
    rf"(?i:and\s+)?(?i:after)\s+(?P<actor>{_INANIMATE}|[Ii]t|{_NAME})\s+"
    rf"(?P<first>(?i:completed|finished|met))\s+(?P<object1>(?i:its|the)\s+[a-z]+(?:\s+[a-z]+){{0,3}}),\s+"
    rf"(?i:and)\s+(?P<actor2>{_NAME}|[A-Z]{{2,8}})\s+"
    rf"(?P<second>(?i:extended|renewed|approved))\s+(?P<object2>{_OBJECT}),\s+"
    rf"(?P<observer>{_NAME}|(?i:the)\s+[A-Z]?[a-z]+(?:\s+[a-z]+){{0,3}})\s+(?i:realized|concluded)\s+(?i:that)\s+"
    r"(?P<projection>[^,;.!?]{2,140}\b(?i:would|might)\s+[^;.!?]+)")
_NO_NAMES=frozenset("i we you he she they it them some everyone somebody nobody there none only".split())

def span(s,a,b):
    return dict(start=a,end=b,text=s[a:b])

def _word(m,k,s,base):
    return span(s,base+m.start(k),base+m.end(k)) if m[k] else None

def _key(token):
    return " ".join(token["text"].casefold().split()) if token else None

def _allowed_name(s):
    return s is not None and s["text"].casefold() not in _NO_NAMES

def _frame(text):
    if not text.strip():return None,None
    return (m,"passive") if (m:=_PASSIVE.fullmatch(text)) else (_ACTIVE.fullmatch(text),"active")

def _body(node):
    s=node["source_span"]["text"]
    return s[:-1].rstrip() if s[-1:] in ".!?;" else s.rstrip()

def _new_event(verb,actor,patient,voice,node,extent,*,mode="asserted_in_text"):
    return dict(**role_frame(verb,actor,patient),voice=voice,mode=mode,
                context=node["context"],span=extent)

def _basic(s,text,base,node):
    m,voice=_frame(text)
    if not m and (comma:=_APPOSITIVE.search(text)):
        head=text[:comma.start()]
        if (candidate:=_PASSIVE.fullmatch(head)) and candidate["verb"].lower()=="succeeded":
            m,voice,text=candidate,"passive",head
    if not m:return None
    a,p,v=_word(m,"actor",s,base),_word(m,"patient",s,base),m["verb"].lower()
    if a and not _allowed_name(a) and not (voice=="active" and _key(a) in {"he","she","they"}):
        return None
    if (v.startswith("succeed") and (not re.fullmatch(_NAME,p["text"]) or
                                    a and not re.fullmatch(_NAME,a["text"]))):
        return None
    # The apparent lexical after-phrase is evidence only; no timestamp inferred.
    return _new_event(_PRED[v],a,p,voice,node,span(s,base,base+len(text)))

def _adjacent(s,nodes,i,j):
    if not 0<=j-i<=2:return False
    for a,b in zip(nodes[i:j],nodes[i+1:j+1]):
        if a["context"]!="ordinary_text" or b["context"]!="ordinary_text":return False
        gap=s[a["source_span"]["end"]:b["source_span"]["start"]]
        if gap.strip() or re.search(r"\n\s*\n",gap):return False
        if a["source_span"]["text"][-1:] not in ".!?":return False
    return True

def _dedupe(xs):
    d={}
    for x in xs:
        if x:d.setdefault(_key(x),x)
    return list(d.values())

def _decision(quoted,candidates,cues):
    return rule("reference_review_status",quoted=quoted,recognized=True,
                candidates=len(candidates),resolving_cues=len(cues))

def analyze_evidence(source,nodes):
    """Extract local role frames and questions from existing clause evidence.
    
    A question requires concrete alternatives; unsupported input and missing
    context remain distinct. Returned evidence never executes the quoted text.
    """
    events=[]; refs=[]; links=[]; prompts=[]; prev_persons=[];prev_things=[];prev_pos=-2
    topic=None;topic_pos=-2
    for i,n in enumerate(nodes):
        base=n["source_span"]["start"]; text=_body(n); quoted=n["context"]=="quoted_data"
        if i==0 or prev_pos!=i-1 or not _adjacent(source,nodes,prev_pos,i):
            prev_persons=[];prev_things=[]
        if n["kind"] in {"question","example_question","polite_question"} or n["source_span"]["text"].endswith("?"):
            continue

        t=_TELL.fullmatch(text)
        if t:
            actors=_dedupe(_word(t,k,source,base) for k in ("a","b"))
            if len(actors)<2:actors=[]  # equal spelling is not independently verified identity
            unresolved=_word(t,"pronoun",source,base)
            extent=n["source_span"]
            speaker,listener=[_word(t,k,source,base) for k in ("a","b")]
            events.append(dict(**role_frame("tell",speaker,None,recipient=listener),
                               voice="active",mode="asserted_in_text",context=n["context"],span=extent))
            matches={}; conflicting=False
            for j in range(i+1,min(len(nodes),i+3)):
                if not _adjacent(source,nodes,i,j):break
                follow=nodes[j]; m=_EXCLUSIVE.fullmatch(_body(follow))
                if not (m and m["modal"].lower()==t["modal"].lower() and m["verb"].lower()==t["verb"].lower()
                        and (m["object"] or "").casefold()==(t["object"] or "").casefold()):
                    continue
                f=follow["source_span"]["start"]
                allowed=_word(m,"name1" if m["name1"] else "name2",source,f)
                if _key(allowed) in {_key(x) for x in actors}:
                    matches[_key(allowed)]=(allowed,follow["source_span"])
                else:conflicting=True
            cues=[] if conflicting else list(matches.values())
            if conflicting and matches:cues=(*matches.values(),(None,None))
            status=_decision(quoted,actors,cues)
            selected=(cues[0][0] if len(cues)==1 else actors[0] if len(actors)==1 and not conflicting else None) if status=="resolved" else None
            ref=dict(slot="kartā",reference=unresolved,candidates=actors,selected=selected,state=status,
                basis="explicit_exclusive_cue" if selected and cues else "in_report_participants",
                evidence=[b for a,b in cues if a is not None],context=n["context"])
            refs.append(ref)
            if status=="clarification_required":
                prompts.append(dict(slot="kartā",reference=unresolved,candidates=actors,
                    question="Who "+t["modal"].lower()+" "+t["verb"].lower()+": "+
                              " or ".join(a["text"] for a in actors)+"?"))
            ev=_new_event(t["verb"].lower(),selected,_word(t,"object",source,base),"active",n,
                          span(source,unresolved["start"],base+len(text)),mode="reported_modal")
            ev["reporting_event"]=extent; events.append(ev)
            prev_persons=actors;prev_things=[];prev_pos=i
            continue

        priority=_PRIORITY.fullmatch(text)
        if priority and not quoted:
            literal=_word(priority,"actor",source,base)
            actor=literal
            if _key(literal)=="it":
                actor=topic if topic and topic_pos==i-1 and _adjacent(source,nodes,topic_pos,i) else None
                refs.append(dict(slot="kartā",reference=literal,candidates=[actor] if actor else [],
                                 selected=actor,state="resolved" if actor else "context_missing",
                                 basis="adjacent_explicit_topic",context=n["context"]))
            earlier=_new_event("complete",actor,_word(priority,"object1",source,base),
                               "active",n,span(source,literal["start"],base+priority.end("object1")))
            agent2=_word(priority,"actor2",source,base)
            second=_new_event(priority["second"].lower(),agent2,_word(priority,"object2",source,base),
                              "active",n,span(source,agent2["start"],base+priority.end("object2")))
            observer=_word(priority,"observer",source,base)
            projection=_word(priority,"projection",source,base)
            later=_new_event("inference",observer,projection,"active",n,span(source,observer["start"],base+len(text)),
                             mode="reported_projection_not_actual")
            cue=span(source,base,base+priority.start("actor"))
            links.extend(dict(relation="before",earlier=z["span"],later=later["span"],cue=cue,verified=False)
                         for z in (earlier,second))
            events.extend((earlier,second,later))
            prev_persons=_dedupe([agent2,observer]); prev_things=[]; prev_pos=i
            continue
        if (m:=_TOPIC.fullmatch(text)) and not quoted:
            topic=_word(m,"actor",source,base);topic_pos=i
        if (m:=_CONJ.match(text)) and "," in text:
            sep=text.find(",")
            first=text[m.end():sep]
            off=sep+1
            while off<len(text) and text[off].isspace():off+=1
            before,after=_basic(source,first,base+m.end(),n),_basic(source,text[off:],base+off,n)
            if (before and after and all(z["kartā"] and _allowed_name(z["kartā"]) and
                       not z["kartā"]["text"].lower() in {"she","he","they"}
                       and z["karma"]["text"].lower() not in {"it","them"} for z in (before,after))):
                events.extend((before,after))
                links.append(dict(relation="before",earlier=before["span"],later=after["span"],
                                  cue=span(source,base,base+m.end()-1),verified=False))
                prev_persons=_dedupe(z["kartā"] for z in (before,after))
                prev_things=_dedupe(z["karma"] for z in (before,after))
                prev_pos=i
                continue

        ev=_basic(source,text,base,n)
        if not ev:continue
        for slot,pronouns,options in (("kartā",{"he","she","they"},prev_persons),("karma",{"it","them"},prev_things)):
            tok=ev[slot]
            if _key(tok) not in pronouns:continue
            # No named antecedent is carried into or out of a quotation.
            options=[] if quoted else options
            state=_decision(quoted,options,[])
            chosen=options[0] if state=="resolved" else None
            refs.append(dict(slot=slot,reference=tok,candidates=options,selected=chosen,state=state,
                        basis="unique_local_candidate" if chosen else "bounded_recent_event",context=n["context"]))
            ev[slot]=chosen
            if state=="clarification_required":
                prompts.append(dict(slot=slot,reference=tok,candidates=options,
                    question="Who or what does “"+tok["text"]+"” refer to: "+
                             " or ".join(x["text"] for x in options)+"?"))
        ev["agent_unknown"]=ev["kartā"] is None
        events.append(ev)
        if ev["predicate"]=="succeed":
            prev_persons=_dedupe([ev["kartā"],ev["karma"]]);prev_things=[]
        else:
            prev_persons=_dedupe([ev["kartā"]]);prev_things=_dedupe([ev["karma"]])
        prev_pos=i
    status=("clarification_required" if prompts else "context_missing"
            if any(r["state"]=="context_missing" and r["context"]=="ordinary_text" for r in refs)
            else "role_evidence" if events else "unsupported")
    return dict(state=status,events=events,references=refs,event_relations=links,
                clarifications=prompts,executable_candidates=[])
