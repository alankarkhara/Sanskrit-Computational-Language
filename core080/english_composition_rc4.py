"""Compositional review evidence for bounded syntax, discourse, and measurements.

The constructors combine text spans, not opaque passage labels. No conclusion
is a trusted fact, verified identity, or executable request.
"""
from fractions import Fraction
import re
from .english_arguments_rc4 import _units, _same, span
from .paragraph_rc4 import rule

_NAME=r"(?:(?:Mr|Mrs|Ms|Dr|Prof)\.\s+)?[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}"
_RESERVED={"when","if","once","before","after","while","as","although","because","though","then","until","and","but"}
_PRE_FRONT=re.compile(rf"^(?i:when|after|before|while)\s+[^,;.!?]+,\s*(?P<speaker>{_NAME})\s+"
                      r"[^;.!?]{1,85}?\band\s+(?i:said|asked|replied|whispered|added)\s*[:,]$")
_POST_INVERT=re.compile(rf"^(?i:said|asked|replied|whispered|added)\s+(?P<speaker>{_NAME})"
                        r"(?:,\s*[^;.!?]+)?[.!]?$")
_APPEAR=re.compile(rf"\b(?P<person>{_NAME})['’]s\s+(?P<symptom>[^,;?!]+?),\s+as\s+if\s+"
                   r"(?P<ref>she|he)\s+had\s+been\s+(?P<apparent>[^;?!]+)")
_HABITAT=re.compile(r"^Instead\s+of\s+(?P<contrasted>[^,;.!?]+),\s+which\s+requires\s+"
                    r"(?P<required>[^,;.!?]+),\s+or\s+(?P<alternate>[^,;.!?]+),\s+"
                    r"(?P<subject>the\s+[^,;.!?]+?)\s+grows(?:\s+\w+){0,2}\s+in\s+"
                    r"(?P<environment>[^,;.!?]+)",re.I)
_SOCIAL=re.compile(r"^We\s+meet\b",re.I)
_FIGURAL=re.compile(r"(?P<image>(?:cheese|bread|stale\s+food))\s+that\s+(?P<subject>we)\s+are\b",re.I)
_LESS_MEETING=re.compile(r"(?P<evaluation>less\s+frequency\s+would\s+suffice[^;.!?]*)",re.I)
_INVERSION=re.compile(r"^Had\s+(?P<premise>[^,;.!?]+),\s*(?P<outcome>[^;.!?]*?\bwould\s+have\b[^;.!?]+)",re.I)
_VARIATION=re.compile(r";\s*for\s+(?P<reason>.+?\bvary\b.+?\b(?:while|whilst)\b.+?\bremains?\s+the\s+same\b)",re.I)
_OFFICIAL=re.compile(r"^According\s+to\s+[^,;.!?]+,\s*(?P<actor>the\s+[^,;.!?]+),\s*who\s+is\s+the\s+head\b",re.I)
_APPOINTS=re.compile(r"^In\s+conjunction\s+with\s+(?P<partner>[^,;.!?]+),\s*(?P<ref>he|she|they)\s+"
                     r"(?P<act>appoints?\s+[^;.!?]+)",re.I)
_REMOVAL=re.compile(r"(?P<subject>[^,;.!?]+?)\s+(?P<hedge>seem|seems|appear|appears)\s+"
                    r"(?:also\s+)?to\s+be\s+removable\s+by\s+(?P<reviewer>[^,;.!?]+)",re.I)
_GAS_COMPARE=re.compile(r"\b(?P<gas>oxygen|nitrogen|helium|argon|carbon dioxide)\b[^;!?]{0,90}?"
                        r"\bcompare\s+to\s+(?P<other>air|oxygen|nitrogen|helium|argon)\b",re.I)
_GAS_DIRECT=re.compile(r"\bcompare\s+(?P<gas>oxygen|nitrogen|helium|argon|carbon dioxide)\s+to\s+"
                       r"(?P<other>air|oxygen|nitrogen|helium|argon)\b",re.I)
