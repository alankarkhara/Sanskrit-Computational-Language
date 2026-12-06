"""Non-executing English clause interpretation with evidential source spans."""
from hashlib import sha256
import re
import unicodedata

from .grounded089 import canonical
from .english_reference_rc4 import analyze_evidence
from .english_rule_scope_rc4 import normative_evidence
from .english_reference_chains_rc4 import reference_chains
from .english_times_worlds_rc4 import temporal_worlds
from .english_arguments_rc4 import support as argument_evidence
from .english_explanations_rc4 import explanations as explanatory_evidence
from .english_composition_rc4 import reporting_subject, structures as composition_evidence
from .english_relations_rc4 import nominal_alternatives, inferential_must, discourse_relations
from .english_speech_rc4 import tag as speech_tag, needs_referent, is_third_person_reference
from .english_speaker_reference_rc4 import speaker_references
from .english_scene_turns_rc4 import scene_turns
from .paragraph_rc4 import digest, rule

SCHEMA="scl.clause-interpretation.rc4/20"
MAX_TEXT=4096
MAX_SEGMENTS=72
_ERROR=(ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError)
_PAIRS={'"':'"',"'":"'",'“':'”',"‘":"’","«":"»","‹":"›"}
_CLOSERS=set(_PAIRS.values())-set(_PAIRS)
_JOINERS={"'","’"}
_SPACED_CLITIC=re.compile(r"(?:ll|re|ve|d|m|s|t)\b",re.I)
_CLITIC_HOST=re.compile(r"\b(?:I|you|he|she|it|we|they|there|that|who|what|don|won|can|isn|didn|hasn)(?:[ \t]{1,8}|[ \t]{0,4}\r?\n[ \t]{0,4})$",re.I)
_ABBR=re.compile(r"(?i)\b(?:(?:mr|mrs|ms|dr|prof|sr|jr|vs|etc|fig|no|subpart)\.|(?:[ap]\.m|e\.g|i\.e)\.|(?:[A-Z]\.[ \t]*){1,}[A-Z]\.)")
_DELIMS=".!?;"
# Surface frames are bounded English evidence. No frame marks a fact verified,
# resolves an actor ID, or copies prose into the existing executable grammar.
_VERBS=r"notify|transfer|read|review|protect|secure|preserve|give|share|send|open|copy|select|change|reduce|propose|include|use|ask|delete|archive|mark|approve|retain|return|proceed|merge|disseminate|submit|provide|wait|report|store|receive|write|repeat|prepare|contact|edit|process|display|move|close|call"
_MODAL=re.compile(r"\b(?P<modal>must(?:\s+not)?|should(?:\s+not)?|shall(?:\s+not)?|need\s+not|may(?:\s+not)?|can(?:not|\s+not)?|could(?:\s+not)?|would(?:\s+not)?|will(?:\s+not)?)\b",re.I)
_FORCE={
    "must":["obligation"],"shall":["obligation"],"must not":["prohibition"],"shall not":["prohibition"],
    "should":["recommendation","expectation"],"should not":["negative_recommendation","negative_expectation"],
    "need not":["absence_of_obligation"],"may":["permission","possibility"],"may not":["prohibition","negative_possibility"],
    "can":["capability","permission"],"cannot":["inability","prohibition"],"can not":["inability","prohibition"],
    "could":["possibility","capability"],"could not":["negative_possibility","inability"],
    "would":["modal_prediction","hypothetical"],"would not":["negative_modal_prediction","hypothetical"],
    "will":["future_report"],"will not":["negative_future_report"],
}
_CONDITION=re.compile(r"^(?P<lead>only\s+if|if|unless|when|once|while|after|before|provided\s+that)\s+",re.I)
_COND_KIND={"if":"condition","only if":"necessary_condition","unless":"exception_condition","when":"event_condition",
            "once":"after_event","while":"duration_overlap","after":"after_event","before":"before_event","provided that":"condition"}
