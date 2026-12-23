"""CERT47 bilingual construction review: explicit bounded syntax and binding.

Sanskrit input is unsandhied IAST citation form, not unrestricted connected
Sanskrit. Parentheses/commas are SCL-controlled delimiters. The inherited C3
clause validator supplies predicate, case, agreement and TAM evidence.
No world truth, authority, or complete cross-language equivalence is inferred.
"""
from dataclasses import asdict
from copy import deepcopy
from itertools import product
from pathlib import Path
import json,re,unicodedata
from rc6 import alankar46 as old
from rc6.clause import Entity
from rc6.clause_c4 import analyze as analyze_c4
from rc6.clause_c3 import _analyze_sanskrit, _snapshot_entities
from rc6.morphology_c3 import nominal_analyses
from rc6.review import fingerprint, label_safe, norm

SCHEMA='scl.rc6.construction-review/2'
PREFIX='SCL-E2 '
MAX_DEPTH=8
MAX_SOURCE=4096
MAX_CANDIDATES=128
INVENTORY=Path(__file__).resolve().parents[1]/'research/rc6/cert47/constructions.json'
RULE=dict(relative='AL-47-SA-RELATIVE',iti='AL-47-SA-ITI',
          subordinate='AL-47-SA-SUBORDINATE',sa_nonfinite='AL-47-SA-NONFINITE',restrictive='AL-47-EN-RESTRICTIVE',
          nonfinite='AL-47-EN-CONTROL',ellipsis='AL-47-ELLIPSIS',
          coreference='AL-47-COREFERENCE',compare='AL-47-CROSS-PROJECTION',
          replay='AL-47-REPLAY')
# Surface forms are a small singular pronoun table, not a new sūtra engine.
# Gender and case remain distinct. For syncretic neuter retain both readings.
PAIRS=(
 ('yaḥ','saḥ','puṃliṅga',('prathamā',),'person'),
 ('yam','tam','puṃliṅga',('dvitīyā',),'person'),
 ('yena','tena','puṃliṅga',('tṛtīyā',),'person'),
 ('yasmai','tasmai','puṃliṅga',('caturthī',),'person'),
 ('yā','sā','strīliṅga',('prathamā',),'person'),
 ('yām','tām','strīliṅga',('dvitīyā',),'person'),
 ('yayā','tayā','strīliṅga',('tṛtīyā',),'person'),
 ('yasyai','tasyai','strīliṅga',('caturthī',),'person'),
 ('yat','tat','napuṃsakaliṅga',('prathamā','dvitīyā'),'document'),
)
# The kind column is a local typed frame admission policy; gender does not
# establish semantic type in Sanskrit at large.
REL={a:(g,c,k) for a,b,g,c,k in PAIRS}
COR={b:(g,c,k) for a,b,g,c,k in PAIRS}
MARKERS=set(REL)|set(COR)|{'iti','yadi','tarhi','yadā','tadā','yasmāt','tasmāt','yadyapi','tathāpi','ca','vā','vadati','manyate'}

class Block(ValueError):
    pass

def construction_inventory_v2():
    return json.loads(INVENTORY.read_text(encoding='utf8'))

def _product(*parts):
    n=1
    for p in parts:n*=len(p)
    if n>MAX_CANDIDATES:raise Block('candidate_limit_no_truncation')
    return product(*parts)

def _typed_entity(alias,kind,es):
    if alias.lower() in old.RESERVED:raise Block('unresolved_pronoun')
    found=[dict(id=e.key,type=e.kind,provenance=e.provenance) for e in es if e.kind==kind and norm(alias) in map(norm,e.aliases)]
    if not found:raise Block('unbound_entity')
    if len(found)>MAX_CANDIDATES:raise Block('candidate_limit_no_truncation')
    return found

