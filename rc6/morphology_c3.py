"""RC6-C3 finite productive morphology: closed paradigms and lexical declarations.

Table-based surface realization is distinguished from the narrow rule-level
śap derivation. No full Sanskrit morphology, accent, or sandhi is claimed.
"""
from functools import lru_cache
from copy import deepcopy
from morphology.engine import CASES,NUMBERS,nfc
from grammar.nominal_productive_rc4 import (DEFAULT_DECLARATIONS,generate_nominal as old_generate,
    _lemma,_surface,_suffix_update)
from grammar.verb_tam_rc4 import _PATTERNS,_SECOND_ENDINGS,_declarations,_word
from rc6.review import fingerprint

NOMINALS={**DEFAULT_DECLARATIONS,"agni":"i_m","muni":"i_m","hari":"i_m","guru":"u_m","sādhu":"u_m"}
IU_ENDINGS={
 "i_m":(("iḥ","ī","ayaḥ"),("im","ī","īn"),("inā","ibhyām","ibhiḥ"),("aye","ibhyām","ibhyaḥ"),
        ("eḥ","ibhyām","ibhyaḥ"),("eḥ","yoḥ","īnām"),("au","yoḥ","iṣu"),("e","ī","ayaḥ")),
 "u_m":(("uḥ","ū","avaḥ"),("um","ū","ūn"),("unā","ubhyām","ubhiḥ"),("ave","ubhyām","ubhyaḥ"),
        ("oḥ","ubhyām","ubhyaḥ"),("oḥ","voḥ","ūnām"),("au","voḥ","uṣu"),("o","ū","avaḥ")),
}
PARADIGM_SOURCE="https://www.brettparris.com/wp-content/uploads/Taylor-2009-Little-Red-Book.pdf"
VERB_SOURCE="https://www.anandaashram.org/sites/default/files/WSD_PDF/Sanskrit_Thematic_Verbs_Chart.pdf"
PASSIVE_SOURCE="https://yesvedanta.s3.amazonaws.com/sanskrit/Intro-to-Sanskrit-Vol2-TE.pdf"
DERIVATION_SOURCE="https://www.learnsanskrit.org/static/pdf/vyakarana.pdf"
FIRST_ENDINGS={
 "laṭ":("āmi","āvaḥ","āmaḥ"),"laṅ":("am","āva","āma"),"lṛṭ":("āmi","āvaḥ","āmaḥ"),
 "loṭ":("āni","āva","āma"),"vidhiliṅ":("eyam","eva","ema")
}
PASSIVE_PRESENT={"prathama":("ate","ete","ante"),"madhyama":("ase","ethe","adhve"),
                 "uttama":("e","āvahe","āmahe")}
REGULAR_ROOTS={"paṭh":"paṭha","bhū":"bhava","nī":"naya"}

def derive_present(root,*,lakara,voice,person,number):
    """Trace only three vetted class-one roots in exactly one tiP cell.
    Explicit input proves the local admission predicates, not a general root classifier.
    """
    if root not in REGULAR_ROOTS or (lakara,voice,person,number)!=("laṭ","active","prathama","ekavacana"):
        raise ValueError("outside bounded śap/tiP derivation")
    steps=[]; state=[root]
    def step(ids,after,reason):
        nonlocal state
        steps.append({"sutras":ids,"before":state,"after":after,"operation":reason})
        state=after
    step(["3.2.123"],[root,"laṭ"],"present lakāra")
    step(["3.4.78"],[root,"tip"],"third singular parasmaipada suffix")
    step(["3.4.113"],state[:],"tiṅ designated sārvadhātuka")
    step(["3.1.67","3.1.68"],[root,"śap","tip"],"agentive sārvadhātuka context licenses admitted śap")
    step(["1.3.8","1.3.3"],state[:],"mark initial ś and final p of śap; final p of tip as it")
    step(["1.3.9"],[root,"a","ti"],"remove the marked segments")
    if root in ("bhū","nī"):
        guna={"bhū":"bho","nī":"ne"}[root]
        joined={"bhū":"bhav","nī":"nay"}[root]
        step(["1.1.2","1.1.3","7.3.84"],[guna,"a","ti"],"bounded root-final vowel guṇa")
        step(["6.1.78"],[joined,"a","ti"],"bounded e/o before vowel substitution")
    surface="".join(state)
    result={"profile":"C3-three-root-present","root":root,"surface":surface,"stem":REGULAR_ROOTS[root],
            "steps":steps,"source":DERIVATION_SOURCE,"boundary":"bounded serial witness, not global rule scheduler"}
    return dict(result,digest=fingerprint(result))