_DURATION=re.compile(r"\bwithin\s+(?P<count>[1-9][0-9]{0,4})\s+(?P<unit>minutes?|hours?|days?|weeks?)\s+(?P<rel>after|of)\s+(?P<event>[^,;.!?]{1,160})",re.I)
_TRAILER=re.compile(r"\b(?P<link>only\s+if|unless|until)\s+(?P<gate>[^,;.!?]{1,220})[,.!?]?$",re.I)
_DIRECTIVE=re.compile(rf"^(?:(?:please|then)\s+)*(?P<negative>do\s+not\s+)?(?P<verb>{_VERBS})\b(?:\s+(?P<tail>.+))?$",re.I)
_INVOKE=re.compile(rf"^(?:(?:please|then)\s+)*have\s+(?P<actor>[A-Za-z][A-Za-z0-9_-]*(?:\s+[A-Za-z][A-Za-z0-9_-]*){{0,3}}?)\s+(?P<verb>{_VERBS})\b(?:\s+(?P<tail>.+))?$",re.I)
_POLITE=re.compile(rf"^(?:could|would|can)\s+you\s+(?P<verb>{_VERBS})\b(?:\s+(?P<tail>.+))?$",re.I)
_EVENTLINK=re.compile(r"\b(?P<q>all|every|each|only|none|any|at least|at most)\b",re.I)
_EXAMPLE=re.compile(r"^(?:for example|example|for instance)\s*[:,]\s*",re.I)
_PRONOUNS=re.compile(r"\b(?:she|he|her|him|they|them|it|its|this|that|these|those)\b",re.I)
_COORD=re.compile(rf"\b(?:and|or)\s+(?:then\s+)?(?:(?:have\s+[A-Za-z][A-Za-z0-9_-]*|must|should)\s+)?(?:{_VERBS})\b",re.I)

_DAY_PART = re.compile(
    r"\b(?:(?P<qualifier>early|late)\s+)?(?:the\s+)?(?:next|following)\s+"
    r"(?P<part>morning|afternoon|evening|night)\b", re.I)
# Previous-clause anchors require explicit date-like evidence in the immediately
# adjacent assertion. An arbitrary prior clause is not a reference date.
_DATE_CUE = re.compile(
    r"\b(?:on\s+(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)"
    r"|[0-9]{4}-[0-9]{2}-[0-9]{2})\b", re.I)
_GRANT_POLICY = re.compile(
    r"^(?:a\s+\w+|people|users?|\w+)\s+(?:keeps?|retains?)\s+(?:the\s+)?"
    r"(?P<rank>highest\s+(?:permission|level\s+of\s+access))\b"
    r"[^:;.!?]{0,80}?\b(?P<sources>(?:through|across|from)\s+(?:any|all|every)\s+sources?)"
    r"\b(?:\s*:\s*(?P<list>[^;.!?]+))?", re.I)
_GRANT_CONTRAST = re.compile(
    r"^changing\s+(?P<direct>(?:[\w'’]+\s+)?direct\s+permission)\s+to\s+"
    r"(?P<low>(?:can\s+)?view)\s+(?:doesn['’]t|does\s+not)\s+"
    r"(?:stop|prevent)\s+(?:them|the\s+user)\s+from\s+editing\s+if\s+"
    r"(?P<other>(?:an?\s+|the\s+)?(?:shared\s+)?(?:link|group))\s+still\s+"
    r"(?:gives|grants)\s+(?:them\s+)?(?P<high>(?:can\s+)?edit)$", re.I)

_VOCATIVE=re.compile(r"^(?:(?i:my dear|dear)\s+)?(?P<addressee>[A-Z][a-z]+"
                     r"(?:[ \t]+[A-Z][a-z]+){0,2}),\s+")
_POWER_PREDICATE=re.compile(r"\s+(?P<predicate>have\s+(?:the\s+)?power\s+to\s+[a-z][\w-]*)\b",re.I)
_ATTITUDE=re.compile(
    r"\b(?P<holder>[A-Z][A-Za-z'-]*|(?i:he|she|they|we|i))\s+"
    r"(?:(?i:sincerely|firmly|strongly|truly)\s+)?"
    r"(?P<verb>(?i:hopes?|believes?|supposes?|suspects?|said|stated|reported|wrote))"
    r"(?:\s*,\s*|\s+)(?i:that)\s+(?P<claim>[^;.!?]+)")
_SPEECH_PRE=re.compile(r"^(?:(?i:then)\s+)?(?P<speaker>(?i:my (?:father|mother|uncle|aunt|brother|sister|friend|teacher)|the [\w'-]+)|"
                      r"[A-Z][\w'-]*|[Ii]|[Hh]e|[Ss]he|[Tt]hey)\s+"
                      r"(?:(?:(?![.!?;:]).){1,150}(?:,\s*|\s+)and\s+)?"
                      r"(?i:said|asked|replied|added|remarked|answered)"
                      r"(?:\s+(?i:to)\s+(?P<to>[\w'-]+(?:\s+[A-Z][\w'-]+){0,2}))?\s*[:,]\s*$")
_SPEECH_POST=re.compile(r"^(?:(?i:then)\s+)?(?P<speaker>(?i:my (?:father|mother|uncle|aunt|brother|sister|friend|teacher)|the [\w'-]+)|"
                       r"[A-Z][\w'-]*|[Ii]|[Hh]e|[Ss]he|[Tt]hey)\s+"
                       r"(?i:said|asked|replied|added|remarked|answered)\b")

