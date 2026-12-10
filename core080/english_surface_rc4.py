"""Source-aligned recognition of additional bounded English surface forms."""
from datetime import date
import re

_ID=r"[A-Za-z_][A-Za-z0-9_]{0,63}"
_TIME=r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
_ZONE=r"[A-Za-z0-9_+/-]{1,64}"
_MONTHS="January February March April May June July August September October November December".split()
_MONTH={token.lower():i for i,m in enumerate(_MONTHS,1) for token in (m,m[:3])}
_ZONES={"vancouver":"America/Vancouver","toronto":"America/Toronto","new york":"America/New_York","utc":"UTC"}
_AMPM=r"(?:a[.]?m[.]?|p[.]?m[.]?)"
_AMPM_WITH_DOTS=re.compile(r"\b[ap]\.m\.",re.I|re.ASCII)
_FOLD=re.I|re.ASCII
_HEAD=r"(?P<head>(?:then )?(?:please )?)"
_ISO=rf"{_TIME}(?:Z|[+-][0-9]{{2}}:[0-9]{{2}}| in {_ZONE})"
_HUMAN=rf"(?P<h>[0-9]{{1,2}}):(?P<m>[0-9]{{2}}) (?P<ampm>{_AMPM}) (?P<city>[A-Za-z]+(?: [A-Za-z]+)?) time on (?P<month>[A-Za-z]+) (?P<day>[0-9]{{1,2}}), (?P<year>[0-9]{{4}})"
_RELATIVE=rf"(?P<dayword>today|tomorrow) at (?P<h>[0-9]{{1,2}}):(?P<m>[0-9]{{2}}) (?P<ampm>{_AMPM}) (?P<city>[A-Za-z]+(?: [A-Za-z]+)?) time"
_ELAPSED=r"[1-9][0-9]{0,4} (?:seconds?|minutes?|hours?)"

class SurfaceIssue(ValueError):
    def __init__(self,state,code,message):
        super().__init__(message)
        self.state,self.code=state,code

def bounds(units):
    return min(u[1] for u in units),max(u[2] for u in units)

def fragments(units):
    out=[]
    for _,start,end in sorted(set(units),key=lambda u:(u[1],u[2])):
        if out and start<=out[-1][1]:
            out[-1][1]=max(out[-1][1],end)
        else:out.append([start,end])
    return out

def sources(source):
    # Do not split an am/pm clock on its internal full stops.
    mask=list(source)
    for token in _AMPM_WITH_DOTS.finditer(source):
        if re.search(r"\d\s*$",source[:token.start()]):
            for i in range(token.start(),token.end()):
                if mask[i]==".":mask[i]="~"
    start=0
    for mark in re.finditer(r"[.;?]|,(?=\s+then\s+)|(?<=\s)and(?=\s+(?:then\s+)?have\s+)|\r?\n[ \t]*\r?\n(?=[ \t]*(?:then\s+)?have\s+)",''.join(mask),re.I|re.ASCII):
        if "\n" in mark.group() and not source[start:mark.start()].strip():
            continue
        if mark.group()=="," and re.fullmatch(rf"\s*(?:then\s+)?(?:please\s+)?(?:if|unless)\s+{_ID}\s+is\s+(?:false|true)(?:\s+(?:and|or)\s+{_ID}\s+is\s+(?:false|true))*\s*",
                                                source[start:mark.start()],_FOLD):
            continue
        if mark.group().lower()=="and" and re.fullmatch(
                rf"\s*(?:then\s+)?(?:please\s+)?once\s+the\s+{_ID}\s+event\s+has\s+occurred,\s+give\s+it\s+{_ELAPSED}\s*",
                source[start:mark.start()],_FOLD):
            continue
        yield start,mark.start(),mark.end()
        start=mark.end()
    if source[start:].strip():
        yield start,len(source),len(source)

def aligned(units,rule,function):
    """Apply an exact rewrite; map synthesized symbols to their origin phrase."""
    text="".join(u[0] for u in units)
    m=re.fullmatch(rule,text,_FOLD)
    if not m:return units
    def capture(group):
        a,b=m.span(group)
        return units[a:b] if a>=0 else []
    def literal(text,origin=None):
        where=capture(origin) if origin is not None else units
        a,b=bounds(where)
        return [(c,a,b) for c in text]
    return function(m,capture,literal)