def _sa_leaf(text,es,session,snapshot,lookup=nominal_analyses,allowed=()):
    if not text or text.strip()!=text or any(x in text for x in '(),;:!?."।“”') or (set(text.split())&MARKERS)-set(allowed):
        raise Block('unsupported_sanskrit_operand')
    # Do not substitute guessed segmentation or pronoun reference.
    r=_analyze_sanskrit(text,es,session=session,snapshot=snapshot,nominal_lookup=lookup)
    if r['status'] not in ('represented','needs_confirmation') or not r['candidates']:
        raise Block('unresolved_sanskrit_leaf:'+str(r.get('reason') or r['status']))
    if len(r['candidates'])>MAX_CANDIDATES:raise Block('candidate_limit_no_truncation')
    if any(c['meaning'].get('speech_act')!='assert' for c in r['candidates']):
        raise Block('non_assertion_operand')
    return [dict(op='clause',meaning=c['meaning']) for c in r['candidates']],r.get('grammar')

def _virtual(es,kind):
    # A reserved temporary binder entity, never a world entity. Refuse
    # collisions rather than accidentally grounding a variable in a catalog.
    key='__SCL47_RELATIVE__'; alias='SCL47Relative'
    if any(e.key==key or norm(alias) in map(norm,e.aliases) for e in es):
        raise Block('reserved_binder_collision')
    return Entity(key,kind,(alias,),'synthetic:bound-variable')

def _abstract(tree,key,kind):
    """Replace only the synthetic role slot, never source/world identities."""
    roles=tree['meaning']['roles']
    hits=[r for r,v in roles.items() if v.get('id')==key]
    if len(hits)!=1:raise Block('single_gap_role_required')
    role=hits[0]
    return dict(tree,meaning=dict(tree['meaning'],roles=dict(roles,**{role:dict(variable='$relative',type=kind)}))),role

def _sa_rel(left,right,es,session,snapshot):
    rs=[w for w in left.split() if w in REL];cs=[w for w in right.split() if w in COR]
    if len(rs)!=1 or len(cs)!=1:raise Block('exact_one_relative_and_correlative_required')
    a,b=rs[0],cs[0];ga,ca,ka=REL[a];gb,cb,kb=COR[b]
    # Masculine/neuter instrumental/dative forms are syncretic. Require
    # an independently explicit gender form in at least one clause; do not
    # narrow a pair of syncretic forms to masculine from the catalog.
    if a in ('yena','yasmai') and b in ('tena','tasmai'):raise Block('relative_gender_syncretism_unresolved')
    if ga!=gb or ka!=kb:raise Block('relative_gender_number_mismatch')
    virtual=_virtual(es,ka);catalog=tuple(es)+(virtual,)
    def lookup(form,table,expected):
        if form==expected:
            g,cases,_=table[form]
            return [dict(surface=form,lemma=virtual.aliases[0],vibhakti=c,vacana='ekavacana',liṅga=g,
                         lexical_class_source='CERT47 bounded pronoun table') for c in cases]
        return nominal_analyses(form)
    ls,lg=_sa_leaf(left,catalog,session,snapshot,lambda w:lookup(w,REL,a),(a,))
    rs,rg=_sa_leaf(right,catalog,session,snapshot,lambda w:lookup(w,COR,b),(b,))
    out=[]
    for x,y in _product(ls,rs):
        x,lr=_abstract(x,virtual.key,ka);y,rr=_abstract(y,virtual.key,ka)
        out.append(dict(op='relative_correlative',variable=dict(variable='$relative',type=ka,gender=ga,number='singular'),
            restriction=x,matrix=y,relative_role=lr,correlative_role=rr,
            pronouns=dict(relative=a,correlative=b,relative_cases=ca,correlative_cases=cb,
                          relative_selected_case=lg['reading']['bindings'][lr]['vibhakti'],
                          correlative_selected_case=rg['reading']['bindings'][rr]['vibhakti']),
            grammatical_evidence=dict(relative=lg,correlative=rg,boundary='synthetic variable lexical marker is not a world entity'),
            reference_force='unresolved_definite_generic_or_contextual',rule=RULE['relative'],
            unresolved=['relative_referent_and_quantificational_force']))
    return out

def _matrix_noun(surface,es):
    alln=nominal_analyses(surface)
    ns=[n for n in alln if n['vibhakti']=='prathamā' and n['vacana']=='ekavacana']
    if len(ns)!=1:raise Block('matrix_subject_morphology_not_unique')
    return _typed_entity(ns[0]['lemma'],'person',es), ns[0]

