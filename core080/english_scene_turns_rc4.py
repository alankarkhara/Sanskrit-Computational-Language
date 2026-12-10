"""English scene turns with explicit witnesses; never execution or identity."""
import re
from .english_arguments_rc4 import span
from .english_reporting_frames_rc4 import preceding_anchor, final_address
from .english_turn_context_rc4 import turn_frame, reciprocal_address
from .english_speech_rc4 import _NAME, needs_referent, tag, recipient_tag
from .english_speaker_reference_rc4 import _name_ok

_SCENE = re.compile(r"(?im)^[ \t]*(?:chapter[ \t]+(?:[ivxlcdm]+|\d+)\b|scene[ \t]+\d+\b|[*#_]{3,}[ \t]*$)")
_BLANK = re.compile(r"\n[\r\t ]*\n")
_DEIXIS = re.compile(r"(?<![\w'’])(?P<first>I)\b|\b(?P<second>[Yy]ou)\b")
_GENERIC = re.compile(r"\b(?:you never know|you know what they say|you can't tell|you can’t tell)\b",re.I)
_FOLLOW = re.compile(r"^(?:he|she|they)\s+(?:added|continued|resumed|went on)[.!;,]?$",re.I)
_ALIAS = re.compile(rf"^(?P<name>{_NAME})\s*,\s*(?i:also known as|known as|called)\s+(?P<alias>{_NAME})\s*,")
_VOC = re.compile(rf"^(?:(?i:my dear|dear)\s+)?(?P<name>{_NAME})\s*,\s+(?i:I|you|please|wait|listen|look|come|stop|go|tell|let|remember)\b")
_STOP = frozenset("yes no well oh now why where what good dear sure here then okay ok indeed alas listen look wait thanks please".split())
_TITLES = frozenset("captain general doctor professor sir madam lady master father mother".split())


def _key(s):
    return " ".join(s.casefold().split())


def _named(p):
    return (p and _name_ok(p["text"]) and _key(p["text"]) not in _STOP|_TITLES
            and not needs_referent(p["text"]))


def _unique(spans):
    return list({_key(p["text"]):p for p in reversed(spans)}.values())


def _role(state,*,label=None,role_id=None,evidence=(),alternatives=()):
    return dict(state=state,label=label,role_id=role_id,evidence=list(evidence),alternatives=list(alternatives))


def _attributions(nodes,a,b):
    return [x for n in nodes if n["context"]=="quoted_data" and a<n["source_span"]["start"]<=n["source_span"]["end"]<b
            for x in n["attributions"] if x["kind"]=="direct_speech_candidate"]


def _preceding(source,nodes,a):
    p=next((n["source_span"] for n in reversed(nodes)
            if n["context"]=="ordinary_text" and n["source_span"]["end"]<=a),None)
    return p if p and not source[p["end"]:a].strip() else None


def _following(source,nodes,b):
    p=next((n["source_span"] for n in nodes if n["context"]=="ordinary_text" and n["source_span"]["start"]>=b),None)
    gap=source[b:p["start"]] if p else ""
    if not p or not re.fullmatch(r"\s*,?\s*",gap) or _BLANK.search(gap):return None
    if p["text"].startswith(",") and "," not in gap:
        start=p["start"]+1
        while start<p["end"] and source[start] in " \t":start+=1
        if start<p["end"] and not _BLANK.search(source[b:start]):
            return span(source,start,p["end"])
    return p


