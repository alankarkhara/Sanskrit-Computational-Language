"""Source-local reporting and address witnesses for chapter attribution."""
import re

from .english_arguments_rc4 import span
from .english_scene_turns_rc4 import _named, _SCENE
from .english_speech_rc4 import _NAME, tag, recipient_tag

_SUBJ=rf"(?P<speaker>{_NAME}|(?i:he|she|they|I|we))"
_REPORT=r"(?i:said|asked|replied|answered|added|exclaimed|whispered|murmured|cried|shouted|remarked)"
_DISC=(r"(?:(?i:(?:and|but)\s+)?(?i:(?:at length|at last|after a pause|finally|"
       r"secretly|quietly|then|thereupon|now|in answer)\s*,?\s+))?")
_ADV=r"(?:(?i:secretly|softly|quietly|finally|only|briefly|warmly)\s+)?"
_CTRL=(r"(?i:(?:began|managed|ventured|proceeded|paused|hesitated|went on)\s+to"
       r"|(?:went|deviated)\s+so\s+far\s+as\s+to)\s+(?i:say|ask|reply|answer|exclaim|whisper)")
_INTRO_END=r"\s*(?::|,|--|—)\s*$"
_PRE_CORE=re.compile(rf"^{_DISC}{_SUBJ}\s+{_ADV}(?P<verb>{_REPORT}|{_CTRL})"
                     r"(?:\s+(?i:to\s+(?:herself|himself|themselves|myself|ourselves)))?"
                     r"(?:[,]?\s+(?i:therefore|however|at last|at length|quietly|warmly|again))?"+_INTRO_END)
_CAP_NOM = r"(?i:the)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}"
_ENTITY = rf"(?:{_CAP_NOM}|{_NAME})"
_PERCEPTION = re.compile(
    rf"(?i:\bheard|\bto hear)\s+(?P<speaker>{_ENTITY})\s+(?i:say|ask|reply|murmur|whisper)"
    r"(?:\s+(?i:to\s+(?P<reflexive>itself|herself|himself|themselves)))?\s*[:,]$")
_CLEFT = re.compile(
    rf"(?i:(?:^|\bbut\s+)it\s+was)\s+(?P<speaker>{_NAME}),\s*(?i:who)"
    r"(?P<adjunct>[^.!?;:]{0,150}?)\s+(?i:cried|cried out|asked|said|called out|exclaimed|replied)"
    r"(?:\s+(?i:on seeing her|on seeing him|on seeing them|at once|softly|loudly))?\s*[:,]$")
_BY_SAYING = re.compile(
    rf"(?i:\bwhen|\bthen|\band)\s+(?P<speaker>{_NAME})\s+(?i:startled|surprised|interrupted|alarmed|stopped)"
    r"\s+(?i:her|him|them|me)\s*,?\s*(?i:by saying|by asking|by replying)\s*[:,]$")
_PARTICIPIAL = re.compile(
    rf"^{_SUBJ}\s+(?i:took up|began|returned to|continued|resumed|turned to)\s+"
    r"(?P<adjunct>[^.!?;:,]{1,90}),\s*(?i:saying|asking|replying|observing)"
    r"(?:,\s*(?i:in\s+(?:a|an|his|her)\s+[^.!?;:,]{1,55}),)?"
    r"\s*(?i:that)\s*$")
_BARE_BEGAN = re.compile(rf"^{_SUBJ}\s+(?P<adjunct>[^.!?;:]{{1,105}}?)\b(?i:began)\s*(?:--|—|:)\s*$")
_BLOCK_FRAME = re.compile(r"\b(?:not|never|cannot|might|would|could|if|whether|said|asked|told)\b",re.I)
_INNER_NAME = re.compile(r"\b[A-Z][a-z]+\b")
_CONTINUOUS_SUBJECT = re.compile(
    rf"^(?P<speaker>{_NAME})\s+(?i:thought|felt|considered|wondered|reflected|paused)"
    r"\s+(?P<same>he|she)\b(?P<continuation>[^.!?;:]{1,210}?)"
    rf",\s*(?i:and)\s+(?P=same)\s+{_REPORT}"
    r"(?:[,]?\s+(?i:therefore|at last|finally|quietly))?\s*[:,]$")