def _sa_parse(text,es,session,snapshot,depth=0):
    if depth>MAX_DEPTH:raise Block('depth_limit')
    if not text or text.strip()!=text:raise Block('empty_or_padded_operand')
    top=old._top(text)
    def walk(s):return _sa_parse(s,es,session,snapshot,depth+1)
    if text.startswith('(') and text.endswith(')') and top=={0}:return walk(text[1:-1])
    # Paired adverbial operators; when does not imply exact simultaneity.
    for begin,end,op in [('yadi','tarhi','if_then'),('yadā','tadā','when_then'),
                         ('yasmāt','tasmāt','stated_reason'),('yadyapi','tathāpi','concessive_contrast')]:
        if not text.startswith(begin+' '):continue
        hits=[m for m in re.finditer(r',? '+end+r' ',text) if m.start() in top]
        if len(hits)!=1:raise Block('paired_subordinate_delimiter_required')
        m=hits[0]
        a,b=walk(text[len(begin)+1:m.start()]),walk(text[m.end():])
        return [dict(op=op,args=[x,y],argument_order=['subordinate','matrix'],rule=RULE['subordinate'],
                     markers=[begin,end]) for x,y in _product(a,b)]
    # Only the post-content matrix form is admitted; other plausible
    # placements abstain. Explicit double quotes establish direct quotation;
    # otherwise preserve unresolved quote/content force, not automatic English that.
    hits=[m for m in re.finditer(r' iti ',text) if m.start() in top]
    if hits:
        if len(hits)!=1:raise Block('iti_attachment_requires_explicit_grouping')
        h=hits[0];content=text[:h.start()];matrix=text[h.end():]
        m=re.fullmatch(r'([^\s(),;:!?."।“”]+) (na )?(vadati|manyate)',matrix)
        if not m:raise Block('unsupported_iti_matrix')
        actor,neg,verb=m.groups();opts,morph=_matrix_noun(actor,es)
        direct=content.startswith('"') and content.endswith('"') and content.count('"')==2
        if direct:content=content[1:-1]
        elif '"' in content:raise Block('quote_boundary')
        children=walk(content)
        return [dict(op='iti_content',predicate='say' if verb=='vadati' else 'think',
               tense='present',matrix_polarity='negative' if neg else 'positive',
               speaker=e,content=x,subject_morphology=morph,marker='iti',
               quotation_mode='explicit_direct_quote' if direct else 'unspecified',
               embedded_truth='not_asserted_by_report_itself',rule=RULE['iti'],
               unresolved=[] if direct else ['iti_direct_or_content_force']) for e,x in _product(opts,children)]
    commas=[i for i in top if text[i]==',']
    if commas:
        if len(commas)!=1 or not text[commas[0]:].startswith(', '):raise Block('relative_delimiter_required')
        a,b=text[:commas[0]],text[commas[0]+2:]
        return _sa_rel(a,b,es,session,snapshot)
    # Lift the inherited C4 nonfinite analyzer into recursive construction
    # scope. The existing prior/purpose distinction and same actor evidence
    # remain intact; no new classical derivation is claimed.
    if set(text.split()) & {'paṭhitvā','paṭhitum','ādāya','likhitvā','lekhitum'}:
        r=analyze_c4(text,es,session=session,snapshot=snapshot)
        if r['status'] not in ('represented','needs_confirmation') or not r['candidates']:
            raise Block('unresolved_nonfinite:'+str(r.get('reason') or r['status']))
        if len(r['candidates'])>MAX_CANDIDATES:raise Block('candidate_limit_no_truncation')
        if any(c['meaning'].get('speech_act')!='assert' or not c['meaning'].get('event_relation') for c in r['candidates']):
            raise Block('nonfinite_assertional_profile_required')
        return [dict(op='sanskrit_nonfinite',meaning=c['meaning'],grammatical_evidence=r.get('grammar'),
                     rule=RULE['sa_nonfinite']) for c in r['candidates']]
    return _sa_leaf(text,es,session,snapshot)[0]

