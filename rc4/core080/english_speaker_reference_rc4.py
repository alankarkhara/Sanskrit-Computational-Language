"""Conservative, source-spanned speaker-reference hypotheses for English prose.

No identity is verified. These readings neither replace the syntactic subject
nor propagate into the workflow or explicit first-person binding.
"""
import re

from .english_arguments_rc4 import span
from .english_speech_rc4 import _NAME, _RESERVED, needs_referent, tag

_PRONOUN = {"she": "her", "he": "his"}
_POSE = re.compile(
    rf"(?i:^with)\s+(?P<poss>her|his)\s+(?i:hand|hands|arm|arms)\s+"
    rf"(?i:round|around|on|upon|about)\s+(?P<other>{_NAME})\s*,")
_TOPIC = re.compile(
    rf"^(?P<name>{_NAME})\s+(?:sat|stood|looked|listened|paused|peered|"
    r"wondered|pondered|thought|smiled|frowned|hesitated|waited|stared|turned)\b")
_GENERIC = re.compile(r"^It\s+(?:is|was)\s+[a-z]+\s+to\b", re.I)
_HONORIFIC = re.compile(rf"^(?P<title>Mr|Mrs|Ms|Miss|Master)\.?\s+(?P<name>[A-Z][a-z]+(?:\s+[A-Z][a-z]+){{0,2}})\s*!$")
_SALUTATION = re.compile(r"^(?P<title>Sir|Madam|Madame|Mademoiselle|Mister|Miss)\s*!$")
_MASC = frozenset({"mr","master","sir","mister"})
_FEM = frozenset({"mrs","ms","miss","madam","madame","mademoiselle"})
_ROLE = re.compile(r"^the\s+(?:(?:young|old|younger|older|tall|short)\s+)?(?P<role>man|woman|gentleman|lady|boy|girl)$", re.I)
_ROLE_CLASS = {"man":0,"gentleman":0,"boy":0,"woman":1,"lady":1,"girl":1}
_BLANK = re.compile(r"\n[\t\r ]*\n")


_EXPLICIT_NARRATOR = re.compile(rf"^(?:My name is\s+(?P<plain>{_NAME})\.|I,\s+(?P<appositive>{_NAME}),\s+[a-z])")
_SCENE_BREAK = re.compile(r"(?im)^\s*(?:chapter\s+[ivxlcdm0-9]+\b|scene\s+\d+\b|[*#_]{3,})")
_CONTRAST_NEG = re.compile(
    rf"^(?P<topic>{_NAME})\s+did not\s+(?P<stem>rise|stand|sit|move|leave)\s*[.!]$")
_CONTRAST_POS = {
    "rise":"rose", "stand":"stood", "sit":"sat", "move":"moved", "leave":"left",
}
_REPORTED_FRAGMENT = re.compile(
    rf"^(?:(?:But|And)\s+)?(?P<label>(?i:the)\s+[A-Z][a-z]+|{_NAME})\s+"
    r"(?:had\s+)?(?:avowed|admitted|explained|stated|said|confessed|declared)"
    r'(?:\s+to\s+(?:me|us))?\s+that(?:,?\s+[^.!?;:"“”]{1,240}?)?'
    r"\b(?:compelled|forced|required|prompted|obliged)\s+(?:him|her)\s+to\s*$", re.I)
_FRAGMENT_START = re.compile(r"^[a-z]")


def _name_ok(text):
    return (re.fullmatch(_NAME,text) is not None and
            all(s.casefold() not in _RESERVED|{"it","i","we","you","he","she","they"}
                for s in text.removesuffix(".").split()))


def _gender_class(title):
    t=title.casefold()
    return 0 if t in _MASC else 1 if t in _FEM else None


def _quote_subject(nodes,a,b):
    """Return one agreed syntactic subject; conflicts and incomplete quotes fail."""
    found={}
    for node in nodes:
        p=node["source_span"]
        if p["start"]<=a or p["end"]>b or node["context"]!="quoted_data":continue
        for att in node["attributions"]:
            if att["kind"]!="direct_speech_candidate":continue
            if att["speaker_conflict"] or not att["direct_scope_complete"]:return None
            for cand in att["speaker_candidates"]:
                found[cand["text"].casefold()]=cand
    return next(iter(found.values())) if len(found)==1 else None


