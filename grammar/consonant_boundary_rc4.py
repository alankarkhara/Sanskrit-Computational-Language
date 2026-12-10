"""Small, forward-replayable final stop voicing before an explicit vowel."""
from .sandhi_rc4 import SandhiError, _token

_SOURCE="https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.39.htm"
_VOWEL_INITIAL=frozenset("aāiīuūṛṝeo")
_VOICE={"t":"d","k":"g","ṭ":"ḍ","p":"b"}


def derive_voicing(left,right):
    a,b=_token(left),_token(right)
    # No aspirate/cluster normalization or preconsonantal application.
    if a[-1] not in _VOICE or b[0] not in _VOWEL_INITIAL:
        raise SandhiError("no supported final stop to vowel boundary")
    out=a[:-1]+_VOICE[a[-1]]+b
    return dict(rule="8.2.39",input=[a,b],output=out,reference=_SOURCE,
                scope="declared word-final t/k/ṭ/p before a vowel only",
                transformation={"at":len(a)-1,"from":a[-1],"to":_VOICE[a[-1]]})


_SCHUTVA = "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.4.40.htm"


def derive_palatalization(left,right):
    """Net result for final t/s before initial unaspirated c only."""
    a,b=_token(left),_token(right)
    if a[-1] not in {"t","s"} or not b.startswith("c") or b.startswith("ch"):
        raise SandhiError("no supported t/s plus unaspirated c boundary")
    target = "c" if a[-1]=="t" else "ś"
    return dict(rule="8.4.40",input=[a,b],output=a[:-1]+target+b,reference=_SCHUTVA,
                scope="bounded surface ścutva profile; no complete classical rule ordering",
                transformation={"at":len(a)-1,"from":a[-1],"to":target})
