"""Review-only, local argument and stance evidence from English prose."""
import re
from .paragraph_rc4 import rule

_CONTRAST=re.compile(r"\bnot\s+so\s+much\s+(?P<deemphasized>[^,;.!?]+),?\s+"
                     r"as\s+(?P<emphasis>[^,;.!?]+)",re.I)
_HOLDER=r"(?:(?:Dr|Mr|Mrs|Ms|Prof)\.\s+)?[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,4}"
_ATTR=re.compile(rf"(?i:I am aware that|I understand that)\s+(?P<holder>{_HOLDER})\s*"
                 r"(?:,\s*(?i:who)\s+[^,;.!?]+,\s*)?"
                 r"\s*(?i:believes|argues|maintains|claims)\s+that\s+(?P<content>.+)$")
_CLAIM_CONT=re.compile(r";\s*and\s+that\s+",re.I)
_REJECT=re.compile(r"^But\s+I\s+am\s+not\s+(?:at\s+all\s+)?(?:satisfied\s+with|convinced\s+by)"
                   r"\s+(?P<target>this\s+(?:theory|account|explanation|hypothesis))\b",re.I)
_SELF_NO=re.compile(r"^(?:I|we)\s+(?:think|believe)\s+not[.!]$",re.I)
_WHY=re.compile(r"^(?:for\s+)?why\b",re.I)
_PREMISE=re.compile(r"^If\s+(?P<premise>.+?),\s*why\s+should\s+(?:we|one)\s+doubt\s+"
                    r"that\s+(?P<claim>[^?]+)\?$",re.I)
_SUPPORT=re.compile(r"^The\s+(?P<point>theory\s+of\s+[^.!?]+)\s+seems\s+to\s+me\s+"
                    r"to\s+be\s+(?:in\s+itself\s+)?(?P<stance>probable|plausible|likely)\b",re.I)
_LIST_END=re.compile(r"^Compare\b.+\bwith\s+our\s+usual\s+judgments\b(?P<list>.+\band\s+so\s+on(?:\s+and\s+so\s+on)?)\.$",re.I)
_SAMPLING_CRITIQUE=re.compile(
    r"^All\s+these\s+are\s+generalizations\s+drawn\s+from\s+samples,\s*"
    r"but\s+the\s+samples\s+are\s+selected\s+by\s+a\s+method\s+that\b[^.!?]*\b(?<!not\s)"
    r"(?:unsound|unrepresentative|biased)\b",re.I)
_PREJUDICE=re.compile(r"^The\s+tendency\b[^.!?]{5,220}\b(?:sample|example)\b[^.!?]{1,150}"
                      r"\b(?:prejudices|preconceptions|assumptions)\b",re.I)
_FINITE=re.compile(r"\b(?:am|is|are|was|were|has|have|had|will|would|should|must|can|"
                   r"arrived|left|went|happened|stopped|changed|stayed|moved|said|reported)\b",re.I)

def span(s,a,b):
    return dict(start=a,end=b,text=s[a:b])

def _gap_boundary(gap):
    return bool(re.search(r"\n[\r\t ]*\n",gap))

def _units(source,nodes):
    """Recover sentence-scale argument units without losing inline quoted terms."""
    out=[];current=[]
    for n in nodes:
        p=n["source_span"]
        if current:
            e=current[-1]["source_span"]["end"]
            if _gap_boundary(source[e:p["start"]]):
                out.append(current);current=[]
        current.append(n)
        # Semicolons and short inline mentions do not end a unit.
        if p["text"][-1:] in ".!?":
            out.append(current);current=[]
    if current:out.append(current)
    return [(span(source,g[0]["source_span"]["start"],g[-1]["source_span"]["end"]),
             "mixed" if len({n["context"] for n in g})>1 else g[0]["context"]) for g in out]

def _same(source,units,i,j,*,mixed=False):
    for k in range(i,j):
        a,ac=units[k];b,bc=units[k+1]
        gap=source[a["end"]:b["start"]]
        if gap.strip() or _gap_boundary(gap):return False
        allowed={"ordinary_text","mixed"} if mixed else {"ordinary_text"}
        if ac not in allowed or bc not in allowed:return False
    return True

def _trim(s,a,b):
    while a<b and (s[a].isspace() or s[a] in ",;"):a+=1
    while a<b and (s[b-1].isspace() or s[b-1] in ",;"):b-=1
    return span(s,a,b)

