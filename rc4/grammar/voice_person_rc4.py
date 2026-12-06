"""Bounded laṭ voice and person review; no execution or inferred authority."""
from __future__ import annotations
from itertools import permutations
import re
import unicodedata

from core080.paragraph_rc4 import digest, rule
from core080.role_frame_rc4 import role_frame
from .nominal_productive_rc4 import nominal_analyses

SCHEMA="scl.voice-person-review.rc4/1"
_NUM=("ekavacana","dvivacana","bahuvacana")
_END={
    ("active","uttama"):("āmi","āvaḥ","āmaḥ"),
    ("active","madhyama"):("asi","athaḥ","atha"),
    ("active","prathama"):("ati","ataḥ","anti"),
    ("passive","prathama"):("ate","ete","ante"),
}
_SUBJECT={"ahaṃ":("asmad","uttama",_NUM[0]),"aham":("asmad","uttama",_NUM[0]),"āvām":("asmad","uttama",_NUM[1]),
          "vayam":("asmad","uttama",_NUM[2]),"tvam":("yuṣmad","madhyama",_NUM[0]),
          "yuvām":("yuṣmad","madhyama",_NUM[1]),"yūyam":("yuṣmad","madhyama",_NUM[2])}
# Closed lexical frames. Stem input is lexical evidence, not root discovery.
# (active stem, passive stem, permitted thing-role lemmas).
_VERBS={"paṭh":("paṭha","paṭhya",frozenset({"pustaka","patra"})),
        "likh":("likha","likhya",frozenset({"pustaka","patra"})),
        "pac":("paca","pacya",frozenset({"phala","anna"}))}
_NOUNS={"anna":"a_n","bāla":"a_m","bālā":"ā_f"}
_ACTORS=frozenset({"rāma","sītā","bāla","bālā","yuṣmad","asmad"})
_PERSON={"uttama":"1.4.107","madhyama":"1.4.105","prathama":"1.4.108"}
_WORD=re.compile(r"[aāiīuūṛṝḷḹeoṃḥkgṅcjñṭḍṇtdnpbmyrlvśṣsh]{1,64}\Z")
_SPEAKER=re.compile(r"[^\W\d_]+(?:[ -][^\W\d_]+){0,3}\Z",re.UNICODE)

def _id(numero):
    return dict(sutra=numero,source=f"https://www.sanskritlibrary.org/grammatical/data/A.{numero}.html")

def _span(source,a,b):
    return dict(text=source[a:b],start=a,end=b)

def _verb(surface):
    for root,(active,passive,_) in _VERBS.items():
        for (voice,person),suffixes in _END.items():
            stem=active if voice=="active" else passive
            for n,suffix in zip(_NUM,suffixes):
                if stem[:-1]+suffix==surface:
                    yield dict(dhātu=root,stem=stem,suffix=suffix,voice=voice,puruṣa=person,vacana=n,
                        lakāra="laṭ",pada="parasmaipada" if voice=="active" else "ātmanepada",
                        voice_witness=_id("3.4.69") if voice=="passive" else None,
                        person_witness=_id(_PERSON[person]),
                        premise="declared thematic stem and listed present endings; no general derivation")

def passive_reading(surface):
    """Return the one existing passive cell admitted to controlled read templates."""
    return next((row for row in _verb(surface)
                 if row["dhātu"] == "paṭh" and row["voice"] == "passive"
                 and row["vacana"] == "ekavacana"), None)


def _noun(word):
    if word in _SUBJECT:
        lemma,person,number=_SUBJECT[word]
        return [dict(lemma=lemma,vibhakti="prathamā",vacana=number,puruṣa=person,publication_form=word)]
    # The input span remains unchanged even if RC4's noun table uses final m.
    variants=[word]
    if word.endswith("ṃ"):variants.append(word[:-1]+"m")
    return [dict(lemma=a["lemma"],vibhakti=a["vibhakti"],vacana=a["vacana"],
                 puruṣa="prathama",publication_form=form)
            for form in variants for a in nominal_analyses(form,_NOUNS)]