def _marks(source,a,b, wanted):
    """Top-level delimiters: balanced parentheticals are clause-internal."""
    opens={'(':')','[':']','{':'}'}; stack=[]
    for i in range(a,b):
        c=source[i]
        if c in opens:
            stack.append(opens[c])
        elif stack and c==stack[-1]:
            stack.pop()
        elif not stack and c in wanted:
            yield i

def _leading_scope(source,base,working):
    lead=_CONDITION.match(working)
    if not lead:return None
    end=base+len(working)
    commas=list(_marks(source,base+lead.end(),end,','))[:10]
    if not commas:return None
    start=base+lead.end()
    if not 0<commas[0]-start<=500:return None
    edge_kind=_COND_KIND[" ".join(lead["lead"].lower().split())]
    nominal=nominal_alternatives(source[start:end])
    if nominal:
        def nspan(key):
            return span(source,start+nominal.start(key),start+nominal.end(key))
        main=(start+nominal.start("main"),start+nominal.end("main"))
        ca,cb=trim(source,start,main[0]-1)
        if source[cb-1:cb]==",":cb-=1
        return dict(uncertain=False,kind=edge_kind,
                    cue=span(source,base+lead.start("lead"),base+lead.end("lead")),
                    condition=span(source,ca,cb),main=main,connective="any",
                    arms=[nspan(f"choice{i}") for i in range(1,4)],
                    operand_kind="shared_nominal_head",category=nspan("category"))
    # Treat commas as candidate boundaries. In the bounded serial frame a
    # coordinator explicitly marks the last arm, before the matrix clause.
    serial=[]
    for i,(lo,hi) in enumerate(zip(commas,commas[1:])):
        aa,bb=trim(source,lo+1,hi)
        c=re.match(r"(?i)(and|or)\s+",source[aa:bb])
        if c:serial.append((i,aa+c.end(),bb,c[1].lower()))
    nested=re.search(r"(?i)\S\s+(?:i|he|she|we|they|you)\s+(?:noticed|realized|found|find|saw|heard|thought)\b",
                     source[start:commas[0]])
    if serial and any(_DIRECTIVE.fullmatch(source[l+1:r].strip()) or
                      re.match(r"(?i)^\s*then\b",source[l+1:r])
                      for l,r in zip(commas[:serial[0][0]],commas[1:serial[0][0]+1])):
        # An overt imperative before the coordinator points to coordination
        # of the consequent, not another branch of the antecedent.
        serial=[]
    if len(serial)>1:
        first=serial[0][0]+1
        text=source[commas[first]+1:].split(",",1)[0].strip()
        if (_DIRECTIVE.fullmatch(text)
                or re.match(r"(?i)^(?:he|she|it|they|we|you|i)\s+(?:was|were|is|are|must|shall|will|would)\b",text)):
            # Later coordinators belong to an overt matrix clause, not
            # another branch of the antecedent.
            serial=serial[:1]
    if len(serial)>1 or nested:
        return dict(uncertain=True,candidates=[span(source,*trim(source,start,j)) for j in commas
                                               if j>start and trim(source,start,j)[0]<trim(source,start,j)[1]])
    split=commas[0]; coord=None; arms=[]
    if len(serial)==1:
        i,a,b,join=serial[0]
        bounds=[trim(source,l,r) for l,r in zip([start]+[x+1 for x in commas[:i]],commas[:i+1])]
        bounds.append((a,b))
        if all(l<r and any(ch.isalnum() for ch in source[l:r]) for l,r in bounds):
            split=commas[i+1]; coord="any" if join=="or" else "all"
            arms=[span(source,l,r) for l,r in bounds]
    ma,mb=trim(source,split+1,end)
    if ma>=mb:return None
    cond_a,cond_b=trim(source,start,split)
    if cond_a>=cond_b:return None
    return dict(uncertain=False,kind=edge_kind,
                cue=span(source,base+lead.start("lead"),base+lead.end("lead")),
                condition=span(source,cond_a,cond_b),main=(ma,mb),
                connective=coord,arms=arms)

def _modal_reading(working, match):
    form=" ".join(match["modal"].lower().split())
    if form=="must" and (target:=inferential_must(working,match)):
        return ["epistemic_inference"],target
    if form in ("shall","shall not"):
        pred=_POWER_PREDICATE.match(working,match.end())
        if pred:return (["power_denied" if form=="shall not" else "power_conferred"],pred.span("predicate"))
    return _FORCE[form],None

