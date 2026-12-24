"""Research-only, productive Vedic personal-ending transducer.

The input is a *preselected* tense stem. This is not a root-to-stem
deriver or a Sanskrit accent engine. Neither a supplied stem nor a generated
surface is an authorized corpus reannotation. All alternatives are explicit.
Whitney Sanskrit Grammar §§543–550, 558–563, 830, 836, 906.
"""
from dataclasses import dataclass
import re

SCHEMA = "scl.rc6.vedic-inflection-research/1"
# Stem boundary: the tense stem ends before the subjunctive mode-sign.
# A thematic stem includes its final a; the mode-sign coalesces with it.
# Each pair is (suffix, historically described type). SLP1.
ACTIVE = {
 (1,1): (("Ani","primary"),("A","shortened_first_singular")),
 (1,2): (("Ava","secondary"),),
 (1,3): (("Ama","secondary"),),
 (2,1): (("asi","primary"),("as","secondary")),
 (2,2): (("aTas","primary"),),
 (2,3): (("aTa","primary"),),
 (3,1): (("ati","primary"),("at","secondary")),
 (3,2): (("atas","primary"),),
 (3,3): (("an","secondary"),),
}
MIDDLE = {
 (1,1): (("E","strengthened"),),
 (1,2): (("AvahE","strengthened"),("Avahe","primary")),
 (1,3): (("AmahE","strengthened"),("Amahe","primary")),
 (2,1): (("ase","primary"),("AsE","strengthened")),
 (2,2): (("ETe","strengthened"),),
 (2,3): (("aDve","primary"),("ADvE","strengthened")),
 (3,1): (("ate","primary"),("AtE","strengthened")),
 (3,2): (("Ete","strengthened"),),
 (3,3): (("ante","primary"),("anta","secondary"),("AntE","strengthened")),
}
# Explicit historical alternative to the proper subjunctive: augmentless
# indicative/root-aorist, not treated as the same grammatical category.
ROOT_AUGMENTLESS = {
 ("active",1,1): ("am",), ("active",1,2): ("va",), ("active",1,3): ("ma",),
 ("active",2,1): ("s",), ("active",2,2): ("tam",), ("active",2,3): ("ta",),
 ("active",3,1): ("t",), ("active",3,2): ("tAm",), ("active",3,3): ("an",),
 ("middle",1,3):("mahi",),
}
ROOT_PRIMARY_DUAL = {("active",2,2):("Tas",),("active",3,2):("tas",),
                     ("middle",2,2):("ATe","eTe","ETe"),
                     ("middle",3,2):("Ate","ete","Ete")}
# A closed opt-in profile with primary inflection used as a competing
# interpretation, only where the source supplies a tense stem.
THEMATIC_INDICATIVE = {
 ("active",1,3):("masi","mas"),("active",2,2):("Tas",),
 ("active",3,2):("tas",),("middle",2,2):("eTe",),("middle",3,2):("ete",),("middle",3,1):("te",)
}
THEMATIC_IMPERATIVE = {("active",2,2):("tam",),("active",2,3):("ta",)}
ALPHABET = re.compile(r"[aAiIuUfFxXeEoOkgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshMH]+\Z")

@dataclass(frozen=True)
class Request:
    stem: str
    stem_kind: str  # thematic, athematic, root_vowel
    person: int
    number: int
    voice: str
    profile: str = "subjunctive"
    # Terminal-s spelling remains an explicit alternative, not a comparison normalizer.
    terminal_s: str = "both"

def _validate(q):
    if not isinstance(q, Request) or not isinstance(q.stem,str) or not 1 <= len(q.stem) <= 64 or not ALPHABET.fullmatch(q.stem):
        raise ValueError("explicit SLP1 tense stem required")
    if type(q.person) is not int or type(q.number) is not int or q.person not in (1,2,3) or q.number not in (1,2,3):
        raise ValueError("explicit person and number required")
    if q.voice not in ("active","middle") or q.terminal_s not in ("both","s","visarga"):
        raise ValueError("explicit voice and orthographic policy required")
    if q.stem_kind not in ("thematic","athematic","root_vowel"):
        raise ValueError("unknown stem kind")
    if q.stem_kind=="thematic" and not q.stem.endswith("a"):
        raise ValueError("thematic stem must end in a")
    if q.stem_kind=="root_vowel" and not q.stem.endswith("A"):
        raise ValueError("only long-a stem-vowel contraction is implemented")
    if q.stem_kind=="athematic" and q.stem[-1] in "aAiIuUfFxXeEoO" and q.profile not in ("root_primary_dual","augmentless_root","si_imperative"):
        raise ValueError("athematic consonant/glide-final stem required")
    if q.profile in ("thematic_indicative","thematic_imperative") and q.stem_kind!="thematic":
        raise ValueError("thematic tense stem required")
    if q.profile in ("augmentless_root","root_primary_dual") and q.stem_kind=="thematic":
        raise ValueError("root profile excludes thematic stems")
    if q.profile not in ("subjunctive","augmentless_root","root_primary_dual","thematic_indicative","thematic_imperative","metrical_subjunctive","si_imperative","root_optative_middle"):
        raise ValueError("unknown profile")

