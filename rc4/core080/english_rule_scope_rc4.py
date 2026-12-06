"""Review-only, source-spanned logical relations from bounded policy prose."""
from __future__ import annotations
import re
from .paragraph_rc4 import rule

_PRIORITY=re.compile(
    r"(?P<upper>[^.!?]{4,480}?)\s+shall\s+be\s+(?P<rank>the\s+(?:supreme|controlling|prevailing)"
    r"\s+[^;.!?]+)\s*;\s*and\s+(?P<bound>[^,;.!?]+?)\s+shall\s+be\s+bound\s+thereby,\s*"
    r"(?P<lower>[^;.!?]+?)\s+notwithstanding",re.I)
_POWER=re.compile(
    r"(?P<holder>[^,;.!?]{2,100}?)\s+shall\s+have\s+(?:the\s+)?power\s+to\s+"
    r"(?P<grant>[^;.!?]+)\s*;\s*(?:and\s+)?nothing\s+in\s+(?P<instrument>[^;.!?]{2,90}?)\s+"
    r"shall\s+be\s+(?:so\s+)?(?:construed|interpreted)\s+(?:as\s+)?to\s+"
    r"(?:prejudice|impair|affect)\s+(?P<saved>[^;.!?]+)",re.I)
_ELIG_OPEN=r"(?P<quantifier>no)\s+(?P<person>[^,;.!?]{2,60}?)\s+shall\s+be\s+(?P<role>[^,;.!?]{2,70}?)\s+"
_ELIG_UNLESS=re.compile(_ELIG_OPEN+r"unless\s+(?P<requirements>[^;.!?]+)",re.I)
_ELIG_LEGACY=re.compile(_ELIG_OPEN+
    r"who\s+shall\s+not\s+(?P<first>have\s+[^,;.!?]+),\s*and\s+"
    r"(?P<second>been\s+[^,;.!?]+),\s*and\s+who\s+shall\s+not,\s*"
    r"when\s+(?P<when>[^,;.!?]+),\s*(?P<third>be\s+[^;.!?]+)",re.I)
_APPOINT=re.compile(
    r"(?P<quantifier>each)\s+(?P<holder>[^,;:?!\.]+?)\s+shall\s+appoint,\s*"
    r"(?P<procedure>(?:in\s+such\s+manner\s+)?as\s+[^,;:?!\.]+),\s*"
    r"a\s+number\s+of\s+(?P<plural>[A-Za-z-]+),?\s+equal\s+to\s+"
    r"(?P<count>[^:;.!?]{4,190}):\s*but\s+no\s+(?P<exceptions>[^;:?!\.]+?)\s+"
    r"shall\s+be\s+appointed\s+(?:an?\s+)?(?P<singular>[A-Za-z-]+)",re.I)

def span(source,a,b):
    return dict(start=a,end=b,text=source[a:b])

def _trim(s,a,b):
    while a<b and (s[a].isspace() or s[a] in ",;"):a+=1
    while a<b and (s[b-1].isspace() or s[b-1] in ",;"):b-=1
    return span(s,a,b)

def _chunks(source,loc,pattern):
    start=loc["start"]; end=loc["end"]
    out=[]; previous=start
    for m in re.finditer(pattern,source[start:end],re.I):
        arm=_trim(source,previous,start+m.start())
        if arm["start"]==arm["end"]:return []
        out.append(arm);previous=start+m.end()
    last=_trim(source,previous,end)
    return out+[last] if last["start"]<last["end"] else []

def _without_noise_punct(t):
    return t[:-1].rstrip() if t[-1:] in ".!" else t

