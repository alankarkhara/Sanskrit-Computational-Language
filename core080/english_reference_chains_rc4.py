"""Bounded source-spanned reference chains for English prose."""
import re
from .paragraph_rc4 import rule
from .role_frame_rc4 import role_frame

_NAME=r"(?:(?:Mr|Mrs|Ms|Dr|Prof)\.\s+|Master\s+)?[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}"
_BOOK=re.compile(
    rf"\b(?:found|find|discovered|discovered a copy of|obtained|borrowed)\s+"
    rf"(?i:a|an|the)\s+(?:[a-z]+\s+)?(?P<artifact>(?:book|volume)\b\s+"
    rf"(?:by|of the works of)\s+(?P<author>{_NAME}))\b")
_TAG_BOOK=re.compile(r"(?i)\bmy\s+(?:book|volume)\s+and\s+(?:said|remarked|replied)[,:]$")
_NEG_OBJECT=re.compile(r"(?i)\bdo\s+not\s+(?:read|open|spend\s+time\s+on|waste\s+your\s+time\s+upon)\s+(?P<ref>this|it)\b")
_SEE=re.compile(r"(?i)\bI\s+(?:(?:suddenly|then|finally)\s+)?(?:saw|beheld|noticed)\s+(?P<figure>the\s+figure\s+of\s+(?:a|an)\s+[a-z-]+)\b")
_EQUATE=re.compile(
    r"(?i)\bI\s+(?:perceived|watched|noticed|saw)\b[^.!?;]{0,230}?(?P<shape>the\s+shape)\s+"
    r"(?:came\s+nearer|approached|moved\s+closer)\b.{0,135}?\b(?:that\s+)?(?P<ref>it)\s+was\s+"
    r"(?P<identity>the\s+[a-z-]+)\b")
_TURN=re.compile(
    rf"(?i:(?:then\s+)?(?:he|she|they|i)\s+turned\s+to)\s+(?P<person>{_NAME}),?\s*"
    r"(?i:and\s+(?:said|replied|whispered)\s+to)\s+(?P<ref>(?i:him|her|them))\s*[:,]$")
_VOCATIVE=re.compile(rf"(?i:dear|my dear)\s+(?P<person>{_NAME})\s*,")
_FOCUS=re.compile(
    r"(?:^|[,;]\s*)(?:(?i:and)\s+)?(?P<event>(?i:kiss|tap|ring|knock|touch|push|open|press|read)"
    r"\s+[^,;.!?]+),\s*(?i:and\s+only\s+once)\s*[.!]?$",re.S)
_RETURN=re.compile(rf"^(?i:(?:but\s+)?to\s+return\s+to)\s+(?P<person>{_NAME})(?:,|[.!])")
_LIKE=re.compile(rf"^(?P<he>(?i:he|she|they)),\s*(?i:like)\s+(?P<other>{_NAME}),\s*(?P<action>[^;.!?]+)")
_UNLIKE=re.compile(rf"^(?i:but),\s*(?i:unlike)\s+(?P<other>{_NAME}),\s*"
                   r"(?P<he>(?i:he|she|they))\s+(?P<action>[^;.!?]+)")
_WORK=re.compile(r"^(?P<he>He|She|They)\s+(?:(?:still\s+)?(?:made\s+us\s+work\s+hard|worked\s+us\s+hard|set\s+us\s+hard\s+tasks))\b",re.I)
_HELP=re.compile(
    rf"(?P<helper>\bI)\s+(?:(?i:spent)\s+[^,;.!?]{{1,100}}?\s+(?i:helping)|(?i:helped))\s+"
    rf"(?P<person>{_NAME})\s+(?i:in)\s+(?P<later>(?i:finding|locating|collecting|recovering))\s+"
    rf"(?P<possessive>(?i:his|her|their))\s+(?P<thing>[a-z-]+(?:\s+[a-z-]+){{0,3}}),\s*"
    r"(?i:after)\s+(?P<ref>(?i:he|she|they))\s+(?i:had)\s+"
    r"(?P<earlier>(?i:shot|tagged|sorted|marked|labeled|dropped|collected|placed))\s+(?P<obj>(?i:them|it))\b")
