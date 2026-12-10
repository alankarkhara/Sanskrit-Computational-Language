"""Generate declared Sanskrit finite paradigms and preserve competing readings.

This evidence-only component does not infer stems, bind actors, or enter the
workflow execution path. Orthography is unaccented citation-style IAST.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from .verb_tam_rc4 import VerbTAMError, _word

BASE = "https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_"
PERSONS = ("uttama", "madhyama", "prathama")
NUMBERS = ("ekavacana", "dvivacana", "bahuvacana")
VOICES = ("active", "middle", "passive")
# liṅ has two subtypes in this inventory, not two additional major lakāras.
SYSTEMS = {
    "laṭ": ("present indicative", "IX", "735"),
    "laṅ": ("imperfect", "IX", "742"),
    "lṛṭ": ("simple future", "XII", "932–935"),
    "loṭ": ("imperative", "IX", "739"),
    "vidhiliṅ": ("optative", "IX", "738"),
    "lṛṅ": ("conditional", "XII", "940"),
    "luṭ": ("periphrastic future", "XII", "942–947"),
    "liṭ": ("perfect", "X", "780–807"),
    "luṅ": ("aorist", "XI", "824–929"),
    "āśīrliṅ": ("benedictive", "XI", "921–925"),
    "leṭ": ("Vedic subjunctive", "IX", "736–737"),
}
THEMATIC = {
    "laṭ": ("present", ("āmi āvaḥ āmaḥ", "asi athaḥ atha", "ati ataḥ anti"),
             ("e āvahe āmahe", "ase ethe adhve", "ate ete ante")),
    "laṅ": ("imperfect", ("am āva āma", "aḥ atam ata", "at atām an"),
             ("e āvahi āmahi", "athāḥ ethām adhvam", "ata etām anta")),
    "loṭ": ("present", ("āni āva āma", "a atam ata", "atu atām antu"),
             ("ai āvahai āmahai", "asva ethām adhvam", "atām etām antām")),
    "vidhiliṅ": ("present", ("eyam eva ema", "eḥ etam eta", "et etām eyuḥ"),
                  ("eya evahi emahi", "ethāḥ eyāthām edhvam", "eta eyātām eran")),
}
THEMATIC["lṛṭ"] = ("future", *THEMATIC["laṭ"][1:])
THEMATIC["lṛṅ"] = ("conditional", *THEMATIC["laṅ"][1:])
PASSIVE_SYSTEMS = {"laṭ", "laṅ", "loṭ", "vidhiliṅ"}
IRREGULAR = {
    "nī": {"liṭ": {"active": ("ninaya ninyiva ninyima", "ninetha ninyathuḥ ninya",
                             "nināya ninyatuḥ ninyuḥ"),
                  "middle": ("ninye ninyivahe ninyimahe", "ninyiṣe ninyāthe ninyidhve",
                             "ninye ninyāte ninyire")}},
    "bhū": {"luṅ": {"active": ("abhūvam abhūva abhūma", "abhūḥ abhūtam abhūta", "abhūt abhūtām abhūvan")},
            "āśīrliṅ": {"active": ("bhūyāsam bhūyāsva bhūyāsma", "bhūyāḥ bhūyāstam bhūyāsta",
                                    "bhūyāt bhūyāstām bhūyāsuḥ")}},
}
# Alternative cells in the same published nī paradigm, not competing identities.
EXTRAS = (("nī", "liṭ", "active", "uttama", "ekavacana", "nināya", "800c"),
          ("nī", "liṭ", "active", "madhyama", "ekavacana", "ninayitha", "800c"),
          ("bhū", "leṭ", "active", "uttama", "ekavacana", "bhavāni", "736"),
          ("bhū", "leṭ", "active", "madhyama", "ekavacana", "bhavāsi", "736"),
          ("bhū", "leṭ", "active", "prathama", "ekavacana", "bhavāti", "736"))
MAX_ROWS = 4096


def _words(value):
    if not isinstance(value, str):
        raise VerbTAMError("Expected a finite word or phrase")
    pieces = value.split()
    if not 1 <= len(pieces) <= 3:
        raise VerbTAMError("Expected one to three citation-style words")
    return " ".join(_word(p, "surface") for p in pieces)


def _row(root, system, voice, person, number, surface, basis, **proof):
    name, chapter, section = SYSTEMS[system]
    return dict(dhātu=root, lakāra="liṅ" if system in ("vidhiliṅ", "āśīrliṅ") else system,
                system=system, category=name, voice=voice,
                pada="parasmaipada" if voice == "active" else "ātmanepada",
                puruṣa=person, vacana=number, surface=surface,
                witness=dict(basis=basis, source=BASE+chapter, sections=section, **proof))


def _validate_stems(stems):
    if type(stems) is not dict or set(stems) - set(VOICES):
        raise VerbTAMError("Stems must be grouped under active, middle or passive")
    checked = {}
    stems_for = {"present", "imperfect", "future", "conditional"}
    for voice, fields in stems.items():
        allowed = {"present", "imperfect"} if voice == "passive" else stems_for
        if type(fields) is not dict or set(fields) - allowed:
            raise VerbTAMError("Unsupported stem slot; passive future needs explicit cells")
        checked[voice] = {}
        for field, stem in fields.items():
            stem = _word(stem, field)
            if len(stem) < 2 or not stem.endswith("a"):
                raise VerbTAMError("Expected a declared thematic a-stem")
            if field in ("future", "conditional") and not stem.endswith(("sya", "ṣya")):
                raise VerbTAMError("Expected a supplied sya/ṣya stem")
            checked[voice][field] = stem
    return checked


def compile_registry(data):
    """Compile typed entries; exact supplied cells are not proof of attestation."""
    if type(data) is not dict or set(data) != {"schema", "verbs"} or data["schema"] != "scl.inflection-input.rc4/1":
        raise VerbTAMError("Expected an RC4 inflection registry")
    if type(data["verbs"]) is not list or not 1 <= len(data["verbs"]) <= 32:
        raise VerbTAMError("Expected one to 32 lexical entries")
    rows, roots = [], set()
    for entry in data["verbs"]:
        if type(entry) is not dict or "root" not in entry or set(entry) - {"root","stems","agent_nominative","exact"}:
            raise VerbTAMError("Unexpected lexical entry")
        root = _word(entry["root"], "root")
        if root in roots:
            raise VerbTAMError("Duplicate root")
        roots.add(root)
        for voice, fields in _validate_stems(entry.get("stems", {})).items():
            for system, (stem_field, active, middle) in THEMATIC.items():
                stem = fields.get(stem_field)
                if stem is None or (voice == "passive" and system not in PASSIVE_SYSTEMS):
                    continue
                for person, suffixes in zip(PERSONS, active if voice == "active" else middle):
                    for number, ending in zip(NUMBERS, suffixes.split()):
                        rows.append(_row(root, system, voice, person, number, stem[:-1]+ending,
                                         "thematic_suffix_rule", stem=stem, replacement=ending))
        if "agent_nominative" in entry:
            forms = entry["agent_nominative"]
            if type(forms) is not list or len(forms) != 3:
                raise VerbTAMError("Supply all three masculine agent-noun nominatives")
            forms = [_word(f, "agent nominative") for f in forms]
            for person, suffixes in zip(PERSONS[:2], ("smi svaḥ smaḥ", "si sthaḥ stha")):
                for number, suffix in zip(NUMBERS, suffixes.split()):
                    rows.append(_row(root, "luṭ", "active", person, number, forms[0]+suffix,
                                     "periphrastic_future_rule", nominal=forms[0], auxiliary=suffix))
            for number, surface in zip(NUMBERS, forms):
                rows.append(_row(root, "luṭ", "active", "prathama", number, surface,
                                 "periphrastic_future_rule", nominal=surface, auxiliary=None))
        for system, voices in IRREGULAR.get(root, {}).items():
            for voice, groups in voices.items():
                for person, forms in zip(PERSONS, groups):
                    for number, form in zip(NUMBERS, forms.split()):
                        rows.append(_row(root, system, voice, person, number, form, "reference_table",
                                         table_section={"liṭ":"800c","luṅ":"829","āśīrliṅ":"924"}[system]))
        for r, system, voice, person, number, form, section in EXTRAS:
            if root == r:
                rows.append(_row(root, system, voice, person, number, form, "reference_table", table_section=section))
        exact = entry.get("exact", [])
        if type(exact) is not list or len(exact)>128:
            raise VerbTAMError("Expected at most 128 explicit cells per entry")
        for cell in exact:
            if type(cell) is not dict or set(cell)!={"system","voice","person","number","surface","reference"}:
                raise VerbTAMError("Malformed explicit cell")
            system, voice, person, number = (cell[k] for k in ("system","voice","person","number"))
            if not all(isinstance(x,str) for x in (system,voice,person,number)) or (
                    system not in SYSTEMS or voice not in VOICES or person not in PERSONS or number not in NUMBERS):
                raise VerbTAMError("Unknown explicit cell features")
            cite = cell["reference"]
            if not isinstance(cite,str) or not 1<=len(cite.strip())<=300:
                raise VerbTAMError("An explicit cell requires a source reference")
            rows.append(_row(root,system,voice,person,number,_words(cell["surface"]),
                             "user_supplied_unverified_cell", supplied_reference=cite))
        if len(rows)>MAX_ROWS:
            raise VerbTAMError("Inflection registry exceeds the bounded review budget")
    if not rows:
        raise VerbTAMError("No admitted cells")
    return rows


def inspect(data, surface=None):
    rows=compile_registry(data)
    tally=Counter((r["dhātu"],r["system"],r["voice"],r["puruṣa"],r["vacana"]) for r in rows)
    matrix=[]
    for entry in data["verbs"]:
        root=_word(entry["root"],"root")
        for system in SYSTEMS:
            for voice in VOICES:
                group=[r for r in rows if (r["dhātu"],r["system"],r["voice"])==(root,system,voice)]
                matrix.append(dict(root=root,system=system,voice=voice,
                    populated=sum((root,system,voice,p,n) in tally for p in PERSONS for n in NUMBERS),
                    tracking_slots=9,bases=sorted({r["witness"]["basis"] for r in group}),
                    missing=[dict(person=p,number=n) for p in PERSONS for n in NUMBERS
                             if (root,system,voice,p,n) not in tally]))
    form=None if surface is None else _words(surface)
    selected=rows if form is None else [r for r in rows if r["surface"]==form]
    return dict(schema="scl.inflection-report.rc4/1",state="review_only",
                executable_candidates=[],authority_inferred=False,entries=len(rows),
                populated_cells=len(tally),matrix=matrix,readings=selected)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("registry",type=Path)
    p.add_argument("--surface")
    a=p.parse_args()
    try:
        result=inspect(json.loads(a.registry.read_text(encoding="utf-8")),a.surface)
    except (ValueError, TypeError, OSError) as err:
        p.exit(2,f"{err}\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