def interpret(source,*,quoted=False,speaker=None):
    """Return candidate roles for a supported finite Sanskrit clause.
    
    Speaker labels are scoped input, not authenticated identities. An omitted
    passive agent remains unknown rather than being inherited from elsewhere.
    """
    if type(source) is not str or not 1<=len(source)<=256 or type(quoted) is not bool:
        raise ValueError("expected a bounded Sanskrit clause and Boolean quote context")
    if speaker is not None and (type(speaker) is not str or len(speaker)>70 or not _SPEAKER.fullmatch(speaker)):
        raise ValueError("speaker must be a bounded literal name, not free prose")
    spans=[_span(source,*m.span()) for m in re.finditer(r"\S+",source)]
    words=[unicodedata.normalize("NFC",s["text"]) for s in spans]
    if not 1<len(words)<=3 or not all(_WORD.fullmatch(w) for w in words):
        raise ValueError("expected a separated IAST transitive clause with two or three tokens")
    positions={i:list(_verb(w)) for i,w in enumerate(words)}
    hits=[(i,x) for i,x in positions.items() if x]
    if len(hits)!=1:raise ValueError("expected one supported present finite verb")
    pos,vs=hits[0]
    args=[(i, _noun(w)) for i,w in enumerate(words) if i!=pos]
    candidates=[]
    for v in vs:
        voice,person,number,root=v["voice"],v["puruṣa"],v["vacana"],v["dhātu"]
        patient_case="dvitīyā" if voice=="active" else "prathamā"
        actor_case="prathamā" if voice=="active" else "tṛtīyā"
        for order in permutations(args):
            (pi,popts),*other=order
            ai,aopts=other[0] if other else (None,[None])
            for p in popts:
                if p["vibhakti"]!=patient_case or p["lemma"] not in _VERBS[root][2]:
                    continue
                if voice=="passive" and p["vacana"]!=number:continue
                for a in aopts:
                    if a is None and voice=="active" and person!="uttama":continue
                    if a is not None and (a["vibhakti"]!=actor_case or a["lemma"] not in _ACTORS):
                        continue
                    if a is not None and voice=="active" and (a["puruṣa"],a["vacana"])!=(person,number):
                        continue
                    reading=dict(verb={**v,"span":spans[pos]},
                        kartā={**a,"span":spans[ai]} if a else None,
                        karma={**p,"span":spans[pi]},
                        case_witnesses=[_id("2.3.1"),_id("2.3.2")] if voice=="active" else
                            ([_id("2.3.18")] if a else []),
                        agent_unknown=a is None and voice=="passive",
                        authority_inferred=False)
                    if person=="uttama":
                        state=rule("first_person_reference",quoted=quoted,scope_explicit=speaker is not None,
                                   speaker_count=int(speaker is not None),singular=number==_NUM[0])
                        reading["speaker_binding"]=dict(rule="first_person_reference",state=state,
                            speaker_candidate=speaker if state.startswith("speaker_") else None,
                            identity_verified=False,remaining_members_unknown=number!=_NUM[0])
                    reading["role_frame"]=role_frame({"paṭh":"read","likh":"write","pac":"cook"}[root],
                                                      reading["kartā"],reading["karma"])
                    candidates.append(reading)
    if not candidates:raise ValueError("no complete supported role frame; check voice, case or agreement")
    payload=dict(schema=SCHEMA,source=source,context=dict(quoted=quoted,speaker=speaker),
                 state="review_only",readings=candidates,executable_candidates=[])
    return {**payload,"report_digest":digest(payload)}

def compare(left,right):
    """Check linguistic tuple equivalence, not actual co-occurrence/identity."""
    if not verify_report(left) or not verify_report(right):
        raise ValueError("unverified clause report")
    pairs=[]
    for a in left["readings"]:
        for b in right["readings"]:
            if a["verb"]["voice"]==b["verb"]["voice"]:continue
            def signature(row,key):
                hit=row[key]
                return (hit["lemma"],hit["vacana"]) if hit else None
            # Deictic pronouns are never interpreted as stable discourse IDs.
            ax,bx=signature(a,"kartā"),signature(b,"kartā")
            concrete=bool(ax and bx and ax[0] not in ("asmad","yuṣmad") and bx[0] not in ("asmad","yuṣmad"))
            if rule("same_voice_role_tuple",actor_known=concrete,same_actor=ax==bx,
                    same_verb=a["verb"]["dhātu"]==b["verb"]["dhātu"],
                    same_patient=signature(a,"karma")==signature(b,"karma")):
                pairs.append(dict(kartā=ax[0],karma=a["karma"]["lemma"],dhātu=a["verb"]["dhātu"]))
    return dict(role_tuple_matches=bool(pairs),matches=pairs,identity_verified=False,
                event_occurrence_verified=False,executable_candidates=[])

def verify_report(report):
    """Replay the supplied Sanskrit clause and speaker context to check output."""
    try:return type(report) is dict and report==interpret(report["source"],**report["context"])
    except (TypeError,ValueError,KeyError):return False

def main(argv=None):
    """Run a single review or compare two clauses without acting on either."""
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("clause");p.add_argument("--against");p.add_argument("--speaker");p.add_argument("--quoted",action="store_true")
    a=p.parse_args(argv)
    try:
        d=interpret(a.clause,quoted=a.quoted,speaker=a.speaker)
        if a.against is not None:d=dict(left=d,right=(r:=interpret(a.against)),comparison=compare(d,r))
    except ValueError as exc:p.exit(2,json.dumps(dict(state="unsupported",reason=str(exc)))+"\n")
    print(json.dumps(d,ensure_ascii=False,indent=2)); return 0

if __name__=="__main__":raise SystemExit(main())