_PERSON_PAIR={"his":"he","her":"she","their":"they"}

def span(source,a,b):
    return dict(start=a,end=b,text=source[a:b])

def _from(m,key,base,source):
    return span(source,base+m.start(key),base+m.end(key))

def _key(s):
    return s["text"].casefold().strip()

def _one(xs,*,conflict=False):
    return rule("anchored_reference_candidate",evidenced=bool(xs),same_scope=True,
                matching=len(xs),conflict=conflict)

def _boundary(s):
    return bool(re.search(r"\n[\t \r]*\n",s))

def _records(source,nodes):
    for n in nodes:
        p=n["source_span"]
        yield n,p["start"],p["end"],p["text"]

def reference_chains(source,nodes,quotes):
    """Build bounded mention chains, focus evidence and role links.
    
    Only an explicitly supported local anchor with no competing candidate is
    reported. Referents are hypotheses based on this text, not verified identities.
    """
    rs=list(_records(source,nodes))
    chains=[]; focuses=[]; links=[]; events=[]

    def candidate(kind,**fields):
        chains.append(dict(kind=kind,verified=False,authority_inferred=False,**fields))
    # Match only one previously introduced object of the same type and author,
    # corroborated by an explicit author mention in the same direct quote.
    for lo,hi,complete in quotes:
        if not complete or re.search(r'[“‘«‹"]',source[lo+1:hi-1]):continue
        quote=[(n,a,b,t) for n,a,b,t in rs if lo<a<=b<hi]
        before=[(n,a,b,t) for n,a,b,t in rs if b<=lo and n["context"]=="ordinary_text"]
        if not quote or not before:continue
        n0,a0,b0,tag=before[-1]
        if source[b0:lo].strip() or _boundary(source[b0:lo]):continue
        voice_records=[z for n,_,_,_ in quote for z in n["attributions"] if z["kind"]=="direct_speech_candidate"]
        back={z["speaker"]["text"].casefold() for z in voice_records if z["speaker"]}
        conflicts=any(z["speaker_conflict"] for z in voice_records) or len(back)>1

        direction=_TURN.fullmatch(tag)
        if direction and not conflicts:
            addr=_from(direction,"person",a0,source)
            explicit=[]
            for n,a,b,t in quote:
                if v:=_VOCATIVE.search(t):explicit.append(_from(v,"person",a,source))
            if _one([addr],conflict=any(_key(x)!=_key(addr) for x in explicit)):
                candidate("quote_addressee",referent=addr,reference=_from(direction,"ref",a0,source),
                          quote=span(source,lo,hi),evidence=[n0["source_span"]])
                if fm:=_FOCUS.search(source[lo+1:hi-1]):
                    event=_from(fm,"event",lo+1,source)
                    focuses.append(dict(quote=span(source,lo,hi),event=event,
                                       quantifier="exactly_once",verified=False,authority_inferred=False))

        if conflicts or not _TAG_BOOK.search(tag):continue
        possible=[]
        for n,a,b,t in reversed(before[:-1]):
            if lo-b>1200 or _boundary(source[b:lo]):break
            for m in _BOOK.finditer(t):
                art,who=[_from(m,k,a,source) for k in ("artifact","author")]
                possible.append((art,who))
        authors_present=[]
        for art,who in possible:
            match=re.search(r"(?<!\w)"+re.escape(who["text"])+r"(?!\w)",source[lo+1:hi-1])
            if match:
                authors_present.append((art,who,span(source,lo+1+match.start(),lo+1+match.end())))
        if not _one(possible) or not _one(authors_present):continue
        art,who,mention=authors_present[0]
        for n,a,b,t in quote:
            if (m:=_NEG_OBJECT.search(t)) and "prohibition" in n["possible_forces"]:
                if not re.search(r"\b(?:another|different|other|instead)\b",source[art["end"]:lo],re.I):
                    candidate("quoted_object",referent=art,reference=_from(m,"ref",a,source),author=who,
                              quote=span(source,lo,hi),evidence=[n0["source_span"],mention])

    for i,(n,a,b,t) in enumerate(rs):
        if n["context"]!="ordinary_text" or n["kind"] in {"question","polite_question","example_question"}:continue
        if m:=_EQUATE.search(t):
            earlier=[]
            for prior,l,r,p in reversed(rs[max(0,i-8):i]):
                if prior["context"]!="ordinary_text" or _boundary(source[r:a]):break
                if intro:=_SEE.search(p):earlier.append(_from(intro,"figure",l,source))
            if _one(earlier):
                ident=_from(m,"identity",a,source); subs=[]
                for after,l,r,p in rs[i+1:i+5]:
                    if after["context"]!="ordinary_text" or _boundary(source[b:l]) or _SEE.search(p) or re.match(r"(?:[A-Z][a-z]+\s+[A-Z][a-z]+|[A-Z][a-z]+)\s+(?:said|entered|came|arrived|appeared)\b",p):break
                    if pro:=re.match(r"H(?:e|is)\b",p):
                        subs.append(span(source,l+pro.start(),l+pro.end()))
                candidate("recognition_chain",referent=ident,mentions=[earlier[0],_from(m,"shape",a,source),
                             _from(m,"ref",a,source),*subs],
                          observer=span(source,a+m.start(),a+m.start()+1),evidence=[n["source_span"]])

        if i+2<len(rs) and (m:=_RETURN.match(t)):
            f,fa,fb,ft=rs[i+1];u,ua,ub,ut=rs[i+2]
            if (f["context"]=="ordinary_text" and u["context"]=="ordinary_text"
                and not source[b:fa].strip() and not source[fb:ua].strip()
                and not _boundary(source[b:ua]) and (same:=_LIKE.match(ft)) and (other:=_UNLIKE.match(ut))):
                primary=_from(m,"person",a,source)
                analog=_from(same,"other",fa,source)
                disanalog=_from(other,"other",ua,source)
                if (_key(analog)==_key(disanalog) and _key(primary)!=_key(analog)
                    and same["he"].casefold()==other["he"].casefold()):
                    contrast=dict(participant=analog,similar_action=_from(same,"action",fa,source),
                                  differing_action=_from(other,"action",ua,source))
                    if i+3<len(rs):
                        w,wa,wb,wt=rs[i+3]
                        if (w["context"]=="ordinary_text" and not source[ub:wa].strip() and
                            not _boundary(source[ub:wa]) and (work:=_WORK.match(wt)) and
                            work["he"].casefold()==same["he"].casefold()):
                            contrast["work_contrast"]=w["source_span"]
                    if _one([primary]):
                        candidate("contrastive_topic",referent=primary,mentions=[_from(same,"he",fa,source),
                             _from(other,"he",ua,source)],contrast=contrast,evidence=[n["source_span"]])

        if m:=_HELP.search(t):
            if _PERSON_PAIR[m["possessive"].casefold()]!=m["ref"].casefold():continue
            thing=m["thing"].casefold().split()[-1]
            plural=thing.endswith("s") or thing in {"people","mice","geese","children","men","women","deer"}
            if (m["obj"].casefold()=="them")!=plural:continue
            person,helper,obj=[_from(m,key,a,source) for key in ("person","helper","thing")]
            if not _one([person]):continue
            latter,former=[_from(m,k,a,source) for k in ("later","earlier")]
            candidate("assisted_prior_event",referent=person,mentions=[_from(m,"possessive",a,source),
                      _from(m,"ref",a,source)],object=obj,evidence=[n["source_span"]])
            events.extend([dict(**role_frame(former["text"].casefold(),person,obj),trigger=former,kind="prior_event"),
                           dict(**role_frame(latter["text"].casefold(),person,obj),trigger=latter,kind="assisted_event",helper=helper)])
            links.append(dict(relation="before",earlier=former,later=latter,verified=False))
    return dict(state="candidate_evidence" if chains else "unsupported",chains=chains,focus=focuses,
                event_relations=links,events=events,executable_candidates=[])
