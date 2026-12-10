"""Bounded English speech-tag constructions; no identity guessing."""
import re

_NAME = r"(?:(?:Mr|Mrs|Ms|Dr|Prof)\.\s+)?[A-Z][a-z]+(?:[ -][A-Z][a-z]+){0,2}"
_PRONOUN = r"(?i:I|he|she|they|we|you|someone|somebody)"
_DESCRIPTION = r"(?i:the\s+[a-z]+(?:[ -][a-z]+){0,2})"
_SUBJECT = rf"(?P<speaker>{_DESCRIPTION}|{_PRONOUN}|{_NAME})"
_VERB = r"(?i:said|asked|replied|answered|added|remarked|whispered|murmured|exclaimed|shouted|cried)"
_MANNER = r"(?i:(?:(?:very|rather|quite|more)\s+)?[a-z]{2,22}ly)"
_FRAME = r"(?:(?i:and then|and now|then|now)\s+)?"
_RELATIVE = r"(?:,\s*(?i:who|whose)\s+[^,.;:!?]{1,160},\s*|\s+)"
_SUPPLEMENT = r"(?:(?i:as if|as though)|(?i:looking|turning|making|taking|putting|folding|inclining|shaking|raising|lowering|smiling|sighing|nodding|glancing|walking))"
_RIGHT = (r"(?:\s+" + _MANNER + r")?(?:,\s*" + _SUPPLEMENT
          + r"(?:\s+[^.;!?]{1,140})?)?\s*[,!.;]?")
_PRE = re.compile(rf"^{_FRAME}{_SUBJECT}{_RELATIVE}"
                  rf"(?:{_VERB}|(?i:managed|began|went on)\s+(?i:to say|to ask|to reply|to answer|to add|to whisper|to exclaim))"
                  rf"(?:\s+{_MANNER})?\s*[:,]$")
_POST_SUBJ = re.compile(rf"^{_SUBJECT}\s+{_VERB}{_RIGHT}$")
_POST_INVERTED = re.compile(rf"^{_VERB}\s+{_SUBJECT}{_RIGHT}$")
_PRONOUN_COORD = re.compile(rf"(?P<speaker>{_PRONOUN})\s+[^,.;:!?]{{1,75}}?,?\s+(?i:and)\s+{_VERB}\s*[:,]$")
_RESERVED = frozenset("when if once before after while as although because though then until and but "
                      "this that here there someone somebody nobody everyone nothing".split())
_DESC_RE = re.compile(_DESCRIPTION)


def tag(text, *, postposed):
    """Match a grammatical source span, not an independently verified speaker."""
    if postposed:
        hit = _POST_INVERTED.fullmatch(text) or _POST_SUBJ.fullmatch(text)
    else:
        hit = _PRE.fullmatch(text)
        if hit is None and re.match(r"(?i)^(?:with|after|before|while|as)\b", text):
            # Require a comma-delimited main subject after the fronted phrase.
            hit = next((m for m in _PRONOUN_COORD.finditer(text)
                        if text[:m.start()].rstrip().endswith(",")), None)
    if hit and hit["speaker"].casefold() not in _RESERVED:
        return hit
    return None


def needs_referent(text):
    """Descriptions identify a role in the clause, not a named person."""
    return _DESC_RE.fullmatch(text) is not None


def is_third_person_reference(text):
    return text.casefold() in {"he", "she", "they", "someone", "somebody"}


# Shared grammar for an overt reporting subject and recipient. Optional
# manner/supplement slots do not redefine either participant.
_RECIPIENT = rf"(?P<recipient>{_NAME})(?:\s+(?i:and|or)\s+(?P<other_recipient>{_NAME}))?"
_RECIPIENT_TAIL = (
    rf"(?:\s+{_MANNER})?"
    r"(?:,\s*(?i:(?:(?:never|still|not|quietly|softly)\s+){0,2})"
    r"(?P<supplement>(?i:[a-z]+ing|as\s+if|as\s+though)\b[^.!?:;]{0,145}?))?"
)
_TO_RECIPIENT = rf"(?:\s+{_MANNER})?\s+(?i:to)\s+{_RECIPIENT}"
_OBJECT_VERB = r"(?i:told|asked|warned|reminded|reassured)"
_O_NEW_VERB = r"(?i:said|asked|replied|answered|added|remarked|whispered|murmured|exclaimed|shouted|cried|spoke|muttered|yelled)"
_OREC_PRE = (
    re.compile(rf"^{_FRAME}{_SUBJECT}\s+{_O_NEW_VERB}{_TO_RECIPIENT}{_RECIPIENT_TAIL}\s*[:,]$"),
    re.compile(rf"^{_FRAME}{_SUBJECT}\s+{_OBJECT_VERB}\s+{_RECIPIENT}{_RECIPIENT_TAIL}\s*[:,]$"),
)
_OREC_POST = (
    re.compile(rf"^{_SUBJECT}\s+{_O_NEW_VERB}{_TO_RECIPIENT}{_RECIPIENT_TAIL}\s*[,!.;]?$"),
    re.compile(rf"^{_O_NEW_VERB}\s+{_SUBJECT}{_TO_RECIPIENT}{_RECIPIENT_TAIL}\s*[,!.;]?$"),
    re.compile(rf"^{_SUBJECT}\s+{_OBJECT_VERB}\s+{_RECIPIENT}{_RECIPIENT_TAIL}\s*[,!.;]?$"),
)
_SUPPLEMENT_SWITCH = re.compile(r"\b(?:said|asked|told|replied|answered|whispered|wrote)\b",re.I)


def recipient_tag(text, *, postposed):
    """Recognize a source-local, overt recipient without guessing its identity."""
    for pattern in _OREC_POST if postposed else _OREC_PRE:
        if m:=pattern.fullmatch(text):
            if m["speaker"].casefold() in _RESERVED:continue
            if m["supplement"] and _SUPPLEMENT_SWITCH.search(m["supplement"]):continue
            return m
    return None