def _attribution_pass(source,nodes,quotes):
    """Associate adjacent speech tags with a quotation without resolving identity."""
    for a,b,closed in quotes:
        prev=next((n for n in reversed(nodes) if n["source_span"]["end"]<=a),None)
        after=next((n for n in nodes if n["source_span"]["start"]>=b),None) if closed else None
        observed=[]
        for node,pat,bound in ((prev,_SPEECH_PRE,a),(after,_SPEECH_POST,b)):
            if not node:continue
            p=node["source_span"]
            if pat is _SPEECH_PRE and source[p["end"]:a].strip():continue
            if pat is _SPEECH_POST:
                gap=source[bound:p["start"]]
                if not re.fullmatch(r"[\s,]*",gap) or re.search(r"\n\s*\n",gap):continue
            if pat is _SPEECH_POST and source[b-2:b-1] not in {",","!","?"}:continue
            if node["context"]!="ordinary_text":continue
            alternative=reporting_subject(p["text"],postposed=pat is _SPEECH_POST)
            m=alternative or pat.match(p["text"]) or speech_tag(
                p["text"],postposed=pat is _SPEECH_POST)
            if m and m["speaker"].casefold() in {"when","while","once","after","before","if","although","because","though"}:
                m=None
            if m:
                def witness(key):
                    return span(source,p["start"]+m.start(key),p["start"]+m.end(key))
                observed.append((witness("speaker"),witness("to") if m.groupdict().get("to") else None))
        distinct={a["text"].casefold() for a,_ in observed}
        matched=observed[0] if len(distinct)==1 else None
        speaker_conflict=len(distinct)>1
        body=source[a+1:b-1]
        safe_scope=closed and not re.search(r'[“‘«‹"]',body) and not _quotes(body)[0]
        for node in nodes:
            p=node["source_span"]
            if node["context"]!="quoted_data" or not (a<p["start"]<=p["end"]<=b):continue
            voc=next((x["span"] for x in node["cues"] if x["type"]=="vocative"),None)
            if not (matched or voc or speaker_conflict):continue
            speaker,target=matched or (None,None)
            # A role label is not a name, even if it is the unique syntactic subject.
            descriptive=speaker if speaker and needs_referent(speaker["text"]) else None
            if descriptive:speaker=None
            choices=[x for x in (target,voc) if x]
            conflict=len({x["text"].casefold() for x in choices})>1
            node["attributions"].append(dict(kind="direct_speech_candidate",speaker=speaker,
                 addressee_candidates=choices,addressee_conflict=conflict,proposition=p,verified=False,
                 speaker_candidates=[x for x,_ in observed],speaker_conflict=speaker_conflict,
                 direct_scope_complete=safe_scope))
            if descriptive:
                node["questions"].append("Who does the speech-tag description refer to?")
            if speaker and is_third_person_reference(speaker["text"]):
                node["questions"].append("Who is the person referred to by the speech-tag pronoun?")
            if conflict:node["questions"].append("The speech tag and vocative name different addressees; which is intended?")

_FIRST_SUBJECT=re.compile(r"(?P<pronoun>I|[Ww]e)(?=\s+[^\s,;.!?]|['’](?:m|ve|d|re|ll)\b)")
_PROPER_NAME=re.compile(r"(?:[A-Z][a-z]+)(?:[ -][A-Z][a-z]+){0,2}$")
_DEICTIC=frozenset({"I","We","You","He","She","They","It","This","That","Someone","Nobody","Everyone"})

def _first_person_pass(source,nodes):
    """Apply the SCL speaker-scope rule to supported clause-initial I and we."""
    for n in nodes:
        span_=n["source_span"]
        a,b=span_["start"],span_["end"]
        hit=_FIRST_SUBJECT.match(source,a,b)
        if not hit:continue
        pronoun=span(source,hit.start("pronoun"),hit.end("pronoun"))
        quoted=n["context"]=="quoted_data"
        evidence=[p for p in n["attributions"] if p["kind"]=="direct_speech_candidate"]
        names={}
        if quoted and len(evidence)==1 and evidence[0]["direct_scope_complete"] and not evidence[0]["speaker_conflict"]:
            candidate=evidence[0]["speaker"]
            if candidate and _PROPER_NAME.fullmatch(candidate["text"]) and candidate["text"] not in _DEICTIC:
                names[candidate["text"]]=candidate
        singular=pronoun["text"]=="I"
        state=rule("first_person_reference",quoted=quoted,scope_explicit=len(names)>0,
                   speaker_count=len(names),singular=singular)
        n["person_references"].append(dict(rule="first_person_reference",pronoun=pronoun,
            state=state,speaker_candidate=next(iter(names.values()),None),
            identity_verified=False,remaining_members_unknown=not singular))

