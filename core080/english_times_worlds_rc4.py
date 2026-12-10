"""Review-only time and nonactual scenarios, anchored in bounded text frames."""
import re
from .paragraph_rc4 import rule

_ATTITUDE=re.compile(r"(?P<thing>(?i:my|our|his|her|the)\s+[a-z-]+),\s*"
                     r"which,\s*when\s+(?P<earlier>[^,;.!?]+),\s*"
                     r"(?:was|were)\s+(?P<old>[^,;.!?]+),\s*now,\s*"
                     r"(?P<later>[^,;.!?]+),\s*(?:became|is|are|felt)\s+(?P<new>[^,;.!?]+)",re.I)
_PAST=re.compile(r"(?P<count>[a-z-]+(?:[ -][a-z]+){0,2}|[0-9]{1,4})\s+years?\s+ago,?\s+(?P<event>[^.!?]+)",re.I)
_CENTURY=re.compile(r"At\s+the\s+(?P<part>(?:very\s+)?(?:beginning|end)|middle)\s+of\s+the\s+"
                    r"(?P<ordinal>[a-z-]+|[0-9]{1,2}(?:st|nd|rd|th))\s+century,?\s+(?P<event>[^.!?]+)",re.I)
_HEADER=re.compile(r"_?(?P<date>[0-9]{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December))_?\.?$",re.I)
_NARRATED_ARRIVAL=re.compile(r"(?i)\b(?:we|i)\s+(?:got\s+to|reached|arrived\s+at)\s+[A-Za-z][\w-]*")
_TENS={"twenty":20,"thirty":30,"forty":40,"fifty":50,"sixty":60,"seventy":70,"eighty":80,"ninety":90}
_UNITS={x:n for n,x in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
_DIRECT_REPORT=re.compile(
    r"(?P<speaker>(?:[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}|I))\s+told\s+"
    r"(?P<to>the\s+[a-z-]+|[A-Z][a-z]+)\s+that\s+if\s+(?P<gate>[^,;.!?]{2,110}?),?\s+"
    r"(?P<addressee>he|she|they)\s+(?:was|were)\s+to\s+(?P<action>[^;.!?]+)")
_CHAIN_REPORT=re.compile(
    r"(?P<speaker>I)\s+(?i:placed|stationed|posted)\s+(?P<to>a\s+[a-z-]+)\s+"
    r"(?P<post>[^,;.!?]+),\s+and\s+told\s+(?P<recipient>him|her|them)\s+to\s+"
    r"(?P<primary>[^,;.!?]+),\s+and\s+gave\s+(?P=recipient)\s+instructions\s+that\s+"
    r"if\s+(?P<gate>[^,;.!?]{2,110}?),?\s+(?P<addressee>he|she|they)\s+"
    r"(?:was|were)\s+to\s+(?P<action>[^;.!?]+)",re.I)
_REPORT_PAIR={"him":"he","her":"she","them":"they"}
_REVISION=re.compile(r"(?P<demonstrative>This)\s+was\s+(?P<assessment>[^,;.!?]{3,130}),\s*"
                     r"which\s+(?P<experiencer>I)\s+(?:should|would)\s+(?:wish|like)\s+to\s+"
                     r"(?P<result>correct|change|undo|avoid|repair)\s+if\s+"
                     r"(?P<inaccessible>I\s+were\s+to\s+[^;.!?]+)",re.I)
_NEGLECT=re.compile(r"(?i)\bI\s+(?:neglected|forgot|ignored|abandoned)\b[^;.!?]+")
_ELLIPTIC_NEGLECT=re.compile(r"(?i)\b(?:forget|neglect|ignore)\b[^;.!?]{1,130},\s*and\s+I,\s*"
                            r"(?:by\s+degrees,\s*)?(?P<neglected>my\s+[^;.!?]+)")
_GOAL=re.compile(r"(?P<actor>[^,;.!?]+?)\s+(?:needed|had)\s+to\s+(?P<event>[^,;.!?]+?)\s+at\s+"
                 r"(?P<window>(?:precisely|exactly)\s+the\s+right\s+time(?:\s+and\s+place)?)",re.I)
_BRANCH=re.compile(
    r"Too\s+(?P<choice>soon|early|late),\s+(?:and\s+)?(?P<outcome>[^,;.!?]{1,125}?\s+"
    r"(?:would\s+not|wouldn['’]t|would|could\s+not|couldn['’]t)\s+[^;.!?]+)",re.I)

def span(source,a,b):
    return dict(start=a,end=b,text=source[a:b])

def _number(raw):
    if raw.isdecimal():return int(raw) or None
    s=raw.casefold().replace("-"," ").split()
    if len(s)==1:return (_TENS.get(s[0]) or _UNITS.get(s[0])) or None
    if len(s)==2 and s[0] in _TENS and 1<=_UNITS.get(s[1],0)<=9:return _TENS[s[0]]+_UNITS[s[1]]
    return None

def _same(source,left,right):
    if left["context"]!="ordinary_text" or right["context"]!="ordinary_text":return False
    gap=source[left["source_span"]["end"]:right["source_span"]["start"]]
    return not gap.strip() and not re.search(r"\n\s*\n",gap)

def _body(node):
    p=node["source_span"]
    return p["text"].rstrip(".;!"),p["start"]

def _addressee_check(m):
    return ("recipient" not in m.groupdict() or
            _REPORT_PAIR[m["recipient"].casefold()]==m["addressee"].casefold())

def temporal_worlds(source,nodes):
    """Preserve narration time and hypothetical, conditional or reported scope.
    
    A partial date or relative time is not an absolute instant, and a branch
    is not evidence that its condition or outcome occurred.
    """
    items=[]
    for i,n in enumerate(nodes):
        text,a=_body(n)
        header=None
        if i and _same(source,nodes[i-1],n):
            hp=nodes[i-1]["source_span"]
            hm=_HEADER.fullmatch(hp["text"])
            if hm and (dash:=re.match(r"^_?(?:--|—)\s*",text)):
                header=span(source,hp["start"]+hm.start("date"),hp["start"]+hm.end("date"))
                a+=dash.end();text=text[dash.end():]
        if (n["kind"] in {"question","polite_question","example_question"}
                or text.endswith("?")):continue
        def loc(m,k,base=a):
            return span(source,base+m.start(k),base+m.end(k))
        def world(kind,*,reported=False,conditional=False,counterfactual=False,**fields):
            items.append(dict(kind=kind,context=n["context"],cue_span=n["source_span"],
                world=rule("prose_event_world",reported=reported,conditional=conditional,counterfactual=counterfactual),
                occurrence_verified=False,authority_inferred=False,**fields))
        if m:=_ATTITUDE.fullmatch(text):
            world("temporal_attitude",theme=loc(m,"thing"),
                  earlier=dict(anchor=loc(m,"earlier"),evaluation=loc(m,"old")),
                  later=dict(anchor=loc(m,"later"),evaluation=loc(m,"new")),
                  order="earlier_before_narrative_now")
        if (m:=_PAST.fullmatch(text)) and (count:=_number(m["count"])):
            contextual=[]
            for j in range(i-1,max(-1,i-5),-1):
                if not _same(source,nodes[j],nodes[j+1]):break
                if _NARRATED_ARRIVAL.search(_body(nodes[j])[0]):
                    contextual.append(nodes[j]["source_span"]);break
            world("relative_past",relation="before",count=count,unit="year",anchor_kind="narration_time",
                  supporting_story_context=contextual,event=loc(m,"event"),
                  anchor_date=None,event_date=None)
        if (m:=_CENTURY.fullmatch(text)) and (
                m["ordinal"].lower().endswith(("th","first","second","third")) or
                re.fullmatch(r"[0-9]+(?:st|nd|rd)",m["ordinal"],re.I)):
            world("century_bucket",calendar_scale="century",ordinal=loc(m,"ordinal"),
                  part=loc(m,"part"),event=loc(m,"event"),event_date=None)
        if (m:=_CHAIN_REPORT.fullmatch(text) or _DIRECT_REPORT.fullmatch(text)) and _addressee_check(m):
            world("reported_condition",reported=True,conditional=True,speaker=loc(m,"speaker"),
                  addressee=loc(m,"to"),condition=loc(m,"gate"),consequent=loc(m,"action"),
                  condition_observed=False,consequent_observed=False,
                  narration_date_mention=header, exact_date=None,
                  consequent_subject=loc(m,"addressee"),
                  consequent_subject_candidate=loc(m,"to") if "recipient" in m.groupdict() else None,
                  initial_instruction=loc(m,"primary") if "primary" in m.groupdict() else None)
        if m:=_REVISION.fullmatch(text):
            antecedent=None
            if i and _same(source,nodes[i-1],n):
                previous,pa=_body(nodes[i-1])
                if back:=_ELLIPTIC_NEGLECT.search(previous):
                    antecedent=span(source,pa+back.start("neglected"),pa+back.end("neglected"))
                elif back:=_NEGLECT.search(previous):
                    antecedent=span(source,pa+back.start(),pa+back.end())
            world("counterfactual_revision",counterfactual=True,conditional=True,
                  experiencer=loc(m,"experiencer"),condition=loc(m,"inaccessible"),
                  desired_change=loc(m,"result"),background_assessment=loc(m,"assessment"),
                  antecedent=antecedent,present_intent=False)
        if i+2<len(nodes) and (m:=_GOAL.fullmatch(text)):
            early,late=nodes[i+1:i+3]
            if _same(source,n,early) and _same(source,early,late):
                early_text,eb=_body(early);late_text,lb=_body(late)
                x,y=_BRANCH.fullmatch(early_text),_BRANCH.fullmatch(late_text)
                if x and y and x["choice"].lower() in {"soon","early"} and y["choice"].lower()=="late":
                    world("alternative_timing",counterfactual=True,conditional=True,
                          event=loc(m,"event"),actor=loc(m,"actor"),window=loc(m,"window"),
                          actual_branch=None,branches=[
                              dict(kind=key,cue=loc(hit,"choice",base),outcome=loc(hit,"outcome",base),occurrence_verified=False)
                              for key,hit,base in (("early",x,eb),("late",y,lb))])
    return dict(state="candidate_evidence" if items else "unsupported",items=items,executable_candidates=[])