def _join(q, ending):
    if q.profile in ("thematic_indicative","thematic_imperative"):
        if q.stem_kind!="thematic": raise ValueError("thematic tense stem required")
        return q.stem[:-1]+ending if ending.startswith(("e","E")) else q.stem+ending
    if q.profile in ("augmentless_root","root_primary_dual"):
        if q.stem_kind=="thematic": raise ValueError("root profile excludes thematic stems")
        if q.stem_kind=="root_vowel" and ending[0] in "aAeE":
            return q.stem[:-1]+ending
        return q.stem+ending
    if q.stem_kind=="thematic":
        return q.stem[:-1]+("A"+ending[1:] if ending.startswith("a") else ending)
    if q.stem_kind=="root_vowel":
        return q.stem[:-1]+("A"+ending[1:] if ending.startswith("a") else ending)
    return q.stem+ending

def generate(q):
    _validate(q)
    cell=(q.voice,q.person,q.number)
    if q.profile=="root_optative_middle":
        if q.stem_kind!="athematic":raise ValueError("preselected weak consonant stem required")
        options=[("Imahi","pure_optative_middle")] if cell==("middle",1,3) else []
    elif q.profile=="si_imperative":
        if cell!=("active",2,1) or q.stem_kind!="athematic" or not q.stem.endswith("o"):
            options=[]
        else:
            # Whitney §624 explicitly attests hoṣi and śroṣi; this is not
            # an unrestricted retroflexion rule for all roots.
            if q.stem not in ("ho","Sro"): raise ValueError("unlicensed -si stem")
            options=[("zi","source_scoped_si_imperative")]
    elif q.profile in ("subjunctive","metrical_subjunctive"):
        table=ACTIVE if q.voice=="active" else MIDDLE
        options=list(table[(q.person,q.number)])
        if q.profile=="metrical_subjunctive" and cell==("active",1,3):
            options.append(("AmA","metrical_lengthening_ma"))
            options.append(("Amasi","extended_primary_ending_hypothesis"))
        if q.profile=="metrical_subjunctive" and cell==("active",2,3):
            options.append(("aTA","metrical_hypothesis"))
    else:
        table={"augmentless_root":ROOT_AUGMENTLESS,"root_primary_dual":ROOT_PRIMARY_DUAL,
               "thematic_indicative":THEMATIC_INDICATIVE,"thematic_imperative":THEMATIC_IMPERATIVE}[q.profile]
        options=[(e,q.profile) for e in table.get(cell,())]
    variants=[]
    for e,kind in options:
        surface=q.stem+e if q.profile=="si_imperative" else _join(q,e)
        # §543/548 etc. endings survive independently of the spelling policy.
        choices=[(surface,"terminal_s_retained")]
        if surface.endswith("s"):
            choices=[(surface,"terminal_s_retained"),(surface[:-1]+"H","terminal_visarga_option")]
            if q.terminal_s!="both":
                choices=[choices[0 if q.terminal_s=="s" else 1]]
        else:
            choices=[(surface,"unchanged")]
        for text,orth in choices:
            variants.append({"surface_slp1":text,"ending":e,"ending_type":kind,
                             "stem":q.stem,"stem_kind":q.stem_kind,"orthography":orth,
                             "profile":q.profile,"cell":[q.person,q.number,q.voice]})
    return {"schema":SCHEMA,"variants":variants,"independently_adjudicated":False,
            "authorized":False,"executed":False,"scope":"preselected_stem_only"}

def segment_native(surface, person, number):
    """Reverse only the licensed regular suffix table, preserving all parses.

    A word-final s/visarga alternation is represented explicitly. This is
    hypothesis generation (not ground-truth lexical segmentation).
    """
    found=set()
    for voice,table in (("active",ACTIVE),("middle",MIDDLE)):
        for ending,_ in table[(person,number)]:
            for kind in ("thematic","athematic"):
                realized=("A"+ending[1:] if ending.startswith("a") else ending) if kind=="thematic" else ending
                suffixes=(realized,realized[:-1]+"H") if realized.endswith("s") else (realized,)
                for suffix in suffixes:
                    if surface.endswith(suffix) and len(surface)>len(suffix):
                        stem=surface[:-len(suffix)]+("a" if kind=="thematic" else "")
                        try:
                            result=generate(Request(stem,kind,person,number,voice))
                        except ValueError:
                            continue
                        if surface in {v["surface_slp1"] for v in result["variants"]}:
                            found.add((stem,kind,voice))
    return sorted(found)

def generate_nonfinite(stem, construction):
    """Two explicitly bounded historical formations; no finite cell inferred."""
    if not isinstance(stem,str) or not ALPHABET.fullmatch(stem) or len(stem)>64:
        raise ValueError("explicit stem required")
    suffixes={"infinitive_ase":"ase","active_participle_at":"at","infinitive_am":"am"}
    if construction not in suffixes: raise ValueError("unsupported nonfinite construction")
    suffix=suffixes[construction]
    return {"schema":SCHEMA,"variants":[{"surface_slp1":stem+suffix,"stem":stem,
             "ending":suffix,"construction":construction,"cell":None}],
             "independently_adjudicated":False,"authorized":False,"executed":False,
             "scope":"preselected_stem_only"}
