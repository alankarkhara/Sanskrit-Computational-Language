"""Quote-relative role anchors from native reports and bounded text frames."""
import re

from .clause_interpretation_rc4 import span
from .english_scene_turns_rc4 import _named, _SCENE
from .english_speech_rc4 import _NAME, needs_referent

_PERSON=rf"(?:{_NAME}|(?i:he|she|they|we|I)|(?i:the)\s+[a-z]+(?:\s+[a-z]+){{0,2}})"
_VERB=r"(?i:said|asked|replied|answered|added|exclaimed|murmured|cried|shouted|whispered|remarked|muttered)"
_MANNER=(r"(?i:(?:(?:rather|very|quite|most)\s+)?[a-z]+ly|"
         r"in\s+a\s+[a-z]+\s+(?:tone|voice|manner)|with\s+(?:a|an)\s+"
         r"(?:(?:[a-z]+)\s+){0,2}(?:sigh|smile|laugh|nod|gesture))")
_AFTER_HEAD=(
    re.compile(rf"^{_VERB}\s+(?P<who>{_PERSON})(?=\s*[,;!?]|\s+(?i:with|in)\b|[.]|$)"
               rf"(?:\s*,?\s*{_MANNER})?(?=\s*(?:[,;.!?]|$))"),
    re.compile(rf"^(?P<who>{_PERSON})\s+{_VERB}\b(?:\s*,?\s*{_MANNER})?(?=\s*(?:[,;.!?]|$))"),
)
_TEMPORAL=re.compile(
    rf"^(?i:no sooner|hardly|scarcely)\s+[^!?;:]{{1,115}}?,?\s+"
    rf"(?i:than|when)\s+(?P<who>{_PERSON})\s+{_VERB}\s*[:,]$")
_CONTINUATION=re.compile(
    rf"^(?P<who>{_PERSON})\s+(?:(?:[^.!?;:]{{1,110}}?)\band\s+)?"
    r"(?:(?i:then|once again)\s*,?\s*)?(?:(?i:with)\s+[^.!?;:,]{1,42},\s*)?"
    r"(?i:went on|continued|resumed)\s*[.,:]?$")
_REFLEXIVE=re.compile(r"\b(?:saying|muttering|whispering)\s+to\s+(?P<to>herself|himself|myself|themselves)\s*[:,]?$",re.I)
_VOCATIVE_Q=re.compile(
    rf"(?:^|[.!?]\s+)(?:(?i:oh|now|well),\s+)?(?P<to>{_NAME}),\s+"
    r"(?i:are|have|can|could|will|would|did|do|shall|should)\s+you\b")
_BREAK=re.compile(r"\n[\t \r]*\n")
_PRON={"he","she","they","we","i","you","himself","herself","themselves","myself"}


def _ref(p):
    return _named(p) or needs_referent(p["text"]) or p["text"].casefold() in _PRON


def _within(inner,outer):
    return outer["start"]<=inner["start"]<inner["end"]<=outer["end"]


def _safe_between(source,l,r,paragraph=False):
    text=source[l:r]
    return not text.strip(" \r\n\t,") and (paragraph or not _BREAK.search(text))


def source_anchors(source,nodes,target,adjacent_quote=False):
    """Return quote-indexed role mentions without assigning character names."""
    a,b=target
    quote=span(source,a,b)
    plain=[n["source_span"] for n in nodes if n["context"]=="ordinary_text"]
    body=source[a+1:b-1]
    result=[]
    def keep(role,mention,witness,rule):
        if _ref(mention) and _within(mention,witness):
            result.append(dict(role=role,mention=mention,witness=witness,rule=rule))
    # The earlier graph lost these role spans when it only consumed the
    # chapter-specific reporting witnesses, not the native attributions.
    for n in nodes:
        z=n["source_span"]
        if n["context"]!="quoted_data" or not a<z["start"]<=z["end"]<b:continue
        for att in n["attributions"]:
            if (att["kind"]!="direct_speech_candidate" or not att["direct_scope_complete"]
                    or att["speaker_conflict"]):continue
            for role,k in (("speaker","speaker_candidates"),("addressee","addressee_candidates")):
                for p in att[k]:
                    f=next((x for x in plain if _within(p,x)),quote)
                    keep(role,p,f,"native_direct_speech_role")
    pre=next((p for p in reversed(plain) if p["end"]<=a),None)
    post=next((p for p in plain if p["start"]>=b),None)
    if (post and len(post["text"])<=280 and _safe_between(source,b,post["start"])
            and (re.search(r"[,!?](?:[.…]+)?$",body.rstrip()) or "," in source[b:post["start"]])
            and not _SCENE.search(post["text"])):
        # A direct postposed head need not consume an entire narration
        # sentence. The bounded manner adjunct is not the speaker.
        for pattern in _AFTER_HEAD:
            if m:=pattern.match(post["text"]):
                who=span(source,post["start"]+m.start("who"),post["start"]+m.end("who"))
                w=span(source,post["start"],post["start"]+m.end())
                if _ref(who):keep("speaker",who,w,"overt_reporting_head");break
    if pre and len(pre["text"])<=270 and _safe_between(source,pre["end"],a,paragraph=True):
        t=pre["text"]
        if heading:=_SCENE.match(t):
            e=t.find("\n",heading.end())
            if e!=-1 and t[e+1:].strip():
                rest=t[e+1:];left=pre["start"]+e+1+len(rest)-len(rest.lstrip())
                pre=span(source,left,pre["end"]);t=pre["text"]
        if not _SCENE.search(t):
            if m:=_TEMPORAL.fullmatch(t):
                keep("speaker",span(source,pre["start"]+m.start("who"),pre["start"]+m.end("who")),
                     pre,"temporal_reporting_clause")
            elif (adjacent_quote and (m:=_CONTINUATION.fullmatch(t))
                    and not re.search(r"\b(?:not|never|if|unless|would|could|might)\b",t,re.I)):
                keep("speaker",span(source,pre["start"]+m.start("who"),pre["start"]+m.end("who")),
                     pre,"explicit_speech_continuation")
            if m:=_REFLEXIVE.search(t):
                keep("addressee",span(source,pre["start"]+m.start("to"),pre["start"]+m.end("to")),
                     pre,"reflexive_address")
    for m in _VOCATIVE_Q.finditer(body):
        p=span(source,a+1+m.start("to"),a+1+m.end("to"))
        if _named(p):keep("addressee",p,quote,"vocative_before_addressed_question")
    return list({(x["role"],x["mention"]["start"],x["mention"]["end"]):x for x in reversed(result)}.values())