def _lexicon(declarations):
    out=dict(NOMINALS)
    if declarations is None:return out
    if not isinstance(declarations,dict) or len(declarations)>128:raise ValueError("invalid nominal declarations")
    suffixes={"i_m":"i","u_m":"u","a_m":"a","a_n":"a","ā_f":"ā"}
    seen=set()
    for lemma,par in declarations.items():
        lemma=_lemma(lemma)
        if lemma in seen or par not in suffixes or not lemma.endswith(suffixes[par]) or (lemma in out and out[lemma]!=par):
            raise ValueError("invalid/conflicting lexical declaration")
        seen.add(lemma);out[lemma]=par
    return out

def _nominal(lemma,par,case,number):
    if par not in IU_ENDINGS:
        return old_generate(lemma,case,number,{lemma:par})
    suffix=IU_ENDINGS[par][CASES.index(case)][NUMBERS.index(number)]
    base=lemma[:-1]; regular=base+suffix
    surface,trace=_suffix_update(regular,len(base))
    evidence=[{"rule_id":"SCL-C3-NOM-"+par,"input":lemma,"base":base,"ending":suffix,"output":regular,
               "source":PARADIGM_SOURCE,"boundary":"reusable regular masculine surface ending, not a full sup derivation"}]
    if trace:evidence.append(trace)
    return dict(surface=surface,lemma=lemma,paradigm=par,liṅga="puṃliṅga",vibhakti=case,vacana=number,
                derivation=evidence,semantic_karaka=None,lexical_class_source="bundled or explicitly declared")
def generate_nominal(lemma,case,number,declarations=None):
    lemma=_lemma(lemma);lex=_lexicon(declarations)
    if lemma not in lex or case not in CASES or number not in NUMBERS:raise ValueError("unknown nominal cell")
    return _nominal(lemma,lex[lemma],case,number)
@lru_cache(maxsize=8)
def _nom_index(lex):
    result={}
    for lemma,par in lex:
        for case in CASES:
            for number in NUMBERS:
                cell=_nominal(lemma,par,case,number)
                result.setdefault(cell["surface"],[]).append(cell)
    return result
def nominal_analyses(surface,declarations=None):
    surface=_surface(surface)
    return deepcopy(_nom_index(tuple(sorted(_lexicon(declarations).items()))).get(surface,[]))

def _verb_decls(declarations):
    # Reuse validation of lexical declarations. The admitted roots' present
    # stems are checked against their narrow rule-level derivation.
    records=list(_declarations(declarations))
    names={r["predicate"] for r,_ in records}
    extras=({"predicate":"nayati","dhātu":"nī","present_stem":"naya"},
            {"predicate":"bhavati","dhātu":"bhū","present_stem":"bhava"},
            {"predicate":"preṣayati","dhātu":"iṣ","upasarga":"pra","present_stem":"preṣaya","future_stem":"preṣayiṣya"})
    for r in extras:
        if r["predicate"] in names:
            raise ValueError("cannot override C3 built-in")
        records.append((r,"C3-bundled"))
    return records

def verb_inventory(declarations=None):
    for record,provenance in _verb_decls(declarations):
        for lakara,(field,third,tense,mood,force,source,sections) in _PATTERNS.items():
            stem=record.get(field)
            if stem is None:continue
            stem_trace=None
            if field=="present_stem" and record["predicate"] in ("paṭhati","nayati","bhavati"):
                stem_trace=derive_present(record["dhātu"],lakara="laṭ",voice="active",person="prathama",number="ekavacana")
                if stem_trace["stem"]!=stem:raise ValueError("derived stem differs from declaration")
            for person,endings in (("prathama",third),("madhyama",_SECOND_ENDINGS[lakara]),("uttama",FIRST_ENDINGS[lakara])):
                for number,ending in zip(NUMBERS,endings):
                    surface=stem[:-1]+ending
                    yield dict(surface=surface,predicate=record["predicate"],dhātu=record["dhātu"],
                               lakāra=lakara,puruṣa=person,vacana=number,pada="parasmaipada",
                               voice="active",tense=tense,mood=mood,
                               force="first_person_volitional" if person=="uttama" and lakara=="loṭ" else force,
                               witnesses=[{"rule_id":"SCL-C3-THEMATIC","stem":stem,"ending":ending,"output":surface,
                                           "source":VERB_SOURCE if person=="uttama" else source,"provenance":provenance,
                                           "boundary":"surface paradigm; supplied stem, not general dhātu derivation"}]+([stem_trace] if stem_trace else []))
    for person,endings in PASSIVE_PRESENT.items():
        for number,ending in zip(NUMBERS,endings):
            surface="paṭhy"+ending
            yield dict(surface=surface,predicate="paṭhati",dhātu="paṭh",lakāra="laṭ",puruṣa=person,vacana=number,
                       pada="ātmanepada",voice="passive",tense="present",mood="indicative",force="statement",
                       witnesses=[{"rule_id":"SCL-C3-LISTED-PASSIVE-READ","stem":"paṭhya","ending":ending,"output":surface,"source":PASSIVE_SOURCE}])

def verb_analyses(surface,declarations=None):
    surface=_word(surface,"surface")
    return [v for v in verb_inventory(declarations) if v["surface"]==surface]