def _pose_topic(source,nodes,a,subject):
    pronoun=subject["text"].casefold()
    if pronoun not in _PRONOUN:return None
    previous=[n["source_span"] for n in nodes if n["context"]=="ordinary_text"
              and n["source_span"]["end"]<=a]
    if len(previous)<2:return None
    lead=previous[-1]
    if source[lead["end"]:a].strip() or _BLANK.search(source[lead["end"]:a]):return None
    match=_POSE.match(lead["text"])
    if not match or match["poss"].casefold()!=_PRONOUN[pronoun]:return None
    if not (lead["start"]<=subject["start"]<subject["end"]<=lead["end"]):return None
    # Only the named object of the posture phrase is allowed as a new
    # participant. Illustrative 'It is ... to ...' can intervene without
    # contributing a competing referent.
    if re.search(r"\b[A-Z][a-z]+\b",lead["text"][match.end():]):return None
    skipped=[]
    for p in reversed(previous[:-1]):
        if lead["start"]-p["end"]>350 or _BLANK.search(source[p["end"]:lead["start"]]):return None
        gap=source[p["end"]:(skipped[-1]["start"] if skipped else lead["start"])]
        if gap.strip():return None
        if _GENERIC.match(p["text"]):
            if len(skipped)>=1 or re.search(r"\b[A-Z][a-z]+\b",p["text"][2:]):return None
            skipped.append(p);continue
        t=_TOPIC.match(p["text"])
        if not t or not _name_ok(t["name"]) or t["name"].casefold()==match["other"].casefold():return None
        if re.search(r"\b[A-Z][a-z]+\b",p["text"][t.end():]):return None
        name=span(source,p["start"]+t.start("name"),p["start"]+t.end("name"))
        return name,[p,lead],"same_topic_with_contrasting_pose_participant"
    return None


def _apposition(source,nodes,a,subject):
    desc=subject["text"]
    if not needs_referent(desc):return None
    pat=re.compile(rf"^(?P<name>{_NAME}),\s*(?i:{re.escape(desc)})\s*,")
    # A descriptive alias must be explicit in the preceding paragraph
    # text, not imported from world knowledge or found inside dialogue.
    eligible=[]
    target=min(a,subject["start"])
    for n in nodes:
        p=n["source_span"]
        if n["context"]!="ordinary_text" or not 0<=target-p["end"]<=240:continue
        if _BLANK.search(source[p["end"]:target]) or re.search(r'["“”«»]',source[p["end"]:target]):continue
        m=pat.match(p["text"])
        if m and _name_ok(m["name"]):eligible.append((p,span(source,p["start"]+m.start("name"),p["start"]+m.end("name"))))
    if len(eligible)==1:
        p,name=eligible[0]
        return name,[p,subject],"explicit_descriptive_apposition"
    return None


def _greeting(source,nodes,previous,a,b,subject):
    if previous is None:return None
    c,d,closed=previous
    if not closed:return None
    addressed=_HONORIFIC.fullmatch(source[c+1:d-1])
    reply=_SALUTATION.fullmatch(source[a+1:b-1])
    described=_ROLE.fullmatch(subject["text"])
    if not (addressed and reply and described):return None
    rest=source[d:a]
    # Separate turns require exactly the first tag followed by a paragraph
    # break. Any intervening narration or third-person name defeats this rule.
    parts=re.fullmatch(r"\s*(?P<tag>[^\n]{1,95}?)\s*\n[\t\r ]*\n\s*",rest)
    if not parts:return None
    m=tag(parts["tag"],postposed=True)
    if not m or not _name_ok(m["speaker"]):return None
    prior_tag=_quote_subject(nodes,c,d)
    if not prior_tag or prior_tag["text"]!=m["speaker"]:return None
    target_type=_gender_class(addressed["title"])
    if (target_type!=_ROLE_CLASS[described["role"].casefold()]
            or target_type==_gender_class(reply["title"])):return None
    if addressed["name"].casefold() in {v.casefold() for v in prior_tag["text"].split()}:return None
    name=span(source,c+1+addressed.start("name"),c+1+addressed.end("name"))
    return name,[span(source,c,d),prior_tag,subject],"adjacent_reciprocal_salutation"


def _narrator_name(source,nodes,a,subject):
    """Use explicit self-identification in locally continuous narration only."""
    if subject["text"].casefold()!="i":return None
    names={}
    for n in nodes:
        p=n["source_span"]
        if n["context"]!="ordinary_text" or not 0<=a-p["end"]<=1600:continue
        if _SCENE_BREAK.search(source[p["end"]:a]):continue
        m=_EXPLICIT_NARRATOR.match(p["text"])
        if not m:continue
        key="plain" if m["plain"] else "appositive"
        if _name_ok(m[key]):
            names[m[key].casefold()]=(span(source,p["start"]+m.start(key),p["start"]+m.end(key)),p)
    if len(names)!=1:return None
    name,anchor=next(iter(names.values()))
    return name,[anchor,subject],"explicit_narrator_self_identification"