NAME=old.NAME
FINITE=r'(?:reads|reviews|drafts|updates|owns|reviewed|drafted|updated|owned)'
BASE=r'(?:read|review|draft|update|own)'
def _en_restrictive(t,es,session,snapshot):
    # Restrictive NP is a description, not a catalog-filter truth test.
    # Both finite predicate positions are explicit, no arbitrary attachment.
    m=re.fullmatch(rf'[Tt]he person who ({FINITE} the {NAME}) ({FINITE} the {NAME})',t)
    if m:
        kind='person';a,b=m.groups()
        a='SCL47Relative '+a;b='SCL47Relative '+b
    else:
        m=re.fullmatch(rf'[Tt]he document (?:that|which) ({NAME}) ({FINITE}) (is (?:available|confidential)|is in the {NAME}|is read by {NAME})',t)
        if not m:return None
        kind='document';actor,v,rest=m.groups()
        a=f'{actor} {v} the SCL47Relative';b='The SCL47Relative '+rest
    virtual=_virtual(es,kind);catalog=tuple(es)+(virtual,)
    # Prevent source names from spelling the synthetic marker.
    if re.search(r'\bSCL47Relative\b',t,re.I):raise Block('reserved_binder_literal')
    ls=old._leaf(a,catalog,session,snapshot);rs=old._leaf(b,catalog,session,snapshot)
    out=[]
    for x,y in _product(ls,rs):
        x,lr=_abstract(x,virtual.key,kind);y,rr=_abstract(y,virtual.key,kind)
        # Exact definite description, no unique-satisfaction claim.
        out.append(dict(op='restrictive_relative',variable=dict(variable='$relative',type=kind),
            restriction=x,matrix=y,relative_role=lr,matrix_role=rr,synthetic_binder_inputs=[a,b],
            reference_force='definite_description',rule=RULE['restrictive'],
            unresolved=['definite_description_referent_and_unique_satisfaction']))
    return out

def _en_control(t,es,session,snapshot):
    m=re.fullmatch(rf'({NAME}) (asks|asked|wants|wanted) ({NAME}) to ({BASE}) the ({NAME})',t)
    if not m:return None
    actor,v,controlled,verb,obj=m.groups()
    # Lexical object-control profile; no general infinitival controller inference.
    # Use exact controlled base verb with explicit singular realization.
    synthetic=f'{controlled} {verb}s the {obj}'
    children=old._leaf(synthetic,es,session,snapshot)
    opts=_typed_entity(actor,'person',es)
    out=[]
    for e,c in _product(opts,children):
        target=c['meaning']['roles']['karta']
        # Do not carry synthetic present/statement as actual temporal or
        # assertive force. Keep core predicate and roles only.
        embedded=dict(predicate=c['meaning']['predicate'],predicate_kind=c['meaning']['predicate_kind'],
                      roles=c['meaning']['roles'],form='nonfinite',tense='not_expressed',speech_act='not_asserted')
        out.append(dict(op='object_control',predicate='ask' if v in ('asks','asked') else 'want',
              tense='past' if v in ('asked','wanted') else 'present',actor=e,controller=target,
              controlled=embedded,synthetic_binder_input=synthetic,
              embedded_truth='not_asserted',rule=RULE['nonfinite']))
    return out

