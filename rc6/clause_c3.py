"""C3 controlled Sanskrit clause processing with grammatical TAM retained.
Never authorize or execute. No arbitrary prose, omitted roles, or group binding.
"""
from itertools import permutations
from dataclasses import asdict
from rc6.morphology_c3 import nominal_analyses,verb_analyses
from rc6.clause import Entity,analyze_frame,MAX_CANDIDATES,parse_english
from rc6.panini_case import license_cases
from rc6.review import fingerprint,label_safe,norm
from morphology.engine import nfc
import re

FRAME={"paṭhati":("read",("karta","karman")),"preṣayati":("send",("karta","karman","sampradana"))}
CASE_DEFAULT={"karta":"prathamā","karman":"dvitīyā","sampradana":"caturthī"}
SPEAKER_FORMS={"aham":"speaker","ahaṃ":"speaker","tvam":"addressee","tvaṃ":"addressee"}
PROFILE="scl.rc6.c3.clause/1"

def _out(source,status,**kw):
    return dict(schema=PROFILE,source=source,status=status,candidates=[],question=None,
                authorized=False,executed=False,**kw)

def _snapshot_entities(entities):
    es=tuple(entities)
    if (any(not isinstance(e,Entity) or e.kind not in ("person","document","location","instrument")
            or not isinstance(e.aliases,tuple) or not e.aliases or not all(label_safe(x) for x in (e.key,e.provenance,*e.aliases)) for e in es)
        or len({e.key for e in es})!=len(es)):
        raise ValueError("invalid catalog")
    return es

def _lift(source,frame,tam,es,*,session,snapshot,grammar):
    """C1 remains the binder; C3 IDs cover the full grammatical qualification."""
    result=analyze_frame(frame,es,session=session,snapshot=snapshot,source=source)
    out=_out(source,result["status"],grammar=grammar,reason=result["reason"],tam=tam,frame=frame)
    candidates=[]
    for c in result["candidates"]:
        meaning=dict(c["meaning"],grammatical_tam=tam)
        candidates.append({"id":fingerprint(meaning),"meaning":meaning})
    out["candidates"]=sorted(candidates,key=lambda c:c["id"])
    if result["status"]=="needs_confirmation":
        qid=fingerprint([PROFILE,session,snapshot,source,frame,tam,[asdict(e) for e in sorted(es,key=lambda e:e.key)],out["candidates"]])
        out["question"]={"id":qid,"options":[c["id"] for c in out["candidates"]]}
    return out

def _frame(pred,roles,polarity,act="assert"):
    return dict(speech_act=act,predicate=pred,roles=roles,polarity=polarity,modality="actual",
                quantifiers=[],time=None,guard=None)
def _tam(v):
    return {k:v[k] for k in ("lakāra","puruṣa","vacana","pada","voice","tense","mood","force")}
def _location(words,verb_index,negative,source,es,session,snapshot):
    # Narrow non-action locative predication; not existential/possessive asti.
    nom=[(i,nominal_analyses(w)) for i,w in enumerate(words) if i!=verb_index and w!="na"]
    if len(nom)!=2:return _out(source,"unsupported",reason="outside_location_frame")
    matches=[]
    for (i,a),(j,b) in permutations(nom):
        for n in a:
            for l in b:
                if (n["vibhakti"],n["vacana"],l["vibhakti"],l["vacana"])==("prathamā","ekavacana","saptamī","ekavacana"):
                    matches.append((n,l))
    if len(matches)!=1:return _out(source,"grammar_ambiguous" if matches else "unsupported",grammar=matches,reason="location_role_assignment")
    n,l=matches[0]
    frame=_frame("located",{"karman":n["lemma"],"adhikarana":l["lemma"]},"negative" if negative else "positive")
    # karman here is C1's local affected entity slot, not a Sanskrit karman.
    tam=dict(lakāra="laṭ",puruṣa="prathama",vacana="ekavacana",pada="parasmaipada",
             voice="active",tense="present",mood="indicative",force="statement")
    return _lift(source,frame,tam,es,session=session,snapshot=snapshot,
                 grammar={"nominal_subject":n,"adhikarana":l,"predicate":"asti","boundary":"local locative predication; no classical karman assignment"})

def analyze_sanskrit(source,entities,*,session,snapshot,participants=None):
    return _analyze_sanskrit(source,entities,session=session,snapshot=snapshot,participants=participants)

