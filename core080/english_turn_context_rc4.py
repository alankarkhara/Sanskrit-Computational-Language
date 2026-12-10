"""Compositional source witnesses linking names and local dialogue turns."""
import re

from .english_arguments_rc4 import span
from .english_speech_rc4 import _NAME
from .english_speaker_reference_rc4 import _name_ok

_ORDINARY_ACTION = (
    r"(?:opened|closed|lifted|lowered|turned|stepped|went|walked|entered|"
    r"gave|cast|sat|stood|paused|leaned|looked|smiled|stopped|shook|nodded)"
)
_REPORT = r"(?:said|asked|replied|answered|whispered|murmured|added|cried|remarked)"
_MANNER = r"(?:with\s+(?:great\s+|some\s+)?(?:politeness|impatience|delight|surprise|care|evident\s+anger)|[a-z]+ly)"
_CLAUSE_END = r"\s*[:,]$"
_CIRCUMSTANCE = (r"(?:(?:At|In|On|After|Before|During)\s+(?:[a-z][a-z'-]*(?:,\s+|\s+)){1,8}"
                 r"|(?:Then|Thereupon)\s+)?")
_SHARED = re.compile(rf"^{_CIRCUMSTANCE}(?P<name>{_NAME})\s+{_ORDINARY_ACTION}\b"
                     r"(?P<action>[^.!;?:]{0,135}?)\s*,?\s+and\s+"
                     rf"(?P<report>{_REPORT})(?:\s+{_MANNER})?{_CLAUSE_END}")
_VOICE = re.compile(rf"^{_CIRCUMSTANCE}(?P<name>{_NAME})\s+{_ORDINARY_ACTION}\s+"
                    r"(?P<owner>her|his)\s+own\s+(?P<action>[^.!;?:]{1,85}?)"
                    rf"\s*,?\s+and\s+(?P=owner)\s+voice\s+(?P<report>{_REPORT}){_CLAUSE_END}")
_INTERRUPTED = re.compile(
    rf"^(?P<name>{_NAME})\s+(?:(?:cut\s+(?P<cut>{_NAME}|(?i:him|her|them))\s+short)"
    rf"|(?:interrupted\s+(?P<interrupted>{_NAME}|(?i:him|her|them))))\s+with\s*:$")
_SALIENT = re.compile(rf"^(?:(?i:excellent|good|poor|brave)\s+)(?P<name>{_NAME})!$")
_MEETING = re.compile(
    rf"^(?P<entry>He|She)\s+(?:had\s+)?(?:met|encountered)\s+(?P<counterpart>{_NAME})"
    rf"(?:\s+by\s+chance)?\s+(?:in|at|on|outside|near)\s+"
    rf"(?P<locality>[^.!?;:,]{{1,55}}),\s*(?P<report>said|asked|replied|answered){_CLAUSE_END}")
_BAD_BODY = re.compile(r"\b(?:not|never|might|could|would|should|if|because|or|that|whether|said|asked|told|did)\b",re.I)
_COMPETITOR = re.compile(r"\b[A-Z][a-z]+\b")
_BLANK = re.compile(r"\n[\r\t ]*\n")
_HON = re.compile(r",\s*(?P<title>ma['’]am|madam|sir)\s*[,!?.]$",re.I)
_NAMED_HON = re.compile(r"^(Mr|Mrs|Miss|Ms)\.?\s+[A-Z]",re.I)


def _source(source,p,m,key):
    return span(source,p["start"]+m.start(key),p["start"]+m.end(key))


def turn_frame(source,nodes,start):
    """Propose local roles from explicit introduction or meeting witnesses."""
    previous=[n["source_span"] for n in nodes if n["context"]=="ordinary_text"
              and n["source_span"]["end"]<=start]
    if not previous:return None
    lead=previous[-1]
    if source[lead["end"]:start].strip():return None
    text=lead["text"]
    for rule,pattern in (("possessive_voice_link",_VOICE),("shared_actor_reporting",_SHARED),
                         ("overt_interruption",_INTERRUPTED)):
        m=pattern.fullmatch(text)
        if not m or not _name_ok(m["name"]):continue
        body=m.groupdict().get("action") or ""
        if _BAD_BODY.search(body) or _COMPETITOR.search(body):continue
        p=_source(source,lead,m,"name")
        recipient=None
        for field in ("cut","interrupted"):
            val=m.groupdict().get(field)
            if val and _name_ok(val):recipient=_source(source,lead,m,field)
        if recipient and recipient["text"].casefold()==p["text"].casefold():continue
        return dict(rule=rule,speaker=p,recipient=recipient,evidence=[lead],direct=True,frame=lead)
    if len(previous)>1 and (m:=_MEETING.fullmatch(text)):
        p=previous[-2]
        if (context:=_SALIENT.fullmatch(p["text"])):
            gap=source[p["end"]:lead["start"]]
            name=context["name"]
            if (not gap.strip() and not _BLANK.search(gap) and _name_ok(name)
                    and _name_ok(m["counterpart"]) and name.casefold()!=m["counterpart"].casefold()
                    and not _BAD_BODY.search(m["locality"]) and not _COMPETITOR.search(m["locality"])):
                return dict(rule="named_topic_and_meeting",speaker=_source(source,p,context,"name"),
                            recipient=_source(source,lead,m,"counterpart"),
                            evidence=[p,lead],direct=False,frame=lead)
    return None


def reciprocal_address(source,last,speaker,body,a,scene):
    """An honorific exchange supplies a local candidate, not mere alternation."""
    if (not last or last["scene"]!=scene or last["form"]!="direct"
            or speaker["state"]!="named_candidate"
            or last["speaker"]["state"]!="named_candidate"):return None
    previous=last["speaker"]["label"]
    now=speaker["label"]
    if previous["text"].casefold()==now["text"].casefold():return None
    if last["addressee"]["state"] in {"ambiguous","blocked_scope"}:return None
    label=last["addressee"]["label"]
    if label and label["text"].casefold()!=now["text"].casefold():return None
    e=last["following_tag"]["end"] if last["following_tag"] else last["quote"]["end"]
    if e>a or source[e:a].strip() or source[e:a].count("\n")>3:return None
    former=_HON.search(last["speech_scope"]["text"])
    latter=_HON.search(body)
    if not former or not latter:return None
    prev_title=_NAMED_HON.match(previous["text"])
    now_title=_NAMED_HON.match(now["text"])
    if not prev_title:return None
    def female_form(v):return v.casefold()!="sir"
    if female_form(latter["title"])!=(prev_title[1].casefold()!="mr"):return None
    if female_form(latter["title"])==female_form(former["title"]):return None
    if now_title and female_form(former["title"])!=(now_title[1].casefold()!="mr"):return None
    cue=span(source,a+1+latter.start("title"),a+1+latter.end("title"))
    return previous,[last["quote"], previous, cue]