_SCALAR=re.compile(r"^(?:[^,;:]{1,120}?)\b(?:is|was|are|were)\s+"
                   r"(?P<cue>not\s+a\s+little\s+due\s+to)\s+(?P<object>[^;:.!?]+)$",re.I)
_REFERENCE=re.compile(r"^(?P<cue>see\s+also)\s+(?P<object>(?:the\s+)?(?:histor(?:y|ies)|bibliograph(?:y|ies)|"
                      r"editions?|works?|essays?|collections?)\b.+)$",re.I|re.S)
_UNCERTAINTY=re.compile(r"^(?P<issue>why\s+[^,;!?]+),\s+(?P<holder>I|we)\s+"
                        r"(?P<limit>do\s+not\s+know|cannot\s+say),\s+but\s+"
                        r"(?P<cue>suppose|suspect|guess)\s+(?:that\s+)?(?P<object>[^;!?]+)$",re.I)
_SELF_ANSWER=re.compile(r"^(?:I|we)\s+(?:think|believe)\s+(?:not|so)[.!]?$",re.I)

def _discourse_cues(source,base,working):
    def e(m,key):
        return span(source,base+m.start(key),base+m.end(key))
    m=_SCALAR.fullmatch(working)
    if m and not re.match(r"(?i)^(?:if|unless|whether|when|suppose)\b",working):
        return [dict(type="scalar_litotes",span=e(m,"cue"),target=e(m,"object"),
                     reading="substantial_contributor_in_text",verified=False)]
    m=_REFERENCE.fullmatch(working)
    if m:
        return [dict(type="bibliographic_cross_reference",span=e(m,"cue"),target=e(m,"object"),
                     reading="citation_direction_in_text",verified=False)]
    m=_UNCERTAINTY.fullmatch(working)
    if m:
        return [dict(type="explicit_supposition",span=e(m,"cue"),target=e(m,"object"),holder=e(m,"holder"),
                     question=e(m,"issue"),limit=e(m,"limit"),verified=False)]
    return []

def _self_answer_pass(source,nodes):
    for left,right in zip(nodes,nodes[1:]):
        if left["context"]!="ordinary_text" or right["context"]!="ordinary_text":continue
        if left["kind"]!="question":continue
        a,b=left["source_span"],right["source_span"]
        if source[a["end"]:b["start"]].strip() or not _SELF_ANSWER.fullmatch(b["text"]):continue
        right["cues"].append(dict(type="self_answer_candidate",span=b,
                                  target=span(source,b["start"],b["end"]-int(b["text"][-1] in ".!")),
                                  question=a,verified=False))
        if "rhetorical_or_dialogic_question" not in left["possible_forces"]:
            left["possible_forces"].append("rhetorical_or_dialogic_question")

def _grant_cues(source, base, body):
    # These are claims in the input, not an authorization policy evaluator.
    def e(match,key):
        return span(source,base+match.start(key),base+match.end(key))
    m=_GRANT_POLICY.match(body)
    if m and (m.end()==len(body) or not body[m.end():].strip()):
        return [dict(type="grant_precedence_relation", relation="highest_stated_across_sources",
                     ranking=e(m,"rank"), scope=e(m,"sources"),
                     listed_sources=e(m,"list") if m["list"] else None, verified=False)]
    m=_GRANT_CONTRAST.fullmatch(body)
    if m:
        return [dict(type="grant_contrast", relation="conditional_edit_retained",
                     changed_source=e(m,"direct"), changed_level=e(m,"low"),
                     remaining_source=e(m,"other"), remaining_level=e(m,"high"),
                     stated_effective_level="edit", verified=False)]
    return []

def _relative_times(source, nodes):
    for i,node in enumerate(nodes):
        a,b=node["source_span"]["start"],node["source_span"]["end"]
        for m in _DAY_PART.finditer(source,a,b):
            # A standalone quoted expression may be an example of wording, not
            # a temporal use. Cross-quote context cannot supply reference time.
            if node["context"]=="quoted_data" and not any(
                    c.isalnum() for c in source[a:m.start()]+source[m.end():b]):
                continue
            anchors=[]
            for edge in node["condition_edges"]:
                if (edge["kind"] in {"event_condition","after_event"}
                        and edge["condition"]["end"]<m.start()):
                    anchors.append(edge["condition"])
            if not anchors and i and node["context"]=="ordinary_text":
                prev=nodes[i-1]; prior=prev["source_span"]
                if (prev["context"]=="ordinary_text" and prev["kind"]=="assertion_candidate"
                        and not source[prior["end"]:a].strip()
                        and "\n\n" not in source[prior["end"]:a]
                        and _DATE_CUE.search(prior["text"])):
                    l,r=trim(source,prior["start"],prior["end"]-int(prior["text"][-1] in _DELIMS))
                    anchors.append(span(source,l,r))
            node["relative_times"].append(dict(
                source_span=span(source,m.start(),m.end()), relation="following_day_part",
                day_part=m["part"].lower(),
                qualifier=m["qualifier"].lower() if m["qualifier"] else None,
                anchor_candidates=anchors,
                timestamp=None, verified=False))
            if not anchors:
                node["questions"].append("Relative to which event or date is this day-part?")
            node["questions"].append(
                "If an exact time is needed, what date, local time or defined window, and time zone apply?")

