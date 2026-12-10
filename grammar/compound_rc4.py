"""Typed review for selected two-member tatpuruṣa and bahuvrīhi profiles."""
from __future__ import annotations

import argparse
import json
from functools import lru_cache
from pathlib import Path

from .coord_negation_rc4 import compound_readings as coordination_negative_readings
from .nominal_productive_rc4 import nominal_analyses
from .reverse_sandhi_rc4 import analyze as reverse_sandhi
from .sandhi_rc4 import SandhiError, _token, derive, digest

_COMMENTARY="https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/"
_KASIKA="https://www.intratext.com/IXT/SAN0012/_PAK.HTM"
# Left/right are admitted member realizations, not inferred from arbitrary roots.
# Relation and stem classes bound them to the stated reading and referent types.
PROFILES = (
    ("rāja","puruṣa","2.2.8","tatpuruṣa","genitive_relation","head","person","a_m",("rājan","puruṣa"),"commentary_example"),
    ("nīla","utpala","2.1.57","karmadhāraya","head_qualification","head","lotus","a_n",("nīla","utpala"),"commentary_example"),
    ("prāpta","udaka","2.2.24","bahuvrīhi","water_reaching","external","village","a_m",("prāpta","udaka"),"commentary_example"),
    ("pīta","ambara","2.2.24","bahuvrīhi","wearing_yellow_garment","external","wearer","a_m",("pīta","ambara"),"commentary_example"),
    ("pīta","ambara","2.1.57","karmadhāraya","head_qualification","head","garment","a_n",("pīta","ambara"),"constructed_same_surface_contrast"),
)
_CLASSES = {"nīlotpala":("a_n",), "rājapuruṣa":("a_m",), "prāptodaka":("a_m",),
            "pītāmbara":("a_m","a_n")}
_VOCABULARY=tuple(sorted({word for p in PROFILES for word in p[:2]}))


# [realization, lemma, semantic type] each supplied by a lexical authority.
# These guards implement only the admitted relation signatures. They do not
# certify a caller's assertions about the meanings of particular words.
_RELATIONS = {
    "genitive": ("person", {"artifact","person","place"}, "2.2.8", "tatpuruṣa","genitive_relation","head"),
    "qualification": ("quality", {"artifact","plant","person","place"},
                      "2.1.57", "karmadhāraya","head_qualification","head"),
    "bearer_of": ("bearing_participle", {"artifact"}, "2.2.24", "bahuvrīhi","bearing","external"),
}


def _lexical_rows(records, basis):
    if type(records) is not list or len(records)>32:
        raise ValueError("expected at most 32 typed compound pair declarations")
    rows=[]
    seen=set()
    for item in records:
        fields={"construction","left","right","paradigm","referent"}
        if type(item) is not dict or set(item)!=fields or any(type(item[k]) is not str for k in
                                                            ("construction","paradigm","referent")):
            raise ValueError("malformed compound declaration")
        def member(key):
            row=item[key]
            if type(row) is not list or len(row)!=3 or any(type(x) is not str for x in row):
                raise ValueError("member requires [realization, lemma, semantic_type]")
            return _token(row[0]),_token(row[1]),row[2]
        l,ll,lt=member("left")
        r,rl,rt=member("right")
        profile=_RELATIONS.get(item["construction"])
        if (profile is None or lt!=profile[0] or rt not in profile[1] or
            item["paradigm"] not in {"a_m","a_n","ā_f"} or
            (profile[5]=="external" and item["referent"]!="bearer") or not item["referent"].isidentifier()):
            raise ValueError("incompatible member types, referent, or paradigm for declared compound relation")
        _,_,rule,family,relation,scope=profile
        try:
            stem=derive(l,r)["output"]
        except SandhiError:
            # Concatenation must not pretend to split an unsupported vowel boundary.
            if l[-1] in "aāiīuūṛṝḷḹeo" and r[0] in "aāiīuūṛṝḷḹeo":
                raise ValueError("unsupported fused compound boundary") from None
            stem=l+r
        if not stem.endswith("ā" if item["paradigm"]=="ā_f" else "a"):
            raise ValueError("generated stem does not match the declared paradigm")
        key=(stem,item["paradigm"],l,r,rule)
        if key in seen:
            raise ValueError("duplicate compound declaration")
        seen.add(key)
        rows.append((stem,(l,r,rule,family,relation,scope,item["referent"],item["paradigm"],(ll,rl),basis)))
    return rows


