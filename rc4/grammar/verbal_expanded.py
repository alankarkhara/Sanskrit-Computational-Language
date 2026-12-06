"""SCL 0.5.7 bounded verbal generator. NOT an exhaustive Ashtadhyayi implementation.

Source-class premises and the explicit lexical exception are NOT proved by sutra replay.
Only laṭ/kartari/parasmaipada, singular persons, and a small lexicon.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict
import hashlib,json,unicodedata
SCHEMA="scl.panini.verbal.expanded/1"
SOURCES={
"3.2.123":"https://brijs.github.io/ashtadhyayi-explorer/sutra/3.2.123/",
"3.4.77":"https://brijs.github.io/ashtadhyayi-explorer/sutra/3.4.77/",
"3.4.78":"https://www.bodharesearch.in/library/sections/ashtadhyayi/3.4.78",
"3.1.68":"https://brijs.github.io/ashtadhyayi-explorer/sutra/3.1.68/",
"1.3.3":"https://brijs.github.io/ashtadhyayi-explorer/sutra/1.3.3/",
"1.3.8":"https://brijs.github.io/ashtadhyayi-explorer/sutra/1.3.8/",
"1.3.9":"https://brijs.github.io/ashtadhyayi-explorer/sutra/1.3.9/",
"7.3.84":"https://brijs.github.io/ashtadhyayi-explorer/sutra/7.3.84/",
"6.1.78":"https://sanskritdictionary.com/panini/6-1-78",
}
# Lexicon is a premise: documented restricted bhvadi members, NOT an inferred full dhatupatha.
ROOTS={"paṭh":{"class":1,"base":"paṭh"},"likh":{"class":1,"base":"likh"},"vad":{"class":1,"base":"vad"},"pac":{"class":1,"base":"pac"},"bhū":{"class":1,"base":"bhū"},
"gam":{"class":1,"base":"gacch","exception":"lexical_allomorph_unproved"}}
# 3.4.78 plus explicitly bounded it-deletion; only singular parasmaipada.
ENDINGS={(3,"sg"):("tip","ti"),(2,"sg"):("sip","si"),(1,"sg"):("mip","mi")}
class DerivationError(ValueError):pass
@dataclass(frozen=True)
class State:
    root:str
    lakara:str
    voice:str
    pada:str
    person:int
    number:str
    phase:str
    stem:str
    affixes:tuple[str,...]
    surface:str=""

def _validate(root,lakara,voice,pada,person,number):
    if not isinstance(root,str) or unicodedata.normalize("NFC",root)!=root or root not in ROOTS:raise DerivationError("Unsupported/NFC root")
    if (lakara,voice,pada)!=("laṭ","kartari","parasmaipada"):raise DerivationError("Unsupported lakara, voice, or pada")
    if (person,number) not in ENDINGS:raise DerivationError("Unsupported person/number")

def _transition(s,phase,stem=None,affixes=None,surface=None,rule="",note="",basis="sūtra_subcase"):
    n=State(s.root,s.lakara,s.voice,s.pada,s.person,s.number,phase,
            s.stem if stem is None else stem,s.affixes if affixes is None else tuple(affixes),s.surface if surface is None else surface)
    return n,{"rule":rule,"basis":basis,"note":note,"source":SOURCES.get(rule),"before":asdict(s),"after":asdict(n)}

def derive(root="bhū",person=3,number="sg",lakara="laṭ",voice="kartari",pada="parasmaipada"):
    _validate(root,lakara,voice,pada,person,number)
    entry=ROOTS[root]; s=State(root,lakara,voice,pada,person,number,"dhātu",root,())
    steps=[]
    def advance(phase,**kw):
        nonlocal s
        s,event=_transition(s,phase,**kw);steps.append(event)
    advance("lakāra",affixes=("laṭ",),rule="3.2.123",note="present-time laṭ, restricted subcase")
    up,ending=ENDINGS[(person,number)]
    advance("tiṅ_upadeśa",affixes=(up,),rule="3.4.78",note="3.4.77 inherited substitution scope; table position is a declared paradigm premise")
    advance("tiṅ_it_lopa",affixes=(ending,),rule="1.3.9",note="final p indicatory under 1.3.3; bounded tip/sip/mip")
    advance("śap_upadeśa",affixes=("śap",ending),rule="3.1.68",note="class-1 thematic vikaraṇa premise")
    advance("śap_it_lopa",affixes=("a",ending),rule="1.3.9",note="ś marker under 1.3.8, final p under 1.3.3")
    if entry.get("exception"):
        advance("exception_stem",stem=entry["base"],rule="LEXICAL_EXCEPTION",note="gam→gacch supplied lexical allomorph; classical operation NOT reconstructed",basis="unverified_lexical_premise")
    elif root=="bhū":
        advance("guṇa",stem="bho",rule="7.3.84",note="ū→o before sārvadhātuka śap")
        advance("ec_substitution",stem="bhav",rule="6.1.78",note="o→av before a vowel; inherits aci from 6.1.77")
    advance("surface",surface=s.stem+"a"+ending,rule="LINEARIZE",note="administrative concatenation",basis="administrative")
    payload={"schema":SCHEMA,"request":{"root":root,"person":person,"number":number,"lakara":lakara,"voice":voice,"pada":pada},
    "result":s.surface,"steps":steps,"sources":SOURCES,"lexical_status":"exception_unproved" if entry.get("exception") else "class_membership_is_premise",
    "coverage":"present active parasmaipada singular only; restricted class-1 lexical premises; no full Paninian rule inheritance"}
    return {"payload":payload,"sha256":hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()}

def verify(c):
    try:
        if not isinstance(c,dict) or set(c)!={"payload","sha256"}:return False
        p=c["payload"]; r=p["request"]
        return derive(**r)==c
    except (KeyError,TypeError,ValueError,AttributeError):return False
