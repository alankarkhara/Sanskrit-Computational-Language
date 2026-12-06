"""Finite declarable Sanskrit clause analysis with tense/mood evidence.

This grammar does not interpret documents or perform an action.
"""
from __future__ import annotations
from hashlib import sha256
import json
from .clause_roles_rc4 import _FRAMES,_ROLE_DEF,_VERBS,NOUNS,ClauseRoleError
from .panini import SOURCE
from .workflow_vocab_rc4 import analysis_profiles,noun_declarations,predicate_metadata,vocabulary
from morphology.engine import nfc

SCHEMA="scl.clause-tam.rc4/1"
MAX_ANALYSES=128
MAX_NODES=8192

# Controlled nominative citation forms only, not general pronominal declension
# or a discourse resolver. The dual form also has non-nominative uses outside
# this fragment; those are intentionally not licensed by this local table.
_ADDRESSEES={"tvam":"ekavacana","yuvām":"dvivacana","yūyam":"bahuvacana"}
_PRONOUN_SOURCE="https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_VII"


def _nominal_candidates(surface, declared, nominal_analyses):
    if surface not in _ADDRESSEES:
        return nominal_analyses(surface,declared)
    return [dict(lemma="yuṣmad",liṅga=None,vibhakti="prathamā",vacana=_ADDRESSEES[surface],
                 puruṣa="madhyama",witnesses=[dict(rule_id="SCL-RC4-ADDRESSEE-NOMINATIVE",
                    source=_PRONOUN_SOURCE,sections="§491a",output=surface)])]


def _req(ok,message):
    if not ok:raise ClauseRoleError(message)

def _canonical(v):
    return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)

def _morph_config(config):
    if config is None:return {}
    _req(isinstance(config,dict) and set(config)<={"nouns","verbs","frames"},"invalid morphology declaration registry")
    reserved=set(_FRAMES)|set(predicate_metadata())
    frames=config.get("frames",{})
    _req(isinstance(frames,dict) and len(frames)<=32 and all(isinstance(k,str) and k.isidentifier() and
        k not in reserved and isinstance(v,str) and v in _FRAMES for k,v in frames.items()),
        "declared predicates require a known role-frame template; built-ins cannot be overridden")
    if "verbs" in config:
        declarations=config["verbs"]
        _req(isinstance(declarations,list) and all(isinstance(r,dict) and isinstance(r.get("predicate"),str) and r["predicate"] not in reserved
            for r in declarations),"built-in predicate stems cannot be reclassified")
    if "nouns" in config:
        _req(isinstance(config["nouns"],dict),"declared noun stems must be a mapping")
        registered={**dict(NOUNS),**noun_declarations()}
        _req(all(k not in registered or registered[k]==v for k,v in config["nouns"].items()),
             "built-in noun classes cannot be reclassified")
    return config

def _known_verb(surface):
    p,root,n=_VERBS[surface]
    return dict(surface=surface,predicate=p,dhātu=root,vacana=n,puruṣa="prathama",lakāra="laṭ",pada="parasmaipada",
                tense="present",mood="indicative",force="statement",
                witnesses=[{"basis":"controlled inherited attested surface lookup; not a reconstructed derivation"}],
                **({"upasarga":"ā"} if p=="ānayati" else {}))

# Only these existing predicates may leave a singular third-person workflow
# participant to an explicit owner confirmation. Other omissions stay rejected.
_WORKFLOW_OMISSIONS = {
    "paṭhati": frozenset({"kartā"}),
    "preṣayati": frozenset({"kartā", "sampradāna"}),
    "dadāti": frozenset({"kartā", "sampradāna"}),
    "ānayati": frozenset({"kartā", "sampradāna"}),
}