def _analyze_sanskrit(source,entities,*,session,snapshot,participants=None,nominal_lookup=nominal_analyses):
    # Surface is unsandhied citation style, one finite verb, optional immediately
    # preverbal na. The grammar never asks the LLM to fill missing roles.
    if not isinstance(source,str) or not 1<=len(source)<=512 or not label_safe(session) or not label_safe(snapshot):
        return _out(source,"unsupported",reason="invalid_input")
    try:es=_snapshot_entities(entities)
    except (ValueError,TypeError):return _out(source,"needs_evidence",reason="invalid_catalog")
    words=nfc(source).split()
    if not 2<=len(words)<=6:return _out(source,"unsupported",reason="clause_length")
    participants={} if participants is None else participants
    if not isinstance(participants,dict) or not set(participants)<={"speaker","addressee"} or any(not label_safe(x) for x in participants.values()):
        return _out(source,"needs_evidence",reason="invalid_participants")
    try:
        hits=[(i,verb_analyses(w)) for i,w in enumerate(words)]
        hits=[(i,v) for i,v in hits if v]
        if words.count("asti")==1 and not hits:
            vi=words.index("asti")
            neg=[i for i,w in enumerate(words) if w=="na"]
            if neg and neg!=[vi-1]:return _out(source,"unsupported",reason="unsupported_negation_scope")
            return _location(words,vi,bool(neg),source,es,session,snapshot)
        if len(hits)!=1:return _out(source,"unsupported",reason="expected_one_verb")
        vi,verbs=hits[0]
        neg=[i for i,w in enumerate(words) if w=="na"]
        if neg and neg!=[vi-1]:return _out(source,"unsupported",reason="unsupported_negation_scope")
        tokens=[(i,w) for i,w in enumerate(words) if i!=vi and w!="na"]
        nominal={}
        for i,w in tokens:
            if w in SPEAKER_FORMS:
                nominal[i]=[dict(surface=w,lemma=w,vibhakti="prathamā",vacana="ekavacana",
                                  participant=SPEAKER_FORMS[w])]
            else:nominal[i]=nominal_lookup(w)
    except (ValueError,TypeError,KeyError):return _out(source,"unsupported",reason="outside_morphology")
    unbridged=[]; readings=[]
    for v in verbs:
        if v["predicate"] not in FRAME or v["vacana"]!="ekavacana" or (v["voice"]=="passive" and v["puruṣa"]!="prathama"):
            unbridged.append(v);continue
        pred,roles=FRAME[v["predicate"]]
        if len(tokens)!=len(roles):
            unbridged.append(v);continue
        expressed="karman" if v["voice"]=="passive" else "karta"
        for order in permutations(tokens):
            # Enumerate complete role assignments. Slot types are not guessed
            # from cases alone: exact finite predicate frames and agreement.
            choices=[]
            for role,(i,word) in zip(roles,order):
                case=("prathamā" if role==expressed else "tṛtīyā" if role=="karta" else CASE_DEFAULT[role])
                permitted=[]
                for n in nominal[i]:
                    if n["vibhakti"]!=case or n["vacana"]!="ekavacana":continue
                    if role==expressed:
                        actual={"speaker":"uttama","addressee":"madhyama"}.get(n.get("participant"),"prathama")
                        if actual!=v["puruṣa"]:continue
                    elif n.get("participant"):continue
                    permitted.append(n)
                choices.append(permitted)
            from itertools import product
            for group in product(*choices):
                bindings=dict(zip(roles,group))
                readings.append({"verb":v,"bindings":bindings,"predicate":pred})
                if len(readings)>128:return _out(source,"unsupported",reason="grammar_limit_no_truncation")
    if unbridged:
        return _out(source,"unsupported",reason="unbridged_verb_or_role_alternative",grammar={"readings":readings,"unbridged":unbridged})
    if len(readings)!=1:
        return _out(source,"grammar_ambiguous" if readings else "unsupported",reason="role_readings",grammar=readings)
    reading=readings[0];v=reading["verb"];b=reading["bindings"]
    tam=_tam(v)
    if v["mood"]=="optative" or v["force"]=="first_person_volitional":
        return _out(source,"needs_clarification",reason="grammatical_mood_does_not_fix_speech_act",grammar=reading,tam=tam)
    if neg and v["mood"]!="indicative":
        return _out(source,"unsupported",reason="nonindicative_negation_scope",grammar=reading,tam=tam)
    vals={};evidence=[];catalog=list(es)
    for role,n in b.items():
        expressed=(role==("karman" if v["voice"]=="passive" else "karta"))
        report=license_cases(dict(role=role,expressed=expressed,motion_goal=False if role=="karman" else None,route=None,nominal_only=expressed))
        if n["vibhakti"] not in report["cases"]:return _out(source,"unsupported",reason="case_license_mismatch",grammar=reading)
        evidence.append({"role":role,"surface":n["surface"],"case":n["vibhakti"],"report":report})
        vals[role]=n["lemma"]
        if "participant" in n:
            key=participants.get(n["participant"])
            matched=[e for e in catalog if e.key==key and e.kind=="person"]
            if len(matched)!=1:return _out(source,"needs_evidence",reason="speaker_or_addressee_not_bound",grammar=reading,tam=tam)
            marker="__C3_PARTICIPANT_"+n["participant"]+"__"
            if any(norm(marker) in map(norm,e.aliases) for e in catalog):
                return _out(source,"needs_evidence",reason="reserved_pronoun_alias_collision",grammar=reading)
            e=matched[0];catalog=[Entity(x.key,x.kind,x.aliases+(marker,) if x.key==e.key else x.aliases,x.provenance) for x in catalog]
            vals[role]=marker
    frame=_frame(reading["predicate"],vals,"negative" if neg else "positive",
                 "request" if v["mood"]=="imperative" else "assert")
    return _lift(source,frame,tam,tuple(catalog),session=session,snapshot=snapshot,grammar={"reading":reading,"case_witnesses":evidence})