def normalize_surface(units,terminator):
    traces=[];mode=None
    def apply(pattern,name,rewrite):
        nonlocal units
        before=units
        units=aligned(units,pattern,rewrite)
        if units is not before:
            traces.append({"rule":name,"original_fragments":fragments(before),
                           "normalized_text":"".join(u[0] for u in units)})
            return True
        return False
    # A fronted exact timestamp attaches to its own single clause. No
    # modifier is allowed to disappear: the downstream grammar matches all.
    apply(rf"{_HEAD}(?P<clock>at {_ISO}), (?P<body>.+)","fronted_time",
          lambda m,g,l:g("head")+g("body")+l(" ","clock")+g("clock"))
    apply(rf"{_HEAD}(?P<clock>at {_ISO}) (?P<body>{_ID} is to (?:read|share|send|transfer) .+)",
          "fronted_time_explicit_assignment",
          lambda m,g,l:g("head")+g("body")+l(" ","clock")+g("clock"))
    apply(rf"{_HEAD}(?P<body>.+) (?P<at>{_RELATIVE})","relative_civil_day",_human_clock)
    apply(rf"{_HEAD}(?P<at>{_RELATIVE}), (?P<body>.+)","fronted_relative_civil_day",_human_clock)
    apply(rf"{_HEAD}(?P<body>.+) (?P<at>at {_HUMAN})","named_city_absolute_clock",_human_clock)
    apply(rf"{_HEAD}(?P<at>at {_HUMAN}), (?P<body>.+)","fronted_named_city_clock",_human_clock)
    apply(rf"{_HEAD}once the (?P<event>{_ID}) event has occurred, give it (?P<delay>{_ELAPSED}) and (?P<body>have .+)",
          "explicit_event_then_elapsed",lambda m,g,l:g("head")+g("body")+l(" ","delay")+g("delay")+l(" after event ","event")+g("event"))
    apply(rf"(?P<seq>(?:then )?)(?P<body>(?:please )?(?:have |get )?.+) only (?:in the case where the |if )(?P<fact>{_ID})(?: flag)? is (?P<pol>true|false)",
          "local_only_if",lambda m,g,l:g("seq")+l("if ","fact")+g("fact")+l(" is ","pol")+g("pol")+l(", ","pol")+g("body"))
    # Find a request wrapper inside the optional if-prefix as well.
    prefix=rf"(?P<prefix>(?:then )?(?:if {_ID} is (?:true|false), (?:then )?)?(?:please )?)"
    apply(rf"{prefix}(?P<get>get) (?P<actor>{_ID}) to (?P<body>(?:read|share|send|transfer) .+)",
          "causative_get",lambda m,g,l:g("prefix")+l("have ","get")+g("actor")+l(" ","actor")+g("body"))
    apply(rf"{prefix}(?P<focus>only) (?P<actor>{_ID}) (?P<modal>is to) (?P<body>read .+)",
          "explicit_focused_assignment",lambda m,g,l:g("prefix")+l("have ","modal")+g("focus")+l(" ","focus")+g("actor")+l(" ","actor")+g("body"))
    if apply(rf"{prefix}(?P<focus>only) (?P<actor>{_ID}) (?P<modal>should) (?P<body>read .+)",
             "unresolved_focused_modal",lambda m,g,l:g("prefix")+l("have ","modal")+g("focus")+l(" ","focus")+g("actor")+l(" ","actor")+g("body")):
        mode="modal"
    apply(rf"{prefix}(?P<actor>{_ID}) (?P<modal>is to) (?P<body>(?:read|share|send|transfer) .+)",
          "explicit_assignment",lambda m,g,l:g("prefix")+l("have ","modal")+g("actor")+l(" ","actor")+g("body"))
    if apply(rf"{prefix}(?P<actor>{_ID}) (?P<modal>should) (?P<body>(?:read|share|send|transfer) .+)",
             "unresolved_modal_force",lambda m,g,l:g("prefix")+l("have ","modal")+g("actor")+l(" ","actor")+g("body")):
        mode="modal"
    if terminator=="?":
        if not apply(rf"{prefix}(?P<modal>(?:could|would) you) (?P<body>(?:read|share|send|transfer) .+)",
                    "polite_question_request",lambda m,g,l:g("prefix")+g("body")):
            raise SurfaceIssue("unsupported","unsupported_clause","This question is not a supported workflow request.")
        mode="polite_request"
    apply(rf"(?P<lead>.*(?:^| )transfer) custody of (?P<tail>.+)","explicit_custody",
          lambda m,g,l:g("lead")+l(" ","tail")+g("tail"))
    apply(rf"(?P<lead>.*(?:^| )(?:read|share|transfer|send)) (?P<ref>that same (?:memo|file|document|record)(?: again)?) (?P<tail>.+)",
          "same_object",lambda m,g,l:g("lead")+l(" it ","ref")+g("tail"))
    return units,traces,mode