def _en_discourse(source,es,session,snapshot,bindings):
    # One explicit ellipsis form with positive present finite antecedent.
    m=re.fullmatch(rf'({NAME}) ({FINITE}) the ({NAME}) (and) ({NAME}) does too\.',source)
    if not m:
        m=re.fullmatch(rf'({NAME}) ({FINITE}) the ({NAME})\.( )({NAME}) does too\.',source)
    if m:
        a,v,obj,link,b=m.groups()
        if v not in ('reads','reviews','drafts','updates','owns'):raise Block('ellipsis_tense_mismatch')
        if bindings:raise Block('unexpected_reference_bindings')
        ls=old._leaf(f'{a} {v} the {obj}',es,session,snapshot)
        targets=_typed_entity(b,'person',es)
        out=[]
        for x,y in _product(ls,targets):
            meaning=dict(x['meaning'],grammatical_tam=dict(language='english',tense='present',voice='active',mood='indicative',force='statement'))
            x=dict(x,meaning=meaning)
            inherited=dict(meaning,roles=dict(meaning['roles'],karta=y))
            out.append(dict(op='explicit_predicate_ellipsis',antecedent=x,continuation=dict(op='clause',meaning=inherited),
                 inherited_slots=['predicate','karman','positive_present_tam'],link='coordination' if link=='and' else 'discourse',
                 rule=RULE['ellipsis']))
        return out
    # Pronouns never selected by catalog size or gender stereotypes. Only a
    # caller-supplied binding anchored to source character offsets is admitted.
    m=re.fullmatch(rf'({NAME}) ({FINITE}) the ({NAME})\. (He|She|They) ({FINITE}) it\.',source)
    if not m:return None
    actor,v,obj,p,verb=m.groups()
    if p=='They':raise Block('plural_or_singular_they_not_in_profile')
    if not isinstance(bindings,dict):raise Block('explicit_coreference_bindings_required')
    offsets=[str(m.start(4)),str(m.end()-3)]
    if set(bindings)!=set(offsets):raise Block('explicit_coreference_bindings_required')
    for val in bindings.values():
        if not isinstance(val,dict) or set(val)!={'entity_id','evidence'} or not all(label_safe(x) for x in val.values()):
            raise Block('invalid_reference_evidence')
    first=old._leaf(f'{actor} {v} the {obj}',es,session,snapshot)
    second=old._leaf(f'{actor} {verb} the {obj}',es,session,snapshot)
    out=[]
    for x,y in _product(first,second):
        a=x['meaning']['roles'];b=y['meaning']['roles']
        if all(a[k]==b[k] and a[k].get('id')==bindings[o]['entity_id'] for k,o in zip(('karta','karman'),offsets)):
            out.append(dict(op='explicit_discourse_coreference',antecedent=x,continuation=y,
                  supplied_bindings=deepcopy(bindings),synthetic_binder_input=f'{actor} {verb} the {obj}',
                  binding_basis='caller_supplied_not_independently_verified',rule=RULE['coreference']))
    if not out:raise Block('binding_not_consistent_with_antecedent')
    return out

def _en_parse(t,es,session,snapshot,depth=0):
    if depth>MAX_DEPTH:raise Block('depth_limit')
    top=old._top(t)
    if t.startswith('(') and t.endswith(')') and top=={0}:return _en_parse(t[1:-1],es,session,snapshot,depth+1)
    def walk(s):return _en_parse(s,es,session,snapshot,depth+1)
    hits=[h for h in re.finditer(r' (and|or) ',t,re.I) if h.start() in top]
    if hits:
        if len(hits)!=1:raise Block('coordination_requires_grouping')
        h=hits[0];a,b=t[:h.start()],t[h.end():]
        if not (a.startswith('(') and a.endswith(')') and b.startswith('(') and b.endswith(')')):
            raise Block('coordination_attachment_requires_grouping')
        ac,bc=walk(a),walk(b)
        ops=['and'] if h[1].lower()=='and' else ['or_inclusive','or_exclusive']
        if len(ac)*len(bc)*len(ops)>MAX_CANDIDATES:raise Block('candidate_limit_no_truncation')
        return [dict(op=o,args=[x,y],rule=old.RULES['scope']) for o in ops for x,y in _product(ac,bc)]
    sub=re.match(r'(If|Before|After|Because|Although) ',t,re.I)
    if sub:
        commas=[i for i in top if t[i]==',']
        if len(commas)!=1 or not t[commas[0]:].startswith(', '):raise Block('subordinate_delimiter')
        i=commas[0];a=t[sub.end():i];b=t[i+2:];key=sub[1].lower()
        if key=='if':
            if not b.lower().startswith('then '):raise Block('explicit_then_required')
            b=b[5:]
        op=dict(before='matrix_before_subordinate',after='matrix_after_subordinate',
                because='stated_reason',although='concessive_contrast').get(key,'if_then')
        return [dict(op=op,args=[x,y],argument_order=['subordinate','matrix'],rule=old.RULES['subordinate'])
                for x,y in _product(walk(a),walk(b))]
    # Allow existing explicit complement nesting to contain new operators.
    m=re.fullmatch(rf'({NAME}) (says|said|believes|believed|reports|reported) that (.+)',t,re.I)
    if m:
        a,v,s=m.groups()
        if any(t[i]==',' for i in top) or any(h.start() in top for h in re.finditer(r' (and|or) ',t,re.I)):
            raise Block('complement_attachment_requires_grouping')
        opts=_typed_entity(a,'person',es);children=_en_parse(s,es,session,snapshot,depth+1)
        vv=v.lower();pred=dict(says='say',said='say',believes='believe',believed='believe',reports='report',reported='report')[vv]
        return [dict(op='propositional_attitude',args=[dict(op='speaker',entity=e),x],
                    predicate=pred,tense='past' if vv in ('said','believed','reported') else 'present',
                    embedded_truth='not_asserted_by_report_itself',rule=old.RULES['complement']) for e,x in _product(opts,children)]
    r=_en_restrictive(t,es,session,snapshot)
    if r is not None:return r
    r=_en_control(t,es,session,snapshot)
    if r is not None:return r
    # C1's historical simple-present frame omits TAM. Add explicit surface
    # qualification only for the exact singular finite form, never assume it
    # for a generic inherited candidate.
    if re.fullmatch(rf'{NAME} (?:reads|reviews|drafts|updates|owns) the {NAME}',t):
        cs=old._leaf(t,es,session,snapshot)
        return [dict(c,meaning=dict(c['meaning'],grammatical_tam=dict(language='english',tense='present',
                   voice='active',mood='indicative',force='statement'))) for c in cs]
    trees=old._parse(t,es,session,snapshot,depth)
    return [dict(x,inherited_rules=sorted(old._rules(x))) for x in trees]