def support(source,nodes):
    """Return supported attribution, stance and rhetorical relationships.
    
    The result describes an author's presentation, not whether the argument
    is valid or whether any resulting claim is true.
    """
    units=_units(source,nodes); findings=[]
    for i,(u,context) in enumerate(units):
        if context!="ordinary_text":continue
        a,b,t=u["start"],u["end"],u["text"]
        def loc(m,k,base=a):
            return _trim(source,base+m.start(k),base+m.end(k))
        def emit(kind,**fields):
            findings.append(dict(kind=kind,cue_span=u,claim_verified=False,authority_inferred=False,**fields))
        if t[-1:]!="?" and ((m:=_CONTRAST.search(t)) and not re.search(r"\b(?:deny|denied|reject|rejected|whether)\b",t[:m.start()],re.I)):
            emit("contrastive_framing",deemphasized=loc(m,"deemphasized"),emphasized=loc(m,"emphasis"),
                 relation="not_primarily_x_but_rather_y")
        if (m:=_ATTR.fullmatch(t.rstrip("."))) and i+1<len(units) and _same(source,units,i,i+1):
            after=units[i+1][0]
            if reject:=_REJECT.match(after["text"]):
                start=a+m.start("content");end=a+m.end("content");parts=[]
                for divider in _CLAIM_CONT.finditer(source[start:end]):
                    # Split against the original content start, not an advanced relative offset.
                    parts.append((divider.start(),divider.end()))
                claims=[];pos=start
                for p,q in parts:
                    claims.append(_trim(source,pos,start+p));pos=start+q
                claims.append(_trim(source,pos,end))
                emit("attribution_with_disagreement",claim_holder=loc(m,"holder"),claims=claims,
                     author_stance="does_not_endorse",opposition=loc(reject,"target",after["start"]))
        if t.endswith("?") and i+3<len(units) and _same(source,units,i,i+3) and _SELF_NO.fullmatch(units[i+1][0]["text"]):
            run=[]
            for j in range(i+2,len(units)):
                w=units[j][0]
                if not _same(source,units,j-1,j) or not _WHY.match(w["text"]) or not w["text"].endswith("?"):break
                run.append(w)
            if rule("argument_question_usage",answer_evidenced=True,supporting_run=len(run)>=2,quoted=False)=="argumentative":
                emit("rhetorical_rejection_chain",proposal=u,author_answer=units[i+1][0],
                     force="challenge_to_proposal",supporting_questions=run)
        if m:=_PREMISE.fullmatch(t):
            run=[];ending=None;claim_end=None
            for j in range(i+1,min(len(units),i+7)):
                if not _same(source,units,j-1,j):break
                w=units[j][0]
                if w["text"].endswith("?"):
                    run.append(w)
                elif found:=_SUPPORT.match(w["text"]):
                    ending=w;claim_end=found;break
            if rule("argument_question_usage",answer_evidenced=bool(ending),supporting_run=bool(run),quoted=False)=="argumentative":
                emit("rhetorical_conditional_support",premise=loc(m,"premise"),
                     premise_world="hypothetical_argument_not_verified",claim=loc(m,"claim"),
                     supporting_questions=run,author_conclusion=ending,
                     stance=loc(claim_end,"stance",ending["start"]),force="supports_plausibility")
        if (m:=_LIST_END.fullmatch(t)) and i+3<len(units) and _same(source,units,i,i+1):
            critique=units[i+1][0]
            if _SAMPLING_CRITIQUE.match(critique["text"]) and not re.search(r"\b(?:not|never)\s+(?:wholly\s+)?(?:unsound|unrepresentative|biased)",critique["text"],re.I):
                found_q=None;extension=None
                for j in range(i+2,min(len(units),i+7)):
                    if not _same(source,units,j-1,j,mixed=True):break
                    w=units[j][0]
                    if re.match(r"How many\b",w["text"],re.I) and w["text"].endswith("?"):found_q=w
                    elif found_q and _PREJUDICE.match(w["text"]):
                        extension=w;break
                if extension:
                    emit("criticized_examples",examples=loc(m,"list"),author_stance="examples_not_endorsed",
                         criticism=critique,illustrative_question=found_q,continuing_argument=extension)
    if 5<=len(units)<=20 and _same(source,units,0,len(units)-1):
        first=units[0][0]
        if (head:=re.match(r"(?P<title>[A-Z][A-Za-z -]{2,65}):\s+",first["text"])) and not _FINITE.search(first["text"][head.end():]):
            entries=[u for u,k in units[1:]]
            if sum(bool(re.search(r"\b(?:on|of|under|levels?|choice|caused)\b",p["text"],re.I)) for p in entries)>=2 and all(1<=len(p["text"].split())<=27 and not _FINITE.search(p["text"])
                               and p["text"][-1:]=="." for p in entries):
                findings.append(dict(kind="synopsis",cue_span=first,title=loc(head,"title",first["start"]),
                     entries=entries,force="outline_not_full_argument",claim_verified=False,authority_inferred=False))
    return dict(state="candidate_evidence" if findings else "unsupported",items=findings,executable_candidates=[])