def scene_turns(source,nodes,quotes,contextual,quote_parser):
    """Track a bounded set of source-local turns, role IDs and pronoun anchors."""
    turns=[];last=None;aliases={}
    # A heading-like line inside a quotations is text, not a new scene.
    cuts=[m.start() for m in _SCENE.finditer(source)
          if not any(a<=m.start()<b for a,b,_ in quotes)]
    for n in nodes:
        p=n["source_span"]
        if n["context"]=="ordinary_text" and (m:=_ALIAS.match(p["text"])):
            f,k=m["name"],m["alias"]
            if _named(dict(text=f)) and _named(dict(text=k)):
                scene=sum(c<=p["start"] for c in cuts)
                name=span(source,p["start"]+m.start("name"),p["start"]+m.end("name"))
                aliases.setdefault((scene,_key(k)),[]).append((name,p))
    def canonical(p,scene,before):
        hits=[(name,w) for name,w in aliases.get((scene,_key(p["text"])),[]) if w["end"]<=before]
        names=_unique([n for n,_ in hits])
        # Competing aliases never collapse to a canonical entity.
        if len(names)>1:return p,names
        return hits[0] if hits else (p,None)
    def named(p,scene,at,state="named_candidate",evidence=()):
        label,alias=canonical(p,scene,at)
        if isinstance(alias,list):return _role("ambiguous",evidence=[p,*evidence],alternatives=alias)
        return _role(state,label=label,role_id=f"scene:{scene}:name:{_key(label['text'])}",
                     evidence=[*evidence,*([alias] if alias else [])])
    def match_names(spans,scene,at):
        names={}
        for p in spans:
            label,_=canonical(p,scene,at)
            names.setdefault(_key(label["text"]),p)
        return list(names.values())
    for a,b,closed in quotes:
        scope=span(source,a+1,b-1 if closed else b)
        if scope["start"]>=scope["end"]:continue
        body=scope["text"]
        speech=_attributions(nodes,a,b)
        tags=_unique([p for x in speech for p in x["speaker_candidates"]])
        frame=preceding_anchor(source,nodes,a) if closed else None
        linked=turn_frame(source,nodes,a) if closed else None
        if linked and linked["direct"]:tags=_unique([*tags,linked["speaker"]])
        if frame:tags=_unique([*tags,frame["subject"]])
        following=_following(source,nodes,b)
        following_match=tag(following["text"],postposed=True) if following else None
        recipients=_unique([p for x in speech for p in x["addressee_candidates"] if _named(p)])
        if closed:
            preceding=_preceding(source,nodes,a)
            for p,postposed in ((preceding,False),(following,True)):
                if not p:continue
                if postposed and (body[-1:] not in {",","!","?"}
                                  and "," not in source[b:p["start"]]):continue
                t=recipient_tag(p["text"],postposed=postposed)
                if not t:continue
                def local(key):
                    return span(source,p["start"]+t.start(key),p["start"]+t.end(key))
                candidate=local("speaker")
                declared=[local("recipient")]
                if t["other_recipient"]:declared.append(local("other_recipient"))
                if not all(_named(x) for x in declared):continue
                if not (_named(candidate) or needs_referent(candidate["text"])
                        or candidate["text"].casefold() in {"i","he","she","they","we"}):continue
                tags=_unique([*tags,candidate])
                recipients=_unique([*recipients,*declared])
                if postposed:following_match=t
        inline=[x for x in contextual["items"] if x["speech_scope"]==scope and x.get("attribution")=="reported_source"]
        prior=[x for x in contextual["items"] if x["speech_scope"]==scope and x.get("attribution")!="reported_source"]
        # Omit literal quotations unless there is evidence of speech. In
        # particular an embedded reported-source label alone isn't direct speech.
        voc=_VOC.match(body)
        v=span(source,a+1+voc.start("name"),a+1+voc.end("name")) if voc else None
        if _named(v) and tags:recipients=_unique([*recipients,v])
        trailing=final_address(source,body,a+1) if tags else None
        if _named(trailing):recipients=_unique([*recipients,trailing])
        if frame and _named(frame["recipient"]):recipients=_unique([*recipients,frame["recipient"]])
        if linked and linked["direct"] and _named(linked["recipient"]):recipients=_unique([*recipients,linked["recipient"]])
        if not (speech or prior or inline or tags or linked):
            last=None
            continue
        scene=sum(c<=a for c in cuts)
        turn_id=f"scene:{scene}:turn:{a}"
        form="embedded_report" if inline and not tags else "direct"
        quote_safe=(closed and not quote_parser(body)[0]
                    and not any(not x["direct_scope_complete"] for x in speech))
        after=following
        back=source[last["quote"]["end"]:a] if last else ""
        direct=match_names([p for p in tags if _named(p)],scene,a)
        definite_conflict=any(x["speaker_conflict"] for x in speech) or len(tags)>1
        carry=(last and after and _FOLLOW.fullmatch(after["text"]) and len(tags)==1
               and tags[0]["text"].casefold() in {"he","she","they"}
               and last["scene"]==scene and last["form"]=="direct"
               and last["speaker"]["state"]=="named_candidate"
               and last["following_tag"] and last["following_tag"]["end"]<=a
               and not source[last["following_tag"]["end"]:a].strip()
               and not _BLANK.search(back)
               and 0<len(back)<=100 and quote_safe and not definite_conflict)
        witness=[*tags,*([frame["frame"]] if frame else []),*(linked["evidence"] if linked else [])]
        if not quote_safe or form!="direct":
            sp=_role("blocked_scope",evidence=tags)
        elif definite_conflict:
            sp=_role("ambiguous",evidence=tags,alternatives=direct)
        elif direct:
            sp=named(direct[0],scene,a,evidence=witness)
        elif carry and (not prior or all(_key(x["speaker"]["text"])==_key(last["speaker"]["label"]["text"]) for x in prior)):
            sp=named(last["speaker"]["label"],scene,a,"continuation_candidate",
                     [last["quote"],*last["speaker"]["evidence"],after])
        elif prior and len({_key(x["speaker"]["text"]) for x in prior})==1:
            sp=named(prior[0]["speaker"],scene,a,"contextual_candidate",prior[0]["evidence"])
        elif linked and not linked["direct"] and _named(linked["speaker"]):
            sp=named(linked["speaker"],scene,a,"contextual_candidate",linked["evidence"])
        elif frame and frame["topic"] and _named(frame["topic"][0]):
            candidate,context=frame["topic"]
            sp=named(candidate,scene,a,"contextual_candidate",[context,*witness])
        elif len(tags)==1 and tags[0]["text"].casefold()=="i":
            sp=_role("anonymous_narrator",role_id=f"scene:{scene}:narrator",evidence=tags)
        else:
            sp=_role("anonymous_speaker" if tags else "unresolved",role_id=turn_id+":speaker",evidence=tags)
        rc=match_names(recipients,scene,a)
        reciprocal=reciprocal_address(source,last,sp,body,a,scene) if quote_safe and form=="direct" and not rc else None
        if not quote_safe or form!="direct":
            ad=_role("blocked_scope",evidence=recipients)
        elif len(rc)>1:
            ad=_role("ambiguous",evidence=recipients,alternatives=rc)
        elif rc:
            ad=named(rc[0],scene,a,evidence=recipients)
        elif (linked and not linked["direct"] and sp["state"]=="contextual_candidate"
              and _named(linked["recipient"]) and sp["label"] and
              _key(sp["label"]["text"])==_key(canonical(linked["speaker"],scene,a)[0]["text"])):
            ad=named(linked["recipient"],scene,a,"contextual_candidate",linked["evidence"])
        elif reciprocal:
            ad=named(reciprocal[0],scene,a,"contextual_candidate",reciprocal[1])
        elif carry and sp["state"]=="continuation_candidate" and last["addressee"]["state"]=="named_candidate":
            ad=named(last["addressee"]["label"],scene,a,"continuation_candidate",
                     [last["quote"],*last["addressee"]["evidence"],after])
        else:
            ad=_role("anonymous_addressee",role_id=turn_id+":addressee")
        if sp["role_id"] and sp["role_id"]==ad["role_id"]:
            ad=_role("ambiguous",evidence=ad["evidence"],alternatives=[ad["label"]] if ad["label"] else [])
        bindings=[]
        if quote_safe and form=="direct":
            for m in _DEIXIS.finditer(body):
                role="speaker" if m["first"] else "addressee"
                target=sp if m["first"] else ad
                # A discourse-generic 'you' isn't bound by the adjacent vocative.
                generic=not m["first"] and bool(_GENERIC.match(body,m.start()))
                bindings.append(dict(source_span=span(source,a+1+m.start(),a+1+m.end()),role=role,
                                     role_id=None if generic else target["role_id"],
                                     state="generic_or_unresolved" if generic else target["state"],
                                     identity_verified=False))
        questions=[]
        for role,target in (("speaker",sp),("addressee",ad)):
            if any(x["role"]==role and x["state"]!="generic_or_unresolved" for x in bindings):
                if not target["label"]:
                    questions.append(f"Who is the {role} in this turn?")
        turn=dict(id=turn_id,scene=scene,quote=span(source,a,b),speech_scope=scope,form=form,speaker=sp,
                  addressee=ad,bindings=bindings,questions=questions,following_tag=after if following_match and any(
                      after["start"]<=p["start"]<after["end"] for p in tags) else None,
                  prior_turn_id=last["id"] if carry and sp["state"]=="continuation_candidate" else None,
                  contextual_links=([linked["rule"]] if linked else [])+
                                   (["reciprocal_honorific"] if reciprocal else []),
                  verified=False,authority_inferred=False)
        turns.append(turn)
        last=turn
    return dict(state="candidate_evidence" if turns else "unsupported",items=turns,executable_candidates=[])