def _walk_values(value):
    if isinstance(value,dict):
        yield value
        for x in value.values():yield from _walk_values(x)
    elif isinstance(value,list):
        for x in value:yield from _walk_values(x)

def analyze_constructions_v2(source,*,language,session,snapshot,entities=(),reference_bindings=None):
    base=dict(schema=SCHEMA,source=source,language=language,candidates=[],wire=None,
              authorized=False,executed=False,execution_eligible=False)
    if not isinstance(source,str) or not label_safe(session) or not label_safe(snapshot):
        raise ValueError('invalid input or binding')
    try:
        es=_snapshot_entities(entities)
        if not 1<=len(source)<=MAX_SOURCE or source!=source.strip():raise Block('source_limit_or_boundary')
        if reference_bindings is not None and not isinstance(reference_bindings,dict):raise Block('invalid_bindings')
        reference_bindings=deepcopy(reference_bindings)
        if language=='sanskrit':
            if reference_bindings:raise Block('unexpected_reference_bindings')
            if unicodedata.normalize('NFC',source)!=source or source[-1] not in '.।' or any(x in source[:-1] for x in '.।'):
                raise Block('one_NFC_IAST_sentence_required')
            trees=_sa_parse(source[:-1],es,session,snapshot)
        elif language=='english':
            if not source.isascii() or not source.endswith('.'):raise Block('bounded_english_statement_required')
            trees=_en_discourse(source,es,session,snapshot,reference_bindings)
            if trees is None:
                if reference_bindings or '.' in source[:-1]:raise Block('unsupported_discourse_or_bindings')
                trees=_en_parse(source[:-1],es,session,snapshot)
        else:raise Block('unsupported_language')
        if len(trees)>MAX_CANDIDATES or not trees:raise Block('candidate_limit_or_empty')
        if all(t['op']=='clause' for t in trees):raise Block('use_existing_leaf_profile')
        cs={fingerprint(t):t for t in trees}
        unresolved=sorted({flag for t in cs.values() for n in _walk_values(t) for flag in n.get('unresolved',[])})
        rules=sorted({n['rule'] for t in cs.values() for n in _walk_values(t) if 'rule' in n and isinstance(n['rule'],str)} |
                     {rule for t in cs.values() for n in _walk_values(t) for rule in n.get('inherited_rules',[])})
        binding=fingerprint([SCHEMA,source,language,session,snapshot,[asdict(e) for e in sorted(es,key=lambda e:e.key)],reference_bindings])
        candidates=[dict(id=k,meaning=cs[k]) for k in sorted(cs)]
        result=dict(base,binding=binding,candidates=candidates,rules=rules,unresolved=unresolved,reason=None,
             status='bounded_review_ready' if len(cs)==1 and not unresolved else 'needs_clarification',
             source_tokens=[dict(start=m.start(),end=m.end(),text=m.group()) for m in re.finditer(r'\s+|[^\s]+',source)])
        if result['status']=='needs_clarification':
            result['question']=dict(kind='resolve_construction',unresolved=unresolved,options=[c['id'] for c in candidates],
                                 id=fingerprint([binding,candidates,unresolved]))
        return result
    except (Block,old.Block,ValueError,TypeError,RecursionError,OverflowError,KeyError) as exc:
        return dict(base,status='needs_clarification',reason=str(exc),question=dict(kind='clarify_or_restate'))