@lru_cache(maxsize=1)
def _bundled_rows():
    path=Path(__file__).with_name("compound_members_rc4.json")
    return _lexical_rows(json.loads(path.read_text(encoding="utf-8")),"source_linked_lexical_declaration")



def analyze(source, *, referent_scope=None, declarations=None):
    """Token review. A scope filter is explicit caller evidence, not a guess."""
    surface=_token(source)
    if referent_scope not in (None,"head","external","group"):
        raise ValueError("referent_scope must be head, external, group, or absent")
    rows=[*_bundled_rows(), *_lexical_rows(declarations if declarations is not None else [],
                                         "caller_declared_not_independently_verified")]
    classes_by_stem={stem:list(v) for stem,v in _CLASSES.items()}
    profiles_by_stem={}
    for stem,profile in rows:
        profiles_by_stem.setdefault(stem,[]).append(profile)
        classes_by_stem.setdefault(stem,[])
        if profile[7] not in classes_by_stem[stem]:
            classes_by_stem[stem].append(profile[7])
    readings=[]
    for stem,classes in classes_by_stem.items():
        for paradigm in classes:
            forms=[r for r in nominal_analyses(surface,{stem:paradigm}) if r["lemma"]==stem]
            if not forms:
                continue
            profiles=(*PROFILES,*profiles_by_stem.get(stem,()))
            vocabulary=tuple(sorted({*_VOCABULARY,*(w for p in profiles for w in p[:2])}))
            split=reverse_sandhi(stem,vocabulary,keep_whole=False)
            vowels={tuple(r["parts"]):r["witness"] for r in split["readings"]}
            for left,right,rule,family,relation,scope,kind,required,lemmas,basis in profiles:
                if paradigm!=required or (referent_scope is not None and scope!=referent_scope):
                    continue
                pair=(left,right)
                if pair in vowels:
                    boundary=dict(kind="forward_replay_of_reverse_split",derivation=vowels[pair])
                elif stem==left+right:
                    boundary=dict(kind="declared_adjacent_member_realizations",output=stem)
                else:
                    continue
                readings.append(dict(family=family,formation_stem=stem,member_forms=[left,right],
                    member_lemmas=list(lemmas),relation=relation,referent=dict(scope=scope,kind=kind,identity=None),
                    morphology=[dict(case=f["vibhakti"],number=f["vacana"],gender=f["liṅga"]) for f in forms],
                    witness=dict(sutra=rule,source=_KASIKA if rule=="2.1.57" else _COMMENTARY+rule+".htm",
                                 example_basis=basis),
                    boundary=boundary))
    readings.extend(r for r in coordination_negative_readings(surface)
                    if referent_scope in (None,r["referent"]["scope"]))
    readings=list({digest(row):row for row in readings}.values())
    status=("ambiguous" if len(readings)>1 else "single" if readings else "unsupported")
    # A single construction can still retain syncretic case cells.
    report=dict(schema="scl.compound-review.rc4/1",state="review_only",input=source,
                source_span=dict(start=0,end=len(source),text=source),explicit_referent_scope=referent_scope,
                status=status,readings=readings,executable_candidates=[],
                question=(("Does the compound refer to its head noun or to someone or something outside it?"
                           if {row["referent"]["scope"] for row in readings}=={"head","external"}
                           else "Which listed compound reading was intended?")
                          if status=="ambiguous" else None))
    if declarations is not None:
        report["declarations"]=json.loads(json.dumps(declarations,ensure_ascii=False))
    return {**report,"report_digest":digest(report)}


def verify_report(report):
    try:
        return type(report) is dict and report==analyze(report["input"],referent_scope=report["explicit_referent_scope"],
                                                       declarations=report.get("declarations"))
    except (KeyError,TypeError,ValueError):
        return False


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    p.add_argument("--referent-scope",choices=("head","external","group"))
    p.add_argument("--declarations",type=Path,help="JSON list of typed lexical pairs")
    a=p.parse_args()
    try:
        report=analyze(a.source,referent_scope=a.referent_scope,
                       declarations=json.loads(a.declarations.read_text()) if a.declarations else None)
    except (ValueError,OSError) as exc:
        p.exit(2,str(exc)+"\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