def analyze_clause(source, config=None, *, workflow_roles=False):
    from .nominal_productive_rc4 import nominal_analyses
    from .verb_tam_rc4 import verb_analyses
    if workflow_roles:
        from .voice_person_rc4 import passive_reading
    cfg=_morph_config(config)
    _req(type(workflow_roles) is bool,"workflow role mode must be Boolean")
    _req(isinstance(source,str) and 1<=len(source)<=512,"expected a bounded Sanskrit clause")
    words=nfc(source).split()
    _req(1<=len(words)<=7,"expected one predicate and up to six explicit arguments")
    verbal={}
    metadata=predicate_metadata()
    for pos,surface in enumerate(words):
        forms=verb_analyses(surface,cfg.get("verbs"))
        if workflow_roles:
            v=passive_reading(surface)
            if v is not None:
                forms = [*forms, {**v, "surface":surface, "predicate":"paṭhati",
                         "tense":"present", "mood":"indicative", "force":"statement",
                         "witnesses":[v["voice_witness"],v["person_witness"]]}]
        # Prefer the productive evidence for identical built-in readings, not duplicate analyses.
        if surface in _VERBS:
            fallback=_known_verb(surface)
            sig=("predicate","vacana","puruṣa","lakāra","force")
            if not any(all(item.get(k)==fallback[k] for k in sig) for item in forms):
                forms=forms+[fallback]
        if surface=="paṭhitavyam":
            modal=dict(surface=surface,predicate="paṭhati",dhātu="paṭh",vacana="ekavacana",puruṣa=None,lakāra=None,pada=None,
                tense="unspecified",mood="gerundive",force="obligation_statement",witnesses=[dict(
                    basis="one supplied neuter singular gerundive form; no general gerundive derivation",
                    sūtra_context="3.1.96")])
            forms=forms+[modal]
        if forms:
            verbal[pos,1]=forms
    for tokens,formula in analysis_profiles():
        for pos in range(len(words)-len(tokens)+1):
            if tuple(words[pos:pos+len(tokens)])!=tokens:
                continue
            bucket=verbal.setdefault((pos,len(tokens)),[])
            signature=("predicate","vacana","puruṣa","lakāra","force")
            if not any(all(known.get(k)==formula[k] for k in signature) for known in bucket):
                bucket.append(formula)
    _req(len(verbal)==1,"expected exactly one supported predicate form or phrase; unsupported or ambiguous clause boundaries")
    (pos,width),forms=next(iter(verbal.items()))
    _req(1<=len(forms)<=MAX_ANALYSES,"too many predicate readings")
    declared={**noun_declarations(),**cfg.get("nouns",{})}
    # Retain the actual supplied surface in the binding. This is the same
    # bounded final nasal spelling variant used by the separate voice reviewer.
    def workflow_nominals(surface):
        rows=_nominal_candidates(surface,declared,nominal_analyses)
        if workflow_roles and surface.endswith("ṃ"):
            rows=[*rows,*_nominal_candidates(surface[:-1]+"m",declared,nominal_analyses)]
        return rows
    nominals={i:workflow_nominals(w) for i,w in enumerate(words) if not pos<=i<pos+width}
    complete=[]; total=0
    for guessed in forms:
        finite={"position":pos,**guessed}
        if width>1:finite["span"]=[pos,pos+width]
        predicate=finite["predicate"];force=finite["force"]
        info=metadata.get(predicate)
        concept=info["operation"] if info else None
        if info:
            finite.update(workflow_concept=concept,execution_class=info["execution_class"])
        template=predicate if predicate in _FRAMES else (info["frame"] if info else cfg.get("frames",{}).get(predicate))
        # Phrase predicates consume their fixed phrase rather than assigning roles to its individual tokens.
        if info and concept in ("schedule","retry"):
            frame=(("kartā","prathamā",True),);template="workflow-"+concept
        elif info and concept=="receive":
            frame=(("kartā","prathamā",True),("karma","dvitīyā",True),("apādāna","pañcamī",False))
        elif template is not None:
            frame=_FRAMES[template]
        else:continue
        obligation=force in ("obligation_statement","approval_report","approval_obligation")
        if obligation:
            # Only the listed controlled neuter singular constructions, not all passive/gerundive forms.
            frame=(("kartā","tṛtīyā",force=="obligation_statement"),("karma","prathamā",True))
        passive=finite.get("voice")=="passive"
        if passive:
            # Closed passive READ case frame. Do not equate a second
            # instrumental with an agent, or silently discard an argument.
            frame=(("kartā","tṛtīyā",False),("karma","prathamā",True),
                   ("adhikaraṇa","saptamī",False))
            template="paṭhati-passive"
        second=finite["puruṣa"]=="madhyama"
        confirmable=frozenset()
        if (workflow_roles and finite["puruṣa"]=="prathama" and finite["vacana"]=="ekavacana"
                and force in ("statement","directive") and not obligation):
            confirmable=_WORKFLOW_OMISSIONS.get(predicate,frozenset())
            frame=tuple((r,c,must and r not in confirmable) for r,c,must in frame)
        # If the nominative is unexpressed, record an addressee role without
        # inventing a token or substituting a simulator actor.
        if second:
            frame=tuple((r,c,False if r=="kartā" else must) for r,c,must in frame)
        required={r for r,_,must in frame if must}
        if not len(required)<=len(nominals)<=len(frame):continue
        selections=[]
        for position,items in nominals.items():
            licensed=[]
            for n in items:
                for r,case,_ in frame:
                    if n["vibhakti"]!=case:continue
                    if passive and r in ("karma","kartā") and n["vacana"]!="ekavacana":continue
                    if not obligation and not passive and r=="kartā":
                        if n["vacana"]!=finite["vacana"]:continue
                        if n.get("puruṣa","prathama")!=finite["puruṣa"]:continue
                    if obligation and r=="karma" and (n["vacana"]!="ekavacana" or n["liṅga"] not in ("napuṃsaka","napuṃsakaliṅga","neuter")):continue
                    sutra,iast=_ROLE_DEF[r]
                    licensed.append(dict(position=position,surface=words[position],lemma=n["lemma"],liṅga=n["liṅga"],
                        vibhakti=case,vacana=n["vacana"],morphology_trace=n.get("derivation",n.get("witnesses",[])),
                        role_definition_sutra=sutra,role_definition_iast=iast,role_definition_source=SOURCE,
                        licensing="SCL-RC4-local-decision-or-gerundive-frame" if obligation else "SCL-RC4-local-predicate-frame",
                        sense="motion-goal" if template=="gacchati" and r=="karma" else r,role=r,
                        **({"puruṣa":n["puruṣa"]} if "puruṣa" in n else {})))
            if not licensed:break
            selections.append(licensed)
        if len(selections)!=len(nominals):continue
        def explore(i,bound):
            nonlocal total
            total+=1
            _req(total<=MAX_NODES,"clause analysis budget exceeded; no partial result")
            if i==len(selections):
                if required<=set(bound):
                    complete.append(dict(finite_verb=finite,predicate_frame=dict(id="SCL-RC4-FRAME-"+template,
                        status="local controlled valency",licenses=[dict(role=r,vibhakti=c,required=m) for r,c,m in frame]),
                        bindings={r:bound[r] for r in sorted(bound)},
                        **({"unexpressed_workflow_roles":sorted(confirmable.intersection(r for r,_,_ in frame).difference(bound))}
                           if workflow_roles else {}),
                        **({"addressee":{"realization":"overt" if "kartā" in bound else "implicit",
                                         "vacana":finite["vacana"],"identity_status":"unresolved"}} if second else {})))
                    _req(len(complete)<=MAX_ANALYSES,"too many complete role readings; no partial result")
                return
            for item in selections[i]:
                r=item["role"]
                if r not in bound:explore(i+1,{**bound,r:item})
        explore(0,{})
    unique=list({_canonical(c):c for c in complete}.values())
    _req(bool(unique),"no complete reading with the supported predicate and case frame")
    return dict(schema=SCHEMA,input=" ".join(words),status="single" if len(unique)==1 else "ambiguous",
                config_digest=sha256(_canonical(cfg).encode()).hexdigest(),
                vocabulary_digest=sha256(_canonical(vocabulary()).encode()).hexdigest(),analyses=unique,
                force_classes=sorted({c["finite_verb"]["force"] for c in unique}),
                boundary="grammatical evidence only; not authorization or observed fact")

def verify_clause_analysis(report,config=None,*,workflow_roles=False):
    try:
        return type(report) is dict and _canonical(report)==_canonical(analyze_clause(report["input"],config,workflow_roles=workflow_roles))
    except (ValueError,TypeError,KeyError,OverflowError):
        return False

def main(argv=None):
    import argparse
    from pathlib import Path
    ap=argparse.ArgumentParser(description="Review controlled Sanskrit morphology, tense, and mood; does not execute.")
    ap.add_argument("source",help="One clause, quoted as a shell argument")
    ap.add_argument("--morphology",type=Path,help="JSON declarations for stems and role-frame templates")
    args=ap.parse_args(argv)
    try:
        result=analyze_clause(args.source,json.loads(args.morphology.read_text()) if args.morphology else None)
    except (ValueError,TypeError,KeyError,OverflowError,OSError) as error:
        ap.exit(2,str(error)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