def span(source,a,b):
    return dict(start=a,end=b,text=source[a:b])

def trim(source,a,b):
    while a<b and source[a].isspace():a+=1
    while b>a and source[b-1].isspace():b-=1
    return a,b

def _isword(c):
    return bool(c) and (c.isalnum() or unicodedata.category(c).startswith("M"))

def _quotes(source):
    """Token-level quotes. An open excerpt ends with a flagged fragment."""
    stack=[];ranges=[];issues=[]
    for i,c in enumerate(source):
        prev=source[i-1] if i else ""
        nxt=source[i+1] if i+1<len(source) else ""
        if c in _JOINERS:
            if _isword(prev) and _isword(nxt):
                continue
            # Some editions separate an enclitic with typography/OCR spaces.
            # Interpret it lexically without altering source offsets. A
            # balanced quoted token like 's' is not a clitic.
            if prev and prev in " \t\r\n":
                m=_SPACED_CLITIC.match(source,i+1)
                if (m and _CLITIC_HOST.search(source[max(0,i-25):i])
                        and source[m.end():m.end()+1] not in {"'", "’"}):
                    continue
        if stack and stack[-1][0]==c:
            _,a=stack.pop()
            if not stack:ranges.append((a,i+1,True))
        elif c in _PAIRS:
            if c=="'" and _isword(prev) and not _isword(nxt):continue
            stack.append((_PAIRS[c],i))
        elif c in _CLOSERS:
            if c=="’" and _isword(prev):continue
            issues.append(dict(code="unmatched_quote_closer",span=span(source,i,i+1)))
    if stack:
        a=stack[0][1];ranges.append((a,len(source),False))
        issues.append(dict(code="quote_continues_beyond_excerpt",span=span(source,a,len(source))))
    return ranges,issues

def _segments(source,a,b):
    hidden={i for m in _ABBR.finditer(source,a,b) for i in range(m.start(),m.end()) if source[i]=="."}
    start=a
    for i in _marks(source,a,b,_DELIMS):
        c=source[i]
        if i in hidden:continue
        if c=="." and i+1<b and (source[i+1]=="." or
                                      i>0 and source[i-1].isdecimal() and source[i+1].isdecimal()):
            continue
        l,r=trim(source,start,i+1)
        if l<r and any(x.isalnum() for x in source[l:r]):yield l,r
        start=i+1
    l,r=trim(source,start,b)
    if l<r and any(x.isalnum() for x in source[l:r]):yield l,r

