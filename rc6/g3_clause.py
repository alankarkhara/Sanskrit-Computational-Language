"""G3: finite generated morphological lattice + lexical dependency search.

Structural readings only; no world grounding, execution, or global Sanskrit
completeness claim. Caller can extend the reviewed lexical profile explicitly.
"""
from collections import defaultdict
from itertools import product
from math import prod
import unicodedata
from rc6.g2_backend import Deriver
from rc6.panini_case import license_cases
from rc6.review import fingerprint

SCHEMA="scl.rc6.g3.structural/1"
CASES={"Prathama":"prathamā","Dvitiya":"dvitīyā","Trtiya":"tṛtīyā","Caturthi":"caturthī",
       "Panchami":"pañcamī","Sasthi":"ṣaṣṭhī","Saptami":"saptamī"}
NUMBERS=("Eka","Dvi","Bahu")
PERSONS=("Prathama","Madhyama","Uttama")
LAKARAS=("Lat","Lit","Lut","Lrt","Lot","Lan","VidhiLin","AshirLin","Lun","Lrn")
MAX_TOKENS=16
MAX_SEARCH=50000
MAX_CANDIDATES=512
# stem, grammatical gender, stem kind, lexical sort, kind, person
NOUNS=(
 ("rāma","Pum","basic","human","noun","Prathama"),
 ("sītā","Stri","nyap","human","noun","Prathama"),
 ("guru","Pum","basic","human","noun","Prathama"),
 ("bāla","Pum","basic","human","noun","Prathama"),
 ("rājan","Pum","basic","human","noun","Prathama"),
 ("śiṣya","Pum","basic","human","noun","Prathama"),
 ("pustaka","Napumsaka","basic","document","noun","Prathama"),
 ("patra","Napumsaka","basic","document","noun","Prathama"),
 ("phala","Napumsaka","basic","food","noun","Prathama"),
 ("jala","Napumsaka","basic","liquid","noun","Prathama"),
 ("gṛha","Napumsaka","basic","location","noun","Prathama"),
 ("lekhanī","Stri","nyap","instrument","noun","Prathama"),
 *(( "tad",g,"basic","unknown","pronoun","Prathama") for g in ("Pum","Stri","Napumsaka")),
 ("asmad","Pum","basic","human","pronoun","Uttama"),
 ("yuṣmad","Pum","basic","human","pronoun","Madhyama"),
 *(( "nava",g,"nyap" if g=="Stri" else "basic","property","adjective","Prathama") for g in ("Pum","Napumsaka")),
 ("navā","Stri","nyap","property","adjective","Prathama"),
)
# root id, sanadi, sense, required non-agent roles, optional adjunct roles
# Locally authored provisional lexical frames, not derived by the sūtras.
VERBS=(
 ("01.0381",(),"read",("karman",),("karana","adhikarana")),
 ("01.1137",(),"go",(),("motion_goal","apadana","adhikarana","karana")),
 ("01.0051",(),"eat",("karman",),("karana","adhikarana")),
 ("01.1074",(),"drink",("karman",),("karana","adhikarana")),
 ("01.0994",("Ric",),"cause_to_understand",("karman",),("karana","adhikarana")),
 ("06.0092",(),"write",("karman",),("karana","adhikarana")),
 ("03.0010",(),"give",("karman","sampradana"),("karana","adhikarana")),
 ("01.0706",("Ric",),"send",("karman","sampradana"),("karana","adhikarana")),
 ("02.0060",(),"exist",(),("adhikarana",)),
 ("09.0043",(),"know",("karman",),("adhikarana",)),
)
# Sort restrictions are declared application assumptions, not language-wide laws.
SORTS={"karta":{"human","unknown"},"karman":{"human","document","food","liquid","location","instrument","unknown"},
 "sampradana":{"human","unknown"},"karana":{"instrument","unknown"},
 "apadana":{"location","unknown"},"adhikarana":{"location","unknown"},"motion_goal":{"location","unknown"}}

class SearchLimit(Exception): pass