def _human_clock(m,g,l):
    city=m["city"].lower()
    if city in ("pacific","eastern","central","mountain","local"):
        raise SurfaceIssue("clarify_source","time_zone","Which city or IANA zone should govern this clock time?")
    if city not in _ZONES:
        raise SurfaceIssue("unsupported","unsupported_time_zone","Use a supported explicit city or an IANA time zone with an ISO local time.")
    try:
        h,minute=int(m["h"]),int(m["m"])
        relative=m.groupdict().get("dayword")
        day=None if relative else date(int(m["year"]),_MONTH[m["month"].lower()],int(m["day"]))
        if not 1<=h<=12 or not 0<=minute<=59:raise ValueError()
    except (ValueError,KeyError) as exc:
        raise SurfaceIssue("unsupported","invalid_calendar_time","The named date or clock time is not valid.") from exc
    h=h%12+(12 if m["ampm"][0].lower()=="p" else 0)
    clock=f"{h:02}:{minute:02}:00"
    native=(f" at {clock} {relative.lower()} in {_ZONES[city]}" if relative else
            f" at {day.isoformat()}T{clock} in {_ZONES[city]}")
    return g("head")+g("body")+l(native,"at")

_VAGUE_DEADLINE=r"before (?:close of business|end of day|the end of the day)"
def diagnose(text):
    # Do not turn arbitrary invalid input into a plausible action. These are
    # full-grammar question patterns only: no native plan is produced.
    if re.fullmatch(rf"{_HEAD}(?:have {_ID} )?(?:read|share|transfer|send) (?:the )?{_ID}(?: {_ID}){{0,2}} (?:to|with) (?P<who>her|him|them) {_VAGUE_DEADLINE}",text,_FOLD):
        return ("reference_and_time","Who is the exact recipient, which item is intended if not explicitly identified, and what is the deadline (date, time and zone)?")
    if re.fullmatch(rf"{_HEAD}(?:have {_ID} )?(?:read|share|transfer|send) {_ID}(?: (?:to|with) {_ID})? {_VAGUE_DEADLINE}",text,_FOLD):
        return ("time","What exact date, time and time zone is the deadline?")
    p=r"(?:she|he|they) (?:should|is to)"
    obj=rf"(?:read|share|transfer|send) (?:the )?{_ID}"
    tail=r"(?:, but only if (?:his|her|their) (?:share|transfer|read) succeeded)?"
    if (re.fullmatch(rf"(?:then )?{p} {obj} at {_ISO}{tail}",text,_FOLD)
            or re.fullmatch(rf"(?:then )?at {_ISO},? {p} {obj}{tail}",text,_FOLD)):
        return ("participant_reference","Who is the actor, which object is meant, and which earlier step must succeed if a condition was intended?")
    if re.fullmatch(rf"{_HEAD}(?:have {_ID} )?(?:read|share|send|transfer) {_ID}(?: (?:with|to) {_ID})? (?:today|tomorrow) at [0-9]{{1,2}}:[0-9]{{2}}(?: {_AMPM})?",text,_FOLD):
        return ("time_zone","What time zone should I use, and is that a.m. or p.m. if not stated?")
    return None