def resolve_sanskrit(source,entities,*,session,snapshot,participants=None,receipt,trusted_receipt_lookup):
    out=analyze_sanskrit(source,entities,session=session,snapshot=snapshot,participants=participants)
    if out["status"]!="needs_confirmation" or receipt is None:return out
    selected=trusted_receipt_lookup(receipt,session,snapshot,out["question"]["id"])
    for c in out["candidates"]:
        if isinstance(selected,str) and selected==c["id"]:
            return dict(out,status="confirmed",candidates=[c],question=None)
    return dict(out,reason="no_current_verified_confirmation")

# Controlled English C3: explicit finite patterns, all source consumed.
# Scope-bearing words, temporal modifiers and pronouns cannot enter free slots.
_STOP=r"(?:and|or|then|if|unless|when|before|after|at|to|from|with|using|in|not|now|all|each|every|some|any|the|a|an|it|he|she|they|them|his|her|their|latest|previous|newest|older|only|must|may|can|will|is|are|was|were|does|do|did|please|for|by|except|without|of|as|again|today|tomorrow|yesterday|here|there|already|yet|later|soon|next|last|this|that|both|also|just|never)"
_W=rf"(?!{_STOP}\b)[A-Za-z][A-Za-z0-9_-]*"
_N=rf"{_W}(?: {_W}){{0,3}}"
_PAST={"reviewed":"review","read":"read","drafted":"draft","updated":"update","owned":"own","emailed":"email","shared":"share","sent":"send","transferred":"transfer"}
_TWO="review|read|draft|update|own"
_THREE="email|share|send|transfer"
_ENG=[
    ("past",re.compile(rf"(?P<karta>{_N}) (?P<v>reviewed|drafted|updated|owned) the (?P<karman>{_N})\.",re.I)),
    ("past",re.compile(rf"(?P<karta>{_N}) (?P<v>emailed|shared|sent|transferred) the (?P<karman>{_N}) to (?P<sampradana>{_N})\.",re.I)),
    ("past",re.compile(rf"(?P<karta>{_N}) did (?P<neg>not )?(?P<v>{_TWO}) the (?P<karman>{_N})\.",re.I)),
    ("past",re.compile(rf"(?P<karta>{_N}) did (?P<neg>not )?(?P<v>{_THREE}) the (?P<karman>{_N}) to (?P<sampradana>{_N})\.",re.I)),
    ("future_marked",re.compile(rf"(?P<karta>{_N}) will (?P<neg>not )?(?P<v>{_TWO}) the (?P<karman>{_N})\.",re.I)),
    ("future_marked",re.compile(rf"(?P<karta>{_N}) will (?P<neg>not )?(?P<v>{_THREE}) the (?P<karman>{_N}) to (?P<sampradana>{_N})\.",re.I)),
    ("past",re.compile(rf"The (?P<karman>{_N}) was (?P<neg>not )?(?P<v>confidential|available)\.",re.I)),
    ("present",re.compile(rf"The (?P<karman>{_N}) is (?P<neg>not )?in the (?P<adhikarana>{_N})\.",re.I)),
    ("past",re.compile(rf"The (?P<karman>{_N}) was (?P<neg>not )?in the (?P<adhikarana>{_N})\.",re.I)),
    ("past",re.compile(rf"(?P<karta>{_N}) moved the (?P<karman>{_N}) from the (?P<apadana>{_N}) to the (?P<adhikarana>{_N})\.",re.I)),
]
def analyze_english(source,entities,*,session,snapshot):
    if not isinstance(source,str) or not source.isascii() or len(source)>4096 or not label_safe(session) or not label_safe(snapshot):
        return _out(source,"unsupported",reason="invalid_english_input")
    try:es=_snapshot_entities(entities)
    except (ValueError,TypeError):return _out(source,"needs_evidence",reason="invalid_catalog")
    matches=[]
    for tense,pat in _ENG:
        m=pat.fullmatch(source)
        if not m:continue
        f=m.groupdict();roles={r:f[r] for r in ("karta","karman","sampradana","apadana","adhikarana") if f.get(r)}
        v=(f.get("v") or ("move" if "apadana" in roles else "located")).lower()
        matches.append((_frame(_PAST.get(v,v),roles,"negative" if f.get("neg") else "positive"),tense))
    if len(matches)!=1:return _out(source,"unsupported",reason="outside_c3_english_patterns")
    frame,tense=matches[0]
    tam={"language":"english","tense":tense,"mood":"indicative","voice":"active",
         "force":"future-marked statement; no promise/authority inference" if tense=="future_marked" else "statement"}
    return _lift(source,frame,tam,es,session=session,snapshot=snapshot,grammar={"pattern":"C3-controlled-english","boundary":"relative tense marker only; no absolute event time"})