def _node(source,a,b,quoted=False,example=False):
    raw=source[a:b]
    final=raw[-1]
    end=b-1 if final in _DELIMS else b
    body=source[a:end].rstrip()
    example_prefix=_EXAMPLE.match(body)
    base=a+example_prefix.end() if example_prefix else a
    working=source[base:end].rstrip()
    conditions=[];evidence=[]; roles=[]; questions=[]; alternatives=[]

    attributions=[]
    cond=_leading_scope(source,base,working)
    if cond and cond["uncertain"]:
        evidence.append(dict(type="condition_attachment_uncertain",candidate_antecedents=cond["candidates"]))
        questions.append("Where does the leading condition end?")
    if cond and not cond["uncertain"]:
        ma,mb=cond["main"]
        main_text=source[ma:mb]
        domains=[span(source,ma,mb)]
        c=_COORD.search(main_text)
        if c:
            part=trim(source,ma,ma+c.start())
            if part[0]<part[1]:
                domains.insert(0,span(source,*part))
                questions.append("Does the leading condition apply only to the first coordinated action or to both?")
        conditions.append(dict(kind=cond["kind"],cue=cond["cue"],condition=cond["condition"],
                               connective=cond["connective"],arms=cond["arms"],
                               **({"operand_kind":cond["operand_kind"],"category":cond["category"]}
                                  if "operand_kind" in cond else {}),
                               possible_governed_spans=domains,verified=False))
        base=ma;working=main_text
    voc=_VOCATIVE.match(working)
    if voc and (_DIRECTIVE.fullmatch(working[voc.end():]) or
                re.match(r"(?i)^do\s+not\s+[a-z]+\b",working[voc.end():])):
        name=span(source,base+voc.start("addressee"),base+voc.end("addressee"))
        evidence.append(dict(type="vocative",span=name))
        roles.append(dict(type="spoken_addressee_phrase",span=name,reference="literal phrase only"))
        base+=voc.end();working=working[voc.end():]
    trailing=_TRAILER.search(working)
    if trailing:
        cond=span(source,base+trailing.start("gate"),base+trailing.end("gate"))
        length=trim(source,base,base+trailing.start())
        domains=[span(source,*length)] if length[0]<length[1] else []
        if not domains:
            questions.append("Which preceding clause does this qualifier govern?")
        conditions.append(dict(kind={"until":"until_event","unless":"exception_condition","only if":"necessary_condition"}[
            trailing["link"].lower()],cue=span(source,base+trailing.start("link"),base+trailing.end("link")),
            condition=cond,possible_governed_spans=domains,verified=False))
    intervals=[]
    for deadline in _DURATION.finditer(working):
        intervals.append(dict(count=int(deadline["count"]),unit=deadline["unit"].lower(),
                              anchor=span(source,base+deadline.start("event"),base+deadline.end("event")),
                              source_span=span(source,base+deadline.start(),base+deadline.end()),
                              boundary="mentioned duration; no calendar conventions, timestamp, or observed event inferred"))
    inv=_INVOKE.fullmatch(working)
    direct=_DIRECTIVE.fullmatch(working)
    polite=_POLITE.fullmatch(working) if final=="?" else None
    modals=list(_MODAL.finditer(working))
    negative_shell=re.match(r"^do\s+not\s+[A-Za-z]+\b",working,re.I)
    if final=="?" and (example or example_prefix):
        kind="example_question";alternatives=["illustrative_question"]
    elif polite:
        kind="polite_question";alternatives=["information_question","indirect_request"]
        questions.append("Is this a request to act or a question about capability?")
    elif final=="?":
        kind="question";alternatives=["information_question"]
    elif inv or direct or negative_shell:
        kind="directive_language"
        alternatives=["prohibition" if negative_shell or direct and direct["negative"] else "request_or_instruction"]
    elif modals:
        kind="modal_language"
        alternatives=list(dict.fromkeys(force for mo in modals for force in _modal_reading(working,mo)[0]))
    elif working.strip():
        kind="assertion_candidate";alternatives=["assertion_or_description"]
    else:
        kind="unclassified"
    if negative_shell:
        evidence.append(dict(type="prohibition_cue",span=span(source,base,base+negative_shell.end()),
                             binding="surface negation only; unresolved verb slots carry no effect"))
    for mo in modals:
        readings, pred = _modal_reading(working,mo)
        cue=dict(type="modal",span=span(source,base+mo.start(),base+mo.end()),readings=readings)
        if pred:cue["predicate"]=span(source,base+pred[0],base+pred[1])
        evidence.append(cue)
    for x in _EVENTLINK.finditer(working):
        evidence.append(dict(type="scope_cue",span=span(source,base+x.start(),base+x.end()),
                             binding="unresolved; a cue is not a quantified plan"))
    if inv:
        roles.append(dict(type="actor_phrase",span=span(source,base+inv.start("actor"),base+inv.end("actor")),
                          reference="literal phrase only; no identity or authority"))
    if inv or direct or polite:
        hit=inv or direct or polite
        roles.append(dict(type="predicate_cue",span=span(source,base+hit.start("verb"),base+hit.end("verb"))))
        if hit["tail"]:
            roles.append(dict(type="unresolved_complement",span=span(source,base+hit.start("tail"),base+hit.end("tail"))))
        if not inv:
            questions.append("Who is the addressee if this is intended as an action?")
    if final!="?":
        evidence.extend(_grant_cues(source,base,working))
        if not conditions and not cond:
            evidence.extend(_discourse_cues(source,base,working))
    if final!="?":
        att=_ATTITUDE.search(working)
        if att:
            v=att["verb"].lower()
            def evidence_span(key):
                return span(source,base+att.start(key),base+att.end(key))
            stance=("hope" if v.startswith("hope") else "belief" if v.startswith("believe")
                    else "supposition" if v.startswith(("suppos","suspect")) else "reported_speech")
            attributions.append(dict(kind=stance,speaker=evidence_span("holder"),cue=evidence_span("verb"),
                                     proposition=evidence_span("claim"),verified=False))
    unresolved=[span(source,base+x.start(),base+x.end()) for x in _PRONOUNS.finditer(working)]
    # Quotations retain their internal force, but categorically are not the
    # present caller's direction or evidence of truth.
    return dict(source_span=span(source,a,b),context="quoted_data" if quoted else "ordinary_text",
                kind=kind,possible_forces=alternatives,condition_edges=conditions,deadlines=intervals,relative_times=[],
                cues=evidence,attributions=attributions,person_references=[],role_candidates=roles,unresolved_references=unresolved,questions=questions,
                permission_inferred=rule("clause_analysis_confers_authority",quoted=quoted))