def _contrasted_topic(source,nodes,a,subject):
    """One adjacent subject remains after an overt two-part action contrast."""
    if subject["text"].casefold() not in _PRONOUN or subject["start"]<a:return None
    ordinary=[n["source_span"] for n in nodes if n["context"]=="ordinary_text" and
              n["source_span"]["end"]<=a]
    if len(ordinary)<2:return None
    first,last=ordinary[-2:]
    between=source[last["end"]:a]
    if (not _BLANK.search(between) or between.strip() or between.count("\n")>3
            or source[first["end"]:last["start"]].strip()
            or _BLANK.search(source[first["end"]:last["start"]])):return None
    neg=_CONTRAST_NEG.fullmatch(last["text"])
    if not neg or not _name_ok(neg["topic"]):return None
    stem=_CONTRAST_POS[neg["stem"]]
    pos=re.fullmatch(rf"(?P<other>{_NAME})\s+[^.!?;]{{0,95}}?\b{stem}\b[^.!?;]{{0,50}}[.]",
                     first["text"])
    if not pos or not _name_ok(pos["other"]) or pos["other"].casefold()==neg["topic"].casefold():return None
    if re.search(r"\b[A-Z][a-z]+\b|\b(?:not|never|if|said|asked|might|could|would|should)\b",
                 first["text"][pos.end("other"):]):return None
    name=span(source,last["start"]+neg.start("topic"),last["start"]+neg.end("topic"))
    return name,[first,last,subject],"adjacent_contrast_topic"


def _reported_fragment(source,nodes,a,b):
    """Record who is reported as the source of a bounded embedded quotation."""
    body=source[a+1:b-1]
    if not _FRAGMENT_START.match(body) or re.search(r"['\"‘’“”.!?;:]",body):return None
    lead=next((n["source_span"] for n in reversed(nodes)
               if n["context"]=="ordinary_text" and n["source_span"]["end"]<=a),None)
    if not lead or source[lead["end"]:a].strip() or _BLANK.search(source[lead["end"]:a]):return None
    m=_REPORTED_FRAGMENT.fullmatch(lead["text"])
    if not m or not re.fullmatch(r"(?:[Tt]he\s+)?[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}",m["label"]):return None
    if re.search(r"\b[A-Z][a-z]+\b|\b(?:said|wrote|quoted|asked|told|reported)\b",
                 lead["text"][m.end("label"):m.end()].split(" that",1)[-1]):return None
    label=m["label"]
    if not label.casefold().startswith("the ") and not _name_ok(label):return None
    post=next((n["source_span"] for n in nodes if n["context"]=="ordinary_text"
               and n["source_span"]["start"]>=b),None)
    if post and not source[b:post["start"]].strip():
        # A postposed tag is stronger evidence than this fallback; never
        # promote the surrounding sentence's reporter over a local tag.
        if tag(post["text"].lstrip(" ,"),postposed=True):return None
    witness=span(source,lead["start"]+m.start("label"),lead["start"]+m.end("label"))
    return witness,[lead],"embedded_reported_source_label"


def speaker_references(source,nodes,quotes):
    """Emit named candidates only for supported, nonconflicting local frames."""
    result=[]
    for i,(a,b,closed) in enumerate(quotes):
        subject=_quote_subject(nodes,a,b) if closed else None
        if not closed:continue
        if subject is None:
            # No fallback when a real speech tag already supplies multiple,
            # conflicting or structurally incomplete subjects.
            if any(x["kind"]=="direct_speech_candidate" and x["speaker_candidates"]
                   for n in nodes if a<n["source_span"]["start"] and n["source_span"]["end"]<=b
                   for x in n["attributions"]):continue
            readings=[_reported_fragment(source,nodes,a,b)]
        elif needs_referent(subject["text"]):
            readings=[_apposition(source,nodes,a,subject)]
            readings.append(_greeting(source,nodes,quotes[i-1] if i else None,a,b,subject))
        elif subject["text"].casefold() in _PRONOUN:
            readings=[_pose_topic(source,nodes,a,subject),_contrasted_topic(source,nodes,a,subject)]
        elif subject["text"].casefold()=="i":
            readings=[_narrator_name(source,nodes,a,subject)]
        else:continue
        picks=[x for x in readings if x]
        if len({x[0]["text"].casefold() for x in picks})!=1:continue
        candidate,evidence,rule=picks[0]
        result.append(dict(kind="speaker_reference_candidate",rule=rule,speaker=candidate,
                           quoted_subject=subject,attribution=("reported_source" if subject is None else "contextual_speaker"),
                           speech_scope=span(source,a+1,b-1),
                           evidence=evidence,verified=False,authority_inferred=False))
    return dict(state="candidate_evidence" if result else "unsupported",
                items=result,executable_candidates=[])