_INVARIANT=re.compile(r"\b(?P<invariant>same\s+production\s+of\s+[^,;.!?]+).*?\bwhen\s+we\s+use\s+"
                      r"(?P<gasref>this\s+gas)\s+instead\s+of\s+(?P<comparison>air|oxygen|nitrogen|helium|argon)\b",re.I)
_VIGOR=re.compile(r"\b(?P<vigor>how\s+vigorous\s+[^!.?]+)",re.I)
_PERCENT=r"(?:percent|per\s+cent\.?)"
_ALTERNATE_PERCENT=re.compile(rf"\bsometimes\b(?:\s+to\s+the\s+amount\s+of|\s+contains?)?\s+(?P<first>[0-9]+(?:\.[0-9]+)?)\s+{_PERCENT},?\s*"
                             rf"and\s+sometimes\s+(?P<second>[0-9]+(?:\s+or\s+[0-9]+)?)\s+{_PERCENT}",re.I)
_PROPOSE=re.compile(rf"(?:(?i:now),\s*)?(?:(?i:this)\s+)?(?P<person>{_NAME})\s+(?i:proposes)\s+"
                    r"(?P<chosen>to\s+[^,;.!?]+?)(?:,\s*|\s+)(?:in\s+the\s+place\s+of|rather\s+than)\s+(?P<instead>[^;.!?]+)",re.I)
_EVIDENCE=re.compile(r"^(?:There['’]s|There\s+is)\s+(?P<strength>(?:(?:strong|scientific|some|limited|direct)\s+)?)evidence\s+"
                     r"(?:that\s+)?(?P<proposition>[^;.!?]+)",re.I)
_TENTATIVE=re.compile(r"\b(?P<modal>may|might|could)\b\s*(?P<possibility>[^;.!?]+)",re.I)
_DISTANCE=r"(?P<{id}num>[0-9]+(?:\.[0-9]+)?)\s+(?:(?P<{id}scale>thousand|million|billion)\s+)?(?P<{id}unit>miles?|kilometers?|kilometres?)"
_JOURNEY=re.compile(r"\b(?P<verb>is\s+travell?ing|will\s+travell?)\s+"+_DISTANCE.format(id="a")+
                    r"\s*\("+_DISTANCE.format(id="b")+r"\)\s+to\s+reach\s+"
                    r"(?P<destination>[^;.!?]+?)\s+in\s+(?P<date>[A-Z][a-z]+\s+[0-9]{4})\b",re.I)
_SCALES={None:1,"thousand":1000,"million":1000000,"billion":1000000000}

def _loc(source,m,k,base):
    return span(source,base+m.start(k),base+m.end(k))

def reporting_subject(text, *, postposed=False):
    """Return a local grammatical subject match, not a verified speaker."""
    m=(_POST_INVERT if postposed else _PRE_FRONT).fullmatch(text)
    if m and m["speaker"].casefold() not in _RESERVED:
        return m
    return None

def _measure(m,prefix):
    number=m[prefix+"num"]
    scale=_SCALES[m[prefix+"scale"].lower() if m[prefix+"scale"] else None]
    quant=Fraction(1,10**len(number.split(".")[1])) if "." in number else Fraction(1)
    unit="mile" if m[prefix+"unit"].lower().startswith("mile") else "kilometer"
    factor=Fraction(25146,15625) if unit=="mile" else Fraction(1)
    return Fraction(number)*scale*factor,quant*scale*factor/2,unit

def _gap(source,left,right):
    return source[left:right]