def interpret(source):
    """Return deterministic, review-only English evidence for one bounded source.
    
    Offsets refer to the exact input, including newlines and Unicode punctuation.
    Subreaders expose scoped hypotheses, not facts or executable requests.
    """
    if not isinstance(source,str) or not 1<=len(source)<=MAX_TEXT:
        raise ValueError("provide 1 to 4096 original characters")
    if any(unicodedata.category(c).startswith("C") and c not in "\t\r\n" for c in source):
        raise ValueError("unsupported invisible or control character in source")
    quartz,issues=_quotes(source)
    chunks=[];cursor=0
    for a,b,closed in quartz:
        if a>cursor:chunks.append((cursor,a,False))
        chunks.append((a+1,b-1 if closed else b,True))
        cursor=b
    if cursor<len(source):chunks.append((cursor,len(source),False))
    nodes=[];example_pending=False
    for a,b,q in chunks:
        for x,y in _segments(source,a,b):
            if len(nodes)>=MAX_SEGMENTS:
                raise ValueError("clause segment budget exceeded; no partial result")
            node=_node(source,x,y,q,example_pending and not q)
            nodes.append(node)
            remainder=node["source_span"]["text"]
            example_pending=(not q and bool(re.search(r"\b(?:for example|for instance)\s*[:,]\s*$",remainder,re.I)))
    # When quoted fragments surround a short reporting attribution,
    # offer the earlier fragment as a possible scope. Do not merge quotations
    # or identify the speaker solely by quote succession.
    for j in range(2,len(nodes)):
        prev,bridge,target=nodes[j-2:j+1]
        between=bridge["source_span"]["text"]
        if (prev["context"]=="quoted_data" and target["context"]=="quoted_data"
                and bridge["context"]=="ordinary_text" and len(between)<=110
                and re.search(r"\b(?:said|asked|replied|added|remarked|answered)\b",between,re.I)
                and not re.search(r"[.!?;]",between)):
            for cond in target["condition_edges"]:
                if not cond["possible_governed_spans"]:
                    cond["possible_governed_spans"]=[prev["source_span"]]
                    cond["scope_status"]="candidate across interrupted quotation; not resolved"
    _self_answer_pass(source,nodes)
    _attribution_pass(source,nodes,quartz)
    _first_person_pass(source,nodes)
    _relative_times(source,nodes)
    kinds={n["kind"] for n in nodes if n["context"]=="ordinary_text"}
    context="reported_speech_or_mixed" if quartz else "mixed" if len(kinds)>1 else next(iter(kinds),"unclassified")
    contextual=speaker_references(source,nodes,quartz)
    report=dict(schema=SCHEMA,state="review_only",source=source,source_sha256=sha256(source.encode()).hexdigest(),
                paragraph_kind=context,clause_hypotheses=nodes,reference_review=analyze_evidence(source,nodes),
                normative_review=normative_evidence(source,nodes),
                reference_chain_review=reference_chains(source,nodes,quartz),
                time_world_review=temporal_worlds(source,nodes),
                argument_review=argument_evidence(source,nodes),
                explanation_review=explanatory_evidence(source,nodes),
                composition_review=composition_evidence(source,nodes,quartz),
                relation_review=discourse_relations(source,nodes,quartz),
                speaker_reference_review=contextual,
                scene_turn_review=scene_turns(source,nodes,quartz,contextual,_quotes),
                quotes=[dict(source_span=span(source,a,b),complete=cl) for a,b,cl in quartz],issues=issues,
                executable_candidates=[],boundary="Partial, rule-based linguistic evidence. Not a verified fact, full interpretation, action or permission.")
    return {**report,"report_digest":digest(report)}

def verify_report(report):
    """Replay the source and compare the complete report, not just its digest."""
    try:return type(report) is dict and canonical(report)==canonical(interpret(report["source"]))
    except _ERROR:return False

def main(argv=None):
    """Render the review as JSON; invalid inputs exit with a nonzero status."""
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source",type=Path)
    a=p.parse_args(argv)
    try:
        with a.source.open(encoding="utf-8",newline="") as f:source=f.read(MAX_TEXT+1)
        d=interpret(source)
    except (*_ERROR,OSError) as exc:p.exit(2,json.dumps(dict(state="invalid",reason=str(exc)))+"\n")
    print(json.dumps(d,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":raise SystemExit(main())