_COMMA_ADVERB=re.compile(rf"(?P<head>.+?),\s*(?i:quietly|warmly|softly|loudly|coldly|abruptly)[.!;]?$",re.S)
_ONSET=re.compile(
    rf"^{_SUBJ}\s+(?:(?i:here|then|at last|suddenly)\s+)?(?P<verb>(?i:burst)\s+(?i:forth|out))"
    r"(?:\s+(?i:with)\s+(?i:indignation|anger|delight|relief|impatience))?\s*[:!,]?$")
_NOT_ONSET=re.compile(r"\b(?:crying|laughing|weeping|singing|tears|laughter|song)\b",re.I)
_TAIL_QUAL=re.compile(r",[\s]*(?:and|but)[\s]+$",re.I)
_SENTENCE_PUNCT=re.compile(r"(?:[,!?]|[!?](?:\.|…){1,4})$")
_VOC_MEDIAL=re.compile(rf",\s*(?P<name>{_NAME}),\s+(?i:if|please|unless)\b")
_VOC_START=re.compile(rf"(?:^|[.!?]\s+)(?:(?i:now|well|oh)\s*,\s*)?(?:(?i:my dear|dear)\s+)?(?P<name>{_NAME}),\s+(?i:you|I|please|do|tell|listen|wait|come|go)\b")
_VOC_END=re.compile(rf",\s*(?P<name>{_NAME})(?:,\s+(?i:please))?\s*[.,!?]$")
_DIRECT_ADDRESS=re.compile(r"\b(?:you|your|yourself|do not|please)\b",re.I)
_LIST_OR_APPOS=re.compile(r"\b(?:including|namely|such as|my friend|my sister|my brother)\b|,\s+(?:and|or)\b",re.I)
_BLANK=re.compile(r"\n[ \t\r]*\n")
_STOPS=frozenset("then there now never when while once whether after before please listen".split())
_ANON=frozenset({"he","she","they","i","we"})


def _local(source,p,m,k):
    return span(source,p["start"]+m.start(k),p["start"]+m.end(k))


def _witness(source,p,m,kind):
    who=_local(source,p,m,"speaker")
    if who["text"].casefold() in _STOPS or not (_named(who) or who["text"].casefold() in _ANON
                                                or re.fullmatch(_CAP_NOM,who["text"])):return None
    groups=m.groupdict()
    target=groups.get("recipient")
    return dict(subject=who,frame=p,kind=kind,
                expanded_pronoun=who["text"].casefold() in _ANON and
                                 (kind=="source_linked_reporting_complement" or bool(target)),
                recipient=_local(source,p,m,"recipient") if target and not groups.get("other_recipient") else None,
                reflexive_speech=bool(groups.get("reflexive")))