def compile_constructions_v2(source,**ctx):
    r=analyze_constructions_v2(source,**ctx)
    if r['status']!='bounded_review_ready':return r
    wire=PREFIX+old._canonical(dict(schema=SCHEMA,source=source,binding=r['binding'],candidate=r['candidates'][0],
                                  rules=sorted(set(r['rules']+[RULE['replay']])),purpose='semantic_review_only'))
    if len(wire)>262144:return dict(r,status='needs_clarification',reason='wire_limit')
    return dict(r,status='compiled_bounded_review',wire=wire)

def verify_constructions_v2(wire,source,**ctx):
    if not isinstance(wire,str) or len(wire)>262144:return None
    try:
        r=compile_constructions_v2(source,**ctx)
        return r if r['wire']==wire else None
    except (ValueError,TypeError,RecursionError,OverflowError):return None

def _projection(t):
    """Explicit lossy common fragment: no full semantic equivalence claim."""
    op=t['op']
    if op=='clause':
        m=t['meaning'];tam=m.get('grammatical_tam',{})
        if m.get('quantifiers') or m.get('guard') is not None or m.get('time') is not None:
            raise Block('outside_common_fragment')
        if tam.get('tense')!='present' or tam.get('voice')!='active' or tam.get('mood')!='indicative':
            raise Block('outside_present_active_indicative_fragment')
        if m.get('speech_act')!='assert' or m.get('modality')!='actual':raise Block('outside_assertional_fragment')
        if any('id' not in v for v in m['roles'].values()):raise Block('unresolved_role')
        return dict(op='clause',predicate=m['predicate'],roles=m['roles'],polarity=m['polarity'],
                    tense='present',voice='active',mood='indicative')
    if op=='iti_content' and t['predicate']=='say' and t['matrix_polarity']=='positive' and t['tense']=='present':
        return dict(op='reported_content',speaker=t['speaker'],content=_projection(t['content']))
    if op=='propositional_attitude' and t['predicate']=='say' and t['tense']=='present':
        return dict(op='reported_content',speaker=t['args'][0]['entity'],content=_projection(t['args'][1]))
    if op in ('if_then','stated_reason','concessive_contrast'):
        return dict(op=op,args=[_projection(x) for x in t['args']])
    raise Block('outside_common_fragment')

def compare_constructions(english,sanskrit,*,session,snapshot,entities=()):
    """Compare singleton projections from independently analyzed sources.

    Even equality means only the declared projection agrees; quotation mode,
    Sanskrit morphology, aspect, and discourse implications are not equated.
    """
    es=tuple(entities)
    en=analyze_constructions_v2(english,language='english',session=session,snapshot=snapshot,entities=es)
    sa=analyze_constructions_v2(sanskrit,language='sanskrit',session=session,snapshot=snapshot,entities=es)
    base=dict(english=en,sanskrit=sa,semantic_equivalence=False,authorized=False,rule=RULE['compare'],
              omitted_distinctions=['quotation_vs_report_force','language_specific_morphology','aspect_and_discourse_implications'])
    if len(en['candidates'])!=1 or len(sa['candidates'])!=1:
        return dict(base,status='comparison_abstained')
    if set(en.get('unresolved',[])) or set(sa.get('unresolved',[]))-{'iti_direct_or_content_force'}:
        return dict(base,status='comparison_abstained')
    try:
        a=_projection(en['candidates'][0]['meaning']);b=_projection(sa['candidates'][0]['meaning'])
        return dict(base,status='same_declared_projection' if a==b else 'different_declared_projection',english_projection=a,sanskrit_projection=b)
    except (Block,KeyError,TypeError):return dict(base,status='comparison_abstained')