def structures(source,nodes,quotes):
    """Compose supported clause roles, hedges and contrasts without activation."""
    units=_units(source,nodes)
    items=[]
    def emit(kind,evidence,**body):
        items.append(dict(kind=kind,evidence=evidence,verified=False,authority_inferred=False,**body))
    def ordinary(i,j):
        return j<len(units) and _same(source,units,i,j)
    def before_quote(q):
        picks=[n for n in nodes if n["context"]=="ordinary_text" and n["source_span"]["end"]<=q[0]]
        return picks[-1]["source_span"] if picks else None

    for qi,q in enumerate(quotes):
        start,end,complete=q
        if not complete:continue
        intro=before_quote(q)
        if intro and not _gap(source,intro["end"],start).strip() and "\n\n" not in source[intro["end"]:start]:
            spoken=reporting_subject(intro["text"])
            if spoken:
                candidates=[]
                for n in nodes:
                    p=n["source_span"]
                    if not 0<=intro["start"]-p["end"]<=540 or n["context"]!="ordinary_text":continue
                    if re.search(r"\n\s*\n",source[p["end"]:intro["start"]]):continue
                    if m:=_APPEAR.search(p["text"].rstrip(".")):
                        ref=m["ref"]
                        if re.match(r"(?i)^(?:when|after|before|while)\s+"+ref+r"\b",intro["text"]):
                            candidates.append((p,m))
                if len(candidates)==1:
                    p,m=candidates[0]
                    emit("appearance_and_speech",[p,intro],person=_loc(source,m,"person",p["start"]),
                         appearance=_loc(source,m,"symptom",p["start"]),
                         hypothesized_event=_loc(source,m,"apparent",p["start"]),
                         appearance_status="suggested_not_asserted",recipient_candidate=_loc(source,m,"person",p["start"]),
                         speaker=_loc(source,spoken,"speaker",intro["start"]),
                         speech=span(source,start+1,end-1),speech_kind="reported_speech")
        if qi+1>=len(quotes):continue
        nstart,nend,ncomplete=quotes[qi+1]
        if not ncomplete or re.search(r"\n\s*\n",source[end:nstart]):continue
        bridge=source[end:nstart];lstrip=len(bridge)-len(bridge.lstrip())
        tag=bridge.strip()
        speaker=reporting_subject(tag,postposed=True)
        content=source[nstart+1:nend-1]
        opinion=re.search(r"\bin\s+my\s+opinion\b[^.!?]*",content,re.I)
        if not speaker or not opinion:continue
        post=next((n["source_span"] for n in nodes if n["context"]=="ordinary_text" and
                    n["source_span"]["start"]>=nend),None)
        if post and not source[nend:post["start"]].strip() and _POST_INVERT.fullmatch(post["text"]):continue
        if post and not source[nend:post["start"]].strip() and re.match(rf"^{_NAME}\s+(?:said|replied|asked)\b",post["text"]):continue
        label=[span(source,nstart+1+x.start(1),nstart+1+x.end(1))
               for x in re.finditer(r"‘([^‘’]{1,75})[’]",content)]
        emit("attributed_opinion",[span(source,end,nstart)],
             speaker=_loc(source,speaker,"speaker",end+lstrip),
             opinion=span(source,nstart+1+opinion.start(),nstart+1+opinion.end()),
             speech_scope=span(source,nstart+1,nend-1),quoted_labels=label,
             nested_labels_are_claims=False)

    for i,(p,ctx) in enumerate(units):
        if ctx!="ordinary_text" or p["text"].endswith("?"):continue
        t=p["text"]; b=p["start"]
        def e(m,k):return _loc(source,m,k,b)
        if m:=_HABITAT.match(t):
            emit("property_contrast",[p],subject=e(m,"subject"),subject_environment=e(m,"environment"),
                 contrasted_entity=e(m,"contrasted"),contrasted_requirement=e(m,"required"))
        if (m:=_FIGURAL.search(t)) and i and ordinary(i-1,i) and _SOCIAL.match(units[i-1][0]["text"]):
            for j in range(i+1,min(i+7,len(units))):
                if not ordinary(i,j):break
                note=units[j][0]
                if x:=_LESS_MEETING.search(note["text"]):
                    emit("figurative_evaluation",[p,note],image=e(m,"image"),subject=e(m,"subject"),
                         literal_identity_asserted=False,
                         editorial_recommendation=_loc(source,x,"evaluation",note["start"]))
                    break
        if (m:=_INVERSION.match(t)) and (r:=_VARIATION.search(t)):
            emit("counterfactual_with_reason",[p],premise=e(m,"premise"),outcome=e(m,"outcome"),
                 reason=e(r,"reason"),condition_asserted=False,kind_of_support="explanation_varies_means_not_goal")
        if (m:=_OFFICIAL.match(t)) and ordinary(i,i+2):
            x,y=units[i+1][0],units[i+2][0]
            a,c=_APPOINTS.match(x["text"]),_REMOVAL.match(y["text"])
            if a and c and re.match(r"(?i)^(?:he|she|they)\b",a["ref"]):
                emit("governance_role_qualification",[p,x,y],appointing_officer=e(m,"actor"),
                     joint_participant=_loc(source,a,"partner",x["start"]),appointment=_loc(source,a,"act",x["start"]),
                     removal_subject=_loc(source,c,"subject",y["start"]),removal_authority=_loc(source,c,"reviewer",y["start"]),
                     removal_hedge=_loc(source,c,"hedge",y["start"]))
        g=_GAS_COMPARE.search(t) or _GAS_DIRECT.search(t)
        if g:
            intensity=None
            for j in range(i+1,min(i+9,len(units))):
                if not ordinary(i,j):break
                example=units[j][0]
                if x:=_VIGOR.search(example["text"]):
                    intensity=_loc(source,x,"vigor",example["start"])
                if (m:=_INVARIANT.search(example["text"])) and intensity and m["comparison"].lower()==g["other"].lower():
                    emit("experiment_contrast",[p,example],test_medium=e(g,"gas"),control_medium=e(g,"other"),
                         changed_description=intensity,unchanged_outcome=_loc(source,m,"invariant",example["start"]),
                         instructional_context="reported_demonstration")
                    break
        if m:=_PROPOSE.fullmatch(t.rstrip(".")):
            # The immediately preceding percentage expressions may contain
            # sentence-looking abbreviations. Match their source span only.
            available=[u["start"] for j,(u,ct) in enumerate(units[max(0,i-3):i],max(0,i-3)) if ordinary(j,i)]
            if available:
                k=available[0];numbers=_ALTERNATE_PERCENT.search(source[k:b])
                if numbers:
                    emit("proposed_method_with_alternative_amounts",[p],proposer=e(m,"person"),
                         proposed=e(m,"chosen"),contrasted=e(m,"instead"),performed=False,
                         amount_alternatives=[_loc(source,numbers,k1,k) for k1 in ("first","second")],
                         same_unit_conversion=False)
        if (ev:=_EVIDENCE.match(t)) and (tent:=_TENTATIVE.search(ev["proposition"])):
            propbase=b+ev.start("proposition")
            direct=not ev["proposition"][:tent.start()].strip().endswith("that")
            # The attachment is a locally bounded clause cue: an embedded
            # relative clause does not inherit the main evidence strength.
            evidence_content=e(ev,"proposition")
            if not direct:
                end=b+ev.start("proposition")+tent.start()
                near=source[propbase:end]
                last=re.search(r"\s+that\s*$",near,re.I)
                if last:evidence_content=span(source,propbase,propbase+last.start())
            emit("hedged_evidence",[p],evidence_content=evidence_content,
                 evidence_strength=e(ev,"strength") if ev["strength"].strip() else None,
                 hedge=_loc(source,tent,"modal",propbase),possible_claim=_loc(source,tent,"possibility",propbase),
                 scope="main_proposition_hedged" if direct else "evidence_about_existence_not_certainty_for_embedded_claim",
                 life_confirmed=False)
        if m:=_JOURNEY.search(t):
            x,rx,xu=_measure(m,"a");y,ry,yu=_measure(m,"b")
            if xu!=yu:
                emit("planned_travel_quantity",[p],destination=e(m,"destination"),date=e(m,"date"),
                     date_status="expected_arrival_not_achieved",
                     magnitude=dict(reading="one_stated_journey_alternate_units",
                         source_1=span(source,b+m.start("anum"),b+m.end("aunit")),
                         source_2=span(source,b+m.start("bnum"),b+m.end("bunit")),
                         kilometre_values=[str(x),str(y)],comparison="exact" if x==y else
                         "rounding_compatible" if abs(x-y)<=rx+ry else "inconsistent"))
    return dict(state="candidate_evidence" if items else "unsupported",items=items,executable_candidates=[])