def find_reporting_witnesses(source,nodes,target):
    """Open and closed reporting frames, not arbitrary nearby names."""
    a,b=target
    prev=next((n["source_span"] for n in reversed(nodes)
               if n["context"]=="ordinary_text" and n["source_span"]["end"]<=a),None)
    post=next((n["source_span"] for n in nodes
               if n["context"]=="ordinary_text" and n["source_span"]["start"]>=b),None)
    found=[]
    if prev:
        gap=source[prev["end"]:a];t=prev["text"]
        # The bounded clause splitter can group a bare heading with its
        # next sentence. Use only text after that heading, never before it.
        if heading:=_SCENE.match(t):
            line_end=t.find("\n",heading.end())
            if line_end!=-1 and t[line_end+1:].strip():
                rest=t[line_end+1:]
                base=prev["start"]+line_end+1+len(rest)-len(rest.lstrip())
                prev=span(source,base,prev["end"])
                t=prev["text"]
        if not gap.strip() and gap.count("\n")<=3 and len(t)<=320 and not _SCENE.search(t):
            m=_CONTINUOUS_SUBJECT.fullmatch(t)
            if m and re.search(r"\b[A-Z][a-z]+\b|\b(?:said|asked|told|rather than|whether|but)\b",
                               m["continuation"]): m=None
            m=m or recipient_tag(t,postposed=False) or _PRE_CORE.fullmatch(t)
            kind="terminal_reporting_clause"
            if not m:
                for pattern in (_PERCEPTION,_BY_SAYING,_CLEFT,_PARTICIPIAL,_BARE_BEGAN):
                    candidate=pattern.search(t)
                    if not candidate:continue
                    if pattern is _PERCEPTION:
                        before=t[:candidate.start()]
                        cue=t[candidate.start():candidate.start("speaker")].strip().casefold()
                        if re.search(r"\b(?:wanted|hoped|expected|imagined|wished|did not|never)\b",before,re.I):continue
                        if cue=="to hear" and not re.search(
                                r"\b(?:remarkable|surprising|strange|usual|out of the way|startling)\b",
                                before,re.I):continue
                    middle=candidate.groupdict().get("adjunct") or ""
                    if _BLOCK_FRAME.search(middle) or _INNER_NAME.search(middle):continue
                    if pattern is _BARE_BEGAN and "--" not in middle and "—" not in middle:continue
                    m=candidate;kind="source_linked_reporting_complement";break
            if not m:
                # A terminal reporting complement may follow a comma-delimited
                # adjunct whose embedded names do not supply the speech agent.
                for sep in re.finditer(",",t):
                    suffix=t[sep.end():]
                    lead=t[:sep.start()]
                    if len(lead)<8 or _TAIL_QUAL.search(lead):continue
                    m=recipient_tag(suffix.lstrip(),postposed=False) or _PRE_CORE.fullmatch(suffix.lstrip())
                    if m:
                        z=prev["start"]+sep.end()+len(suffix)-len(suffix.lstrip())
                        w=_witness(source,span(source,z,prev["end"]),m,"reporting_after_adjunct")
                        if w:found.append(w)
                        m=None
                        break
            if not m and not found and not _NOT_ONSET.search(t):
                m=_ONSET.fullmatch(t)
                kind="overt_vocal_onset"
            if m:
                w=_witness(source,prev,m,kind)
                if w:found.append(w)
    if post:
        gap=source[b:post["start"]];t=post["text"]
        if (not gap.strip() and not _BLANK.search(gap) and len(t)<=280
                and _SENTENCE_PUNCT.search(source[a+1:b-1].rstrip()) and not _SCENE.search(t)):
            m=tag(t,postposed=True)
            # Manner supplements can be comma-separated.
            if m is None and (aux:=_COMMA_ADVERB.fullmatch(t)):
                m=tag(aux["head"],postposed=True)
            if m:
                w=_witness(source,post,m,"postposed_reporting_tag")
                if w:found.append(w)
    return found


def find_addressee(source,target):
    """Explicit vocatives only, including a medial address after an imperative."""
    a,b=target
    body=source[a+1:b-1]
    picks=[]
    for pat in (_VOC_START,_VOC_MEDIAL,_VOC_END):
        for m in pat.finditer(body):
            prefix=body[:m.start("name")]
            if pat is not _VOC_START:
                if not _DIRECT_ADDRESS.search(prefix) or _LIST_OR_APPOS.search(prefix):continue
                if re.search(r"\b[A-Z][a-z]+\s*,\s*$",body[:m.start()]):continue
            p=span(source,a+1+m.start("name"),a+1+m.end("name"))
            if _named(p):picks.append(p)
    return picks
