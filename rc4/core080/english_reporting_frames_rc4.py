"""Bounded compositional reporting frames and vocative evidence."""
import re
from .english_arguments_rc4 import span
from .english_speech_rc4 import _NAME
from .english_speaker_reference_rc4 import _name_ok

_SUBJECT = rf"(?:{_NAME}|(?i:i|he|she|they))"
_VERB = r"(?i:said|asked|replied|answered|added|cried|shouted|screamed|whispered|murmured|exclaimed|remarked)"
_ADV = r"(?i:still|then|now|at last|finally|quietly|softly)"
_STYLE = r"(?i:at\s+length|at\s+last|once\s+more|again|aloud|softly|low|quietly|"          r"in\s+a\s+[a-z]+\s+(?:voice|tone|manner)|like\s+an?\s+[a-z]+)"
_BARE = re.compile(rf"(?P<speaker>{_SUBJECT})\s+(?:{_ADV}\s+)?(?P<verb>{_VERB})"
                   rf"(?:[,]?\s+{_STYLE})?\s*[:,]$")
_INVERTED = re.compile(rf"(?i:\bas did)\s+(?P<speaker>{_NAME}),\s*(?i:saying|asking|replying)"
                       rf"(?:\s+(?i:[a-z]+ly))?\s*[:,]$")
_SPOKE = re.compile(rf"^(?P<speaker>{_SUBJECT})\s+(?:[^.!?]{{1,120}}?\band\s+)?"
                    rf"(?i:spoke)\s+{_STYLE}\s+(?i:to)\s+(?P<target>{_NAME}|(?i:her|him|them))\.$")
_FRONT = re.compile(r"^(?:when|while|after|before|as|once|until|removing|looking|turning|seeing|sitting)\b",re.I)
_COORD = re.compile(r"(?i:\b(?:was|were|had|has|did|stood|looked|waited|paused|sat|turned)\b)")
_NON_SUBJECT = re.compile(r"\b(?:that|whether|if|because|or|not|never|than)\b",re.I)
_THEN_TAG = re.compile(rf"^(?i:then)\s+(?P<speaker>(?i:he|she))\s+{_VERB}(?:\s+{_STYLE})?\s*[:,]$")
_TOPIC = re.compile(rf"^(?P<name>{_NAME})\s+(?:stood|sat|turned|paused|stared|looked|listened|waited|hesitated)\b")
_VOC_FINAL = re.compile(rf",\s*(?P<recipient>{_NAME})(?:,\s+(?i:please|if you please|if you will))?\s*[?!.,]$")
_DEICTIC = re.compile(r"\b(?:you|your|yourself)\b",re.I)
_MARGIN = re.compile(r"^[\s,;:]*$")
_BLANK = re.compile(r"\n[\r\t ]*\n")


def _span(source,p,m,key):
    return span(source,p["start"]+m.start(key),p["start"]+m.end(key))


def preceding_anchor(source,nodes,a):
    """Return the grammatical subject of an adjacent overt reporting frame."""
    ordinary=[n["source_span"] for n in nodes if n["context"]=="ordinary_text" and n["source_span"]["end"]<=a]
    if not ordinary:return None
    p=ordinary[-1]
    if source[p["end"]:a].strip():return None
    t=p["text"]
    m=_THEN_TAG.fullmatch(t) or _BARE.fullmatch(t)
    kind="overt_preposed_tag"
    if not m and not _BLANK.search(source[p["end"]:a]):
        if m:=_INVERTED.search(t):kind="comparative_reporting_clause"
        elif m:=_SPOKE.fullmatch(t):
            if _NON_SUBJECT.search(t[:m.end("speaker")]):return None
            kind="speech_event_before_quote"
        else:
            for pick in _BARE.finditer(t):
                prefix=t[:pick.start()]
                if not prefix:continue
                if _FRONT.match(prefix) and re.search(r"[,\s]$",prefix):
                    # Do not consume a complement/object as the report subject.
                    if not re.search(r"\b(?:to|by|for|with|saw|heard|met)\s*$",prefix,re.I):
                        m=pick;kind="fronted_clause_then_report";break
                if (re.search(r",\s*(?:and\s+|but\s+)?$",prefix,re.I)
                        and _COORD.search(prefix) and not re.search(r"\b(?:that|whether|if|because|than)\b",prefix,re.I)):
                    m=pick;kind="coordinated_reporting_clause";break
    if not m:return None
    subj=_span(source,p,m,"speaker")
    v=m.groupdict().get("target")
    target=_span(source,p,m,"target") if v and _name_ok(v) else None
    topic=None
    # A named activity subject followed immediately by “then he/she said”
    # can be a textual candidate. It is not promoted across other speakers.
    if _THEN_TAG.fullmatch(t) and len(ordinary)>1:
        n=ordinary[-2]
        between=source[n["end"]:p["start"]]
        tm=_TOPIC.match(n["text"])
        if (tm and _name_ok(tm["name"]) and len(n["text"])<=230
                and not between.strip() and not _BLANK.search(between)
                and not re.search(r"\b[A-Z][a-z]+\b|\b(?:said|asked|told|called|and then)\b",
                                  n["text"][tm.end():])):
            topic=(_span(source,n,tm,"name"),n)
    return dict(subject=subj,recipient=target,frame=p,kind=kind,topic=topic)


def final_address(source,body,offset):
    """Return a terminal vocative only with overt second-person address."""
    m=_VOC_FINAL.search(body)
    if not m or not _DEICTIC.search(body[:m.start()]):return None
    # Avoid list continuations and 'including X, Y' coordinated objects.
    if re.search(r",\s*(?:and|or)\b|\b(?:including|such as|namely)\b",body[:m.start()],re.I):return None
    if re.search(r"\b[A-Z][a-z]+\s*$",body[:m.start()]):return None
    return span(source,offset+m.start("recipient"),offset+m.end("recipient"))