def _candidate(source,a,b,quoted,nodes):
    """Match a single intact rule scope and embed exact supporting source spans."""
    text=_without_noise_punct(source[a:b].strip())
    if not text or text[-1]=="?" or any(n["kind"] in {"question","polite_question","example_question"} for n in nodes):return None
    def loc(m,key):
        return _trim(source,a+m.start(key),a+m.end(key))
    def build(kind,**data):
        return dict(kind=kind,span=span(source,a,a+len(text)),context="quoted_data" if quoted else "ordinary_text",
                    authority_inferred=rule("clause_analysis_confers_authority",quoted=quoted),
                    verified=False,**data)

    if m:=_PRIORITY.fullmatch(text):
        upper=loc(m,"upper")
        priority=_chunks(source,upper,r"\s*[;,]\s*and\s+")
        lower=loc(m,"lower")
        if not priority or not re.search(r"\b(?:contrary|conflicting|inconsistent)\b",lower["text"],re.I):return None
        return build("priority",preferred_sources=priority,displaced_source=lower,
                     bound_participants=loc(m,"bound"),relation="overrides_on_conflict_only",
                     priority_language=loc(m,"rank"))

    if m:=_POWER.fullmatch(text):
        return build("power_with_savings",holder=loc(m,"holder"),authorized_activity=loc(m,"grant"),
                     separate_savings_instrument=loc(m,"instrument"),preserved_claims=loc(m,"saved"),
                     force="power_conferred_not_duty",savings_scope="construction_of_instrument")

    if m:=_ELIG_LEGACY.fullmatch(text):
        arms=[dict(predicate=loc(m,k),time=loc(m,"when") if k=="third" else None,
                   polarity="required_positive_condition") for k in ("first","second","third")]
        if re.search(r"\battained\s+to\s+the\s+age\s+of\b",arms[0]["predicate"]["text"],re.I):
            arms[0]["comparison"]="minimum_age_attained"
        if re.search(r"\byears?\b",arms[1]["predicate"]["text"],re.I):
            arms[1]["comparison"]="required_duration_already_met"
        return build("necessary_conditions",connective="all",sufficient=False,
                     population=loc(m,"person"),role=loc(m,"role"),conditions=arms,
                     construction="negative_exclusion_with_required_conditions")

    if m:=_ELIG_UNLESS.fullmatch(text):
        scope=loc(m,"requirements")
        if re.search(r"\bor\b|[()]",scope["text"],re.I):return None
        arms=_chunks(source,scope,r"\s*,\s*and\s+|\s*,\s*|\s+and\s+")
        if not arms or len(arms)>6:return None
        return build("necessary_conditions",connective="all",sufficient=False,
                     population=loc(m,"person"),role=loc(m,"role"),
                     conditions=[dict(predicate=z,time=None,polarity="required_positive_condition") for z in arms],
                     construction="negative_exclusion_unless_conditions_hold")

    if m:=_APPOINT.fullmatch(text):
        if m["singular"].casefold()+"s"!=m["plural"].casefold():return None
        exclusion_groups=_chunks(source,loc(m,"exceptions"),r"\s*,\s*or\s+")
        exclusions=[]
        for g in exclusion_groups:
            # A qualified person is one category. Do not flatten alternatives
            # inside the qualification into separate excluded populations.
            if re.match(r"(?:person|employee|officer)\s+(?:holding|with|on|who)\b",g["text"],re.I):
                exclusions.append(g)
            else: exclusions.extend(_chunks(source,g,r"\s+or\s+"))
        if not exclusions or any(re.search(r"\band\b|,",x["text"],re.I) for x in exclusions):return None
        return build("duty_with_exclusions",quantifier="each",holder=loc(m,"holder"),appointed_role=loc(m,"singular"),
                     procedural_scope=loc(m,"procedure"),count=dict(op="equals",source=loc(m,"count")),
                     exclusions=exclusions,exclusion_connective="any",exclusion_scope="eligibility_for_same_appointment")
    return None

def normative_evidence(source,nodes):
    """Collect bounded rule readings without adopting the document as policy."""
    # Retain semicolon-separated nodes only within the same sentence and quote.
    # No relation may borrow a component from another sentence/quotation.
    groups=[]; batch=[]
    for n in nodes:
        if batch:
            prev=batch[-1];gap=source[prev["source_span"]["end"]:n["source_span"]["start"]]
            if (prev["source_span"]["text"][-1:]!=";" or prev["context"]!=n["context"]
                    or gap.strip() or re.search(r"\n\s*\n",gap)):
                groups.append(batch);batch=[]
        batch.append(n)
    if batch:groups.append(batch)
    rules=[]
    for g in groups:
        a=g[0]["source_span"]["start"];b=g[-1]["source_span"]["end"]
        if b-a>1000:continue
        k=_candidate(source,a,b,g[0]["context"]=="quoted_data",g)
        if k:rules.append(k)
    return dict(state="role_evidence" if rules else "unsupported",rules=rules,executable_candidates=[])