class Grammar:
    def __init__(self,nouns=NOUNS,verbs=VERBS,deriver=None):
        self.d=deriver or Deriver(); self.nouns=tuple(nouns); self.verbs=tuple(verbs)
        if not self.nouns or not self.verbs or len(self.nouns)>128 or len(self.verbs)>64:raise ValueError("finite lexical profile required")
        for stem,g,kind,sort,cat,person in self.nouns:
            if sort not in {"human","document","food","liquid","location","instrument","unknown","property"} or cat not in {"noun","pronoun","adjective"} or person not in PERSONS:raise ValueError("invalid lexical nominal")
        for root,sanadi,sense,required,optional in self.verbs:
            if not isinstance(sense,str) or not sense or len(set(required+optional))!=len(required+optional) or set(required+optional)-set(SORTS) or "karta" in required+optional:raise ValueError("invalid frame")
        self.profile=fingerprint([SCHEMA,self.d.meta["commit"],self.nouns,self.verbs,LAKARAS,MAX_TOKENS,MAX_SEARCH,MAX_CANDIDATES])
        if hasattr(self.d,'profile_id'): self.profile=fingerprint([self.profile,self.d.profile_id])
        self.nom=defaultdict(dict); self.pred=defaultdict(dict); self.failures=[]; self.stats=defaultdict(int); self.rule_ids=set()
        for stem,g,kind,sort,cat,person in self.nouns:
            for c,n in product(CASES,NUMBERS):
                req=dict(mode="subanta",stem=stem,stem_kind=kind,linga=g,vibhakti=c,vacana=n)
                self._add(self.nom,req,dict(lemma=stem,gender=g,case=c,number=n,sort=sort,category=cat,person=person))
        for root,sanadi,sense,required,optional in self.verbs:
            frame=dict(sense=sense,required=list(required),optional=list(optional),root_id=root,sanadi=list(sanadi))
            voices=["Kartari"]+ (["Karmani"] if "karman" in required else [])
            for lak,voice,p,n in product(LAKARAS,voices,PERSONS,NUMBERS):
                req=dict(mode="tinanta",root_id=root,sanadi=list(sanadi),lakara=lak,prayoga=voice,purusha=p,vacana=n)
                self._add(self.pred,req,dict(frame=frame,voice=voice,number=n,person=p,lakara=lak,category="finite"))
            # Explicitly bounded predicative ktavatu profile, not attributive or all participles.
            for g,n in product(("Pum","Stri","Napumsaka"),NUMBERS):
                req=dict(mode="krdanta_subanta",root_id=root,sanadi=list(sanadi),krt="ktavatu",linga=g,vibhakti="Prathama",vacana=n)
                self._add(self.pred,req,dict(frame=frame,voice="Kartari",number=n,person="Prathama",lakara=None,gender=g,category="predicative_ktavatu"))
    @classmethod
    def with_native(cls,binary,**profile):
        """Opt-in exact native morphology; existing G2 path stays unchanged."""
        from rc6.native_clause_deriver import NativeClauseDeriver
        return cls(deriver=NativeClauseDeriver(binary),**profile)
    def analyze_typed_relation(self,domain,facts):
        """Explicit semantic premises only; use the selected grammar backend."""
        if hasattr(self.d,'analyze_typed_relation'):
            return self.d.analyze_typed_relation(domain,facts)
        from rc6.panini_relations import derive
        return dict(derive(domain,facts),backend='compatibility')
    def derive_typed_relation(self,role_facts,case_context,*,stem,stem_kind,gender,number,encoding="IAST"):
        """Compose explicit role/case premises with this grammar's morphology.
        Preserve every branch and report incomplete realizations explicitly.
        Does not infer semantic premises from input text or authorize actions.
        """
        from rc6.panini_relations import role_to_cases
        out=(self.d.role_to_cases(role_facts,case_context) if hasattr(self.d,'role_to_cases')
             else role_to_cases(role_facts,case_context))
        for branch in out['branches']:
            branch['realizations']=[]
            for case in branch['case']['values']:
                req=dict(mode='subanta',stem=stem,stem_kind=stem_kind,linga=gender,
                         vibhakti=case,vacana=number,encoding=encoding)
                branch['realizations'].append(dict(case=case,derivation=self.d.derive(req)))
        out['profile']=self.profile
        out['complete']=bool(out['branches']) and all(
            b['realizations'] and all(r['derivation']['status']=='derived' for r in b['realizations'])
            for b in out['branches'])
        return out
    def _realize_native_context(self, domain, context, finite, *, root_id, number,
                                person, prayoga, sanadi, encoding):
        """Compose the native license and native morphology without a Python fallback.

        Native context values are rule-indexed alternatives, not a flat list.
        Preserve their provenance, including shared alternatives and abstract
        licenses which cannot yet be realized. A provisional license is retained
        for clarification but never treated as an established morphological fact.
        """
        license = self.analyze_typed_context(domain, context)
        by_candidate = {}
        for item in license.get('value') or []:
            for candidate in item['license']:
                by_candidate.setdefault(candidate, set()).add(item['rule_id'])
        branches = []
        for candidate, rules in sorted(by_candidate.items()):
            d = None
            status = 'unresolved'
            if license['status'] != 'licensed':
                status = 'provisional'
            elif candidate in finite:
                d = self.d.derive(dict(mode='tinanta', root_id=root_id,
                    sanadi=list(sanadi), lakara=finite[candidate], prayoga=prayoga,
                    purusha=person, vacana=number, encoding=encoding))
                status = d['status']
            branches.append(dict(candidate=candidate, rule_ids=sorted(rules),
                                 derivation=d, status=status))
        complete = (license['status'] == 'licensed' and bool(branches)
                    and all(b['status'] == 'derived' for b in branches))
        return dict(license=license, branches=branches, profile=self.profile,
                    complete=complete, realization_complete=complete,
                    exhaustive=False, authorized=False, executed=False)

    def derive_typed_modality(self,context,*,root_id,number,person,prayoga="Kartari",sanadi=(),encoding="IAST"):
        """Keep all explicitly licensed alternatives; no context inferred from prose.

        The native path queries the native contextual grammar before morphology.
        Prohibitive luN is deliberately unresolved: ordinary augmented aorist
        morphology is not a valid substitute for the prohibitive construction.
        The pre-existing compatibility API remains unchanged.
        """
        finite={'law':'Lat','lfw':'Lrt','liN':'VidhiLin','low':'Lot','lfN':'Lrn'}
        if hasattr(self.d,'analyze_typed_context'):
            return self._realize_native_context('modality',context,finite,
                root_id=root_id,number=number,person=person,prayoga=prayoga,
                sanadi=sanadi,encoding=encoding)
        from rc6.panini_modality27 import derive
        license=derive(**context)
        branches=[]
        for candidate in license['value'] or []:
            branch=dict(candidate=candidate,derivation=None,status='unresolved')
            if candidate in finite:
                req=dict(mode='tinanta',root_id=root_id,sanadi=list(sanadi),
                         lakara=finite[candidate],prayoga=prayoga,purusha=person,vacana=number,encoding=encoding)
                branch['derivation']=self.d.derive(req)
                branch['status']=branch['derivation']['status']
            branches.append(branch)
        return dict(license=license,branches=branches,profile=self.profile,
                    complete=bool(branches) and all(b['status']=='derived' for b in branches),
                    authorized=False,executed=False)
    def derive_typed_temporal(self, context, *, root_id, number, person, prayoga="Kartari", sanadi=(), encoding="IAST"):
        """Realize explicitly licensed finite forms; ordinary tense branches remain open."""
        finite={'law':'Lat','lfw':'Lrt','liw':'Lit','laN':'Lan','luN':'Lun','liN':'VidhiLin'}
        if hasattr(self.d,'analyze_typed_context'):
            # Legacy temporal API did not require optional flags which cannot
            # participate in the requested construction. Supply neutral values
            # solely when their irrelevance follows from the explicit time and
            # construction; retain the original premises and record every fill.
            # Never default a flag that could alter the selected rule.
            facts=dict(context)
            time, construction = facts.get('time'), facts.get('context')
            irrelevant=[]
            if time in ('past','present','future') and isinstance(construction,str):
                active={
                    'expects_clause': time=='past' and construction=='remembering' and facts.get('particle')=='yad',
                    'recent': time=='past' and construction=='question',
                    'interrogative': time=='future' and construction=='wish_to_obtain',
                    'later_muhurta': time=='future' and construction=='imperative_sense',
                }
                for flag, relevant in active.items():
                    if not relevant and flag not in facts:
                        facts[flag]=False
                        irrelevant.append(flag)
            result=self._realize_native_context('temporal',facts,finite,
                root_id=root_id,number=number,person=person,prayoga=prayoga,
                sanadi=sanadi,encoding=encoding)
            result['original_premises']=dict(context)
            result['inapplicable_premises']=irrelevant
            return result
        from rc6.panini_predicate28 import temporal
        license=temporal(**context)
        branches=[]
        for candidate in license['value'] or []:
            d=None
            if candidate in finite:
                d=self.d.derive(dict(mode='tinanta',root_id=root_id,sanadi=list(sanadi),lakara=finite[candidate],prayoga=prayoga,purusha=person,vacana=number,encoding=encoding))
            branches.append(dict(candidate=candidate,derivation=d,status=d['status'] if d else 'unresolved'))
        return dict(license=license,branches=branches,profile=self.profile,
                    exhaustive=False,realization_complete=bool(branches) and all(b['status']=='derived' for b in branches),authorized=False,executed=False)
    def analyze_typed_license(self,domain,facts):
        """Explicit native licensing when selected, otherwise CERT28–30 compatibility."""
        if hasattr(self.d,'analyze_typed_license'):
            return self.d.analyze_typed_license(domain,facts)
        from rc6 import panini_taddhita29,panini_affix30,panini_clause28,panini_predicate28
        from rc6.panini_primitives import result
        fn={'nominal':panini_taddhita29.derive,'affix':panini_affix30.derive,
            'nonfinite':panini_clause28.contextual_affixes,'predicate':panini_predicate28.nominalize}.get(domain)
        return dict(fn(**facts) if fn else result('unsupported_license_domain',facts,None,[]),backend='compatibility')
    def analyze_typed_phonology(self,domain,facts):
        """Use the selected backend on explicit phonological premises, no fallback."""
        if hasattr(self.d,'analyze_typed_phonology'):
            return self.d.analyze_typed_phonology(domain,facts)
        from rc6 import panini_recitation29 as r,panini_phonology29 as p,panini_morph30 as m
        from rc6.panini_primitives import result
        f=dict(facts)
        if domain in ('pada82','pada83','pada84','compound','anga'):
            if f.get('domain',domain)!=domain:
                return dict(result('domain_mismatch',f,None,[]),backend='compatibility')
            f['domain']=domain
        fn={'duplication':r.duplicate,'clausal_accent':r.accent,'pluta':r.pluta,
            'pada82':p.derive,'pada83':p.derive,'pada84':p.derive,
            'compound':m.morph,'anga':m.morph,'sound':m.sound_change,'accent6':m.accent}.get(domain)
        return dict(fn(**f) if fn else result('unsupported_phonology_domain',f,None,[]),backend='compatibility')
    def analyze_typed_context(self,domain,facts):
        """Explicit typed grammar; previous compatibility methods remain unchanged."""
        if hasattr(self.d,'analyze_typed_context'):
            return self.d.analyze_typed_context(domain,facts)
        from rc6.panini_primitives import result
        return dict(result('native_context_unavailable',facts,None,[]),
                    backend='compatibility',exhaustive=False)
    def derive_typed_nonfinite(self, context, *, root_id, sanadi=(), encoding="IAST"):
        """Only simple infinitives are sent to morphology. Contextually compounded
        suffixes or Vedic exceptions require a richer backend request."""
        from rc6.panini_clause28 import contextual_affixes
        license=self.analyze_typed_license('nonfinite',context)
        branches=[]
        for item in license['value'] or []:
            for affix in item['license'].get('affixes',[]):
                d=None
                if item['rule_id'] in ('3.4.65','3.4.66') and affix=='tumun' and not license.get('blocking_pending'):
                    d=self.d.derive(dict(mode='krdanta',root_id=root_id,sanadi=list(sanadi),krt='tumun',encoding=encoding))
                branches.append(dict(rule_id=item['rule_id'],affix=affix,derivation=d,status=d['status'] if d else 'unresolved'))
        return dict(license=license,branches=branches,profile=self.profile,
                    exhaustive=False,realization_complete=bool(branches) and all(b['status']=='derived' for b in branches),authorized=False,executed=False)
    def derive_typed_nominal(self, context, *, stem, stem_kind="basic", encoding="SLP1"):
        """Typed nominal licenses, then optional unconditioned morphology.
        Semantic validation and exhaustive analysis are explicitly outstanding.
        No morphology query on missing/mismatched base or exclusions.
        """
        from rc6.panini_taddhita29 import derive
        license=self.analyze_typed_license('nominal',context)
        branches=[]
        try:base=self.d.slp(stem,encoding)
        except (ValueError,TypeError,KeyError):base=None
        for item in license['value'] or []:
            effect=item['license']
            for affix in effect.get('affixes',[]):
                d=None
                if (base is not None and context.get('stem')==base and context.get('construction')=='taddhita'
                    and not license.get('blocking_pending') and set(effect)=={'affixes'} and not any(affix in x['license'].get('exclude',[]) for x in license['value'])):
                    d=self.d.derive(dict(mode='taddhita',stem=stem,stem_kind=stem_kind,taddhita=affix,encoding=encoding))
                branches.append(dict(rule_id=item['rule_id'],affix=affix,derivation=d,status=d['status'] if d else 'unresolved'))
        return dict(license=license,branches=branches,profile=self.profile,exhaustive=False,
                    semantic_constraint_unverified=True,authorized=False,executed=False)
    @staticmethod
    def license_typed_extended_grammar(kind, **facts):
        """Bounded explicit grammar operations. No automatic semantic inference."""
        from rc6 import panini_morph30,panini_affix30,panini_residual30,panini_closure31
        from rc6.panini_primitives import result
        fn={'morphology':panini_morph30.morph,'sound':panini_morph30.sound_change,
            'accent':panini_morph30.accent,'reduplication':panini_morph30.reduplicate,
            'affix':panini_affix30.derive,'residual':panini_residual30.derive,'closure':panini_closure31.derive}.get(kind)
        return fn(**facts) if fn else result('unknown_extended_grammar_operation',facts,None,[])
    @staticmethod
    def license_typed_recitation(operation, **facts):
        from rc6 import panini_recitation29,panini_phonology29
        fn={'duplication':panini_recitation29.duplicate,'accent':panini_recitation29.accent,
            'pluta':panini_recitation29.pluta,'tripadi':panini_phonology29.derive}.get(operation)
        if fn is None:
            from rc6.panini_primitives import result
            return result('unknown_recitation_operation',facts,None,[])
        return fn(**facts)
    @staticmethod
    def license_typed_suffix_roles(**facts):
        from rc6.panini_clause28 import suffix_roles
        return suffix_roles(**facts)
    @staticmethod
    def license_typed_compound(frame,facts):
        from rc6.panini_compounds27 import compound
        return compound(frame,facts)
    @staticmethod
    def license_typed_pada(root,**facts):
        from rc6.panini_pada27 import pada
        return pada(root,**facts)
    def _add(self,index,req,analysis):
        r=self.d.derive(req);self.stats["requests"]+=1
        if r["status"] not in ("derived","no_derivation_returned"):
            self.failures.append(dict(request=req,status=r["status"]));return
        self.stats["nonempty"]+=bool(r["variants"])
        for v in r["variants"]:
            self.stats["variants"]+=1
            self.rule_ids.update(s["canonical_rule_id"] for s in v["history"] if s["canonical_rule_id"])
            data=dict(analysis,request=req)
            key=fingerprint(data)
            entry=index[v["surface_slp1"]].setdefault(key,dict(data,id=key,trace_ids=[]))
            if v["id"] not in entry["trace_ids"]:entry["trace_ids"].append(v["id"])
    def _out(self,source,status,reason=None,**kw):
        return dict(schema=SCHEMA,source=source,profile=self.profile,status=status,reason=reason,
          candidates=[],authorized=False,executed=False,world_grounded=False,**kw)
    def analyze(self,source,*,encoding="IAST",participants=None,antecedents=None):
        if not isinstance(source,str) or not 1<=len(source)<=512 or encoding not in ("IAST","SLP1","Devanagari"):
            return self._out(source,"unsupported","invalid_input")
        participants={} if participants is None else participants; antecedents={} if antecedents is None else antecedents
        if not isinstance(participants,dict) or set(participants)-{"speaker","addressee"} or not isinstance(antecedents,dict) or any(not isinstance(k,str) or not k.isdecimal() for k in antecedents) or any(not isinstance(v,str) or not v for v in [*participants.values(),*antecedents.values()]):
            return self._out(source,"unsupported","invalid_context")
        if self.failures:return self._out(source,"needs_evidence","incomplete_generated_profile",failures=self.failures)
        words=unicodedata.normalize("NFC",source).split()
        if len(words)>MAX_TOKENS:return self._out(source,"limit_exceeded","token_limit")
        try:slp=[self.d.slp(w,encoding) for w in words]
        except ValueError:return self._out(source,"unsupported","not_separated_word_input")
        # In this citation profile only, final anusvara has the explicitly
        # declared word-final -m normalization, with original form retained.
        normalized=[w[:-1]+"m" if w.endswith("M") else w for w in slp]
        lattice=[dict(index=i,surface=words[i],slp1=w,normalized_slp1=n,
                    nominals=list(self.nom.get(n,{}).values()),predicates=list(self.pred.get(n,{}).values()))
                    for i,(w,n) in enumerate(zip(slp,normalized))]
        vs=[i for i,x in enumerate(lattice) if x["predicates"]]
        neg=[i for i,w in enumerate(slp) if w=="na"]; question=[i for i,w in enumerate(slp) if w=="kim"]
        def out(status,reason=None,**kw):return self._out(source,status,reason,lattice=lattice,**kw)
        if len(vs)!=1:return out("unsupported","expected_one_predicate")
        vi=vs[0]
        if neg and neg!=[vi-1]:return out("needs_clarification","negation_scope")
        if question and question!=[0]:return out("needs_clarification","interrogative_scope")
        # 'kim' has interrogative alternative readings outside this profile.
        special=set(neg+question)
        if any(lattice[i]["nominals"] or lattice[i]["predicates"] for i in special):
            return out("needs_clarification","particle_morphology_overlap")
        if lattice[vi]["nominals"] or any(i!=vi and x["predicates"] for i,x in enumerate(lattice)):
            return out("needs_clarification","predicate_category_overlap")
        inds=[i for i in range(len(words)) if i!=vi and i not in special]
        if any(not lattice[i]["nominals"] for i in inds):return out("unsupported","unknown_or_unconsumed_token")
        budget=0; meanings={}
        def tick():
            nonlocal budget
            budget+=1
            if budget>MAX_SEARCH:raise SearchLimit
        try:
            if prod(len(lattice[i]["nominals"]) for i in inds)*len(lattice[vi]["predicates"])>MAX_SEARCH:raise SearchLimit
            for v in lattice[vi]["predicates"]:
                for ns in product(*(lattice[i]["nominals"] for i in inds)):
                    tick()
                    for m in self._assign(v,vi,dict(zip(inds,ns)),participants,antecedents,bool(neg),bool(question),tick):
                        k=fingerprint(m);meanings[k]=m
                        if len(meanings)>MAX_CANDIDATES:raise SearchLimit
        except SearchLimit:return out("limit_exceeded","search_limit_no_truncation")
        if not meanings:return out("unsupported","no_complete_role_assignment")
        cs=[dict(id=k,meaning=meanings[k]) for k in sorted(meanings)]
        blockers=sorted({b for c in cs for b in c["meaning"]["unresolved"]})
        r=out("structural_ambiguous" if len(cs)>1 else "structural_single",unresolved=blockers,search_steps=budget,declared_context=dict(participants=participants,antecedents=antecedents),
              scope="relative_to_declared_generated_lexicon_and_frames")
        r["candidates"]=cs
        if len(cs)>1:r["question"]=dict(id=fingerprint([self.profile,source,encoding,participants,antecedents,[c["id"] for c in cs]]),options=[c["id"] for c in cs])
        return r
    def analyze_connected(self,source,vocabulary,**context):
        """C4 bounded sandhi inverse -> G3, preserving every path report."""
        from rc6.sandhi_c4 import analyze
        seg=analyze(source,vocabulary)
        if seg["status"] not in ("single","ambiguous"):
            return self._out(source,seg["status"],"segmentation_unresolved",segmentation=seg)
        paths=[dict(segmentation_id=p["id"],report=self.analyze(" ".join(p["parts"]),**context))
               for p in seg["readings"]]
        if len(paths)!=1:
            return self._out(source,"needs_clarification","multiple_segmentation_paths",segmentation=seg,paths=paths)
        # Embed rather than rewrite the source of the inner report.
        inner=paths[0]["report"]
        return dict(inner,source=source,segmentation=seg,paths=paths)
    @staticmethod
    def _binding(i,n,participants,antecedents):
        b=dict(token=i,lemma=n["lemma"],number=n["number"],case=n["case"],gender=n["gender"],analysis_id=n["id"])
        if n["category"]=="pronoun":
            if n["person"]=="Prathama":b["reference"]=antecedents.get(str(i))
            else:b["reference"]=participants.get("speaker" if n["person"]=="Uttama" else "addressee")
            if b["reference"] is None:b["unresolved_reference"]=True
        return b
    def _assign(self,v,vi,ns,participants,antecedents,neg,question,tick):
        frame=v["frame"];passive=v["voice"]=="Karmani"; expressed="karman" if passive else "karta"
        roles=["karta",*frame["required"],*frame["optional"]]
        heads={i:n for i,n in ns.items() if n["category"]!="adjective" and n["case"]!="Sasthi"}
        mods={i:n for i,n in ns.items() if i not in heads}
        opts=[]
        for i,n in heads.items():
            choices=[]
            for role in roles:
                admitted = SORTS["karman"] if role=="karta" and frame["sense"]=="exist" else SORTS[role]
                if n["sort"] not in admitted:continue
                if role==expressed:
                    if n["number"]!=v["number"] or n["person"]!=v["person"]:continue
                    if v["category"]=="predicative_ktavatu" and n["gender"]!=v["gender"]:continue
                motion=role=="motion_goal"
                r=license_cases(dict(role="karman" if motion else role,expressed=role==expressed,
                    motion_goal=True if motion else False if role=="karman" else None,route=False if motion else None,nominal_only=role==expressed))
                if CASES[n["case"]] in r["cases"]:
                    choices.append((role,dict(self._binding(i,n,participants,antecedents),case_witness=r)))
            if not choices:return
            opts.append(choices)
        for chosen in product(*opts):
            tick()
            if len({r for r,b in chosen})!=len(chosen):continue
            b=dict(chosen); unresolved=[]
            # A missing expressed agent is only admitted for explicit contextual
            # first/second-person ellipsis; third-person absence is not admitted,
            # not used to rescue overt number/person mismatches.
            if expressed not in b:
                if any(n["case"]=="Prathama" for n in heads.values()):continue
                if expressed!="karta" or v["category"]!="finite" or v["person"]=="Prathama":continue
                who="speaker" if v["person"]=="Uttama" else "addressee"
                ref=participants.get(who)
                b["karta"]=dict(token=None,implicit=True,number=v["number"],person=v["person"],reference=ref)
                if ref is None:unresolved.append("implicit_"+who+"_reference")
                if v["number"]!="Eka":unresolved.append("implicit_participant_group_membership")
            if passive and "karta" not in b:b["karta"]=dict(token=None,implicit=True,reference=None);unresolved.append("passive_agent_unspecified")
            if not set(frame["required"])<=set(b):continue
            # Modifier attachment is enumerated; genitive relation is not fixed.
            modopts=[]
            for i,n in mods.items():
                choices=[]
                for j,h in heads.items():
                    if n["category"]=="adjective" and (n["gender"],n["number"],n["case"])!=(h["gender"],h["number"],h["case"]):continue
                    if n["category"]=="adjective" and n["case"]=="Sasthi":continue
                    choices.append(dict(modifier=self._binding(i,n,participants,antecedents),head_token=j,
                                  relation="adjectival_property" if n["category"]=="adjective" else "genitive_relation_unspecified"))
                if not choices:break
                modopts.append(choices)
            if len(modopts)!=len(mods):continue
            for ms in product(*modopts):
                tick(); pending=list(unresolved)
                for x in [*b.values(),*(m["modifier"] for m in ms)]:
                    if x.get("unresolved_reference"):pending.append("pronoun_reference:"+str(x["token"]))
                    if x.get("reference") is not None and x.get("number") in ("Dvi","Bahu"):pending.append("reference_group_membership:"+str(x["token"]))
                if any(m["relation"]=="genitive_relation_unspecified" for m in ms):pending.append("genitive_relation")
                if v["lakara"] in ("Lot","VidhiLin","AshirLin","Lrn"):pending.append("speech_act_or_modality")
                if question:pending.append("kim_interpretation_and_question_force")
                if frame["sense"]=="send":pending.append("send_mode_not_fixed_by_grammar")
                yield dict(predicate=frame["sense"],predicate_kind="state" if frame["sense"] in ("exist","know") else "action",predicate_token=vi,predicate_analysis_id=v["id"],root_id=frame["root_id"],
                       grammatical_tam={k:v.get(k) for k in ("category","lakara","voice","number","person","gender")},
                       roles=b,modifiers=list(ms),polarity="negative" if neg else "positive",
                       speech_act="unresolved" if question or "speech_act_or_modality" in pending else "assertion_profile",
                       unresolved=sorted(set(pending)))
