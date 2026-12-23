"""Alankar Rules v0.1: source-preserving bounded sentence/discourse review.

Separate from Pāṇinian grammar. This adapter composes existing clause analyses;
it neither parses unrestricted language nor certifies world truth or authority.
All alternatives within the declared constructions are retained or the entire
composition is blocked at its resource bound. Offsets are Python code points.
"""
from dataclasses import asdict
from itertools import product
from math import prod
import re
from rc6.review import fingerprint, label_safe
from rc6.clause import Entity
from rc6.clause_c5 import _english_leaf
from rc6.clause_c3 import _snapshot_entities, _N, _TWO, _frame, _lift

SCHEMA = 'scl.rc6.alankar42/1'
MAX_SOURCE = 8192
MAX_SENTENCES = 12
MAX_LEAVES = 5
MAX_CANDIDATES = 512
# Exact, deliberately small controlled surface grammar.
CONNECTOR = re.compile(r' (only if|unless|because|before|after|and|or) ')
SENTENCE = re.compile(r'[^.!?।]+[.!?।]')
MARKERS = {'Also ': 'addition', 'Then ': 'sequence', 'However ': 'contrast',
           'Therefore ': 'stated_consequence', 'Otherwise ': 'otherwise'}
RULE = {
    'source':'AL-SRC-001', 'clause':'AL-CL-001', 'scope':'AL-SEN-001',
    'or':'AL-SEN-002', 'conditional':'AL-SEN-003', 'temporal':'AL-SEN-004',
    'discourse':'AL-PAR-001', 'unlinked':'AL-PAR-002',
    'conflict':'AL-PAR-003', 'bound':'AL-CMP-001', 'clarify':'AL-CMP-002',
    'authority':'AL-WF-001', 'reference':'AL-PAR-004', 'english_aux':'AL-EN-001',
}

def _span(source, start, end):
    return dict(start=start, end=end, text=source[start:end])

def _question(binding, kind, target, question, options=()):
    q=dict(kind=kind,target=target,question=question,options=list(options))
    return dict(q,id=fingerprint([binding,q]))

def _trees(leaves, ops):
    """All binary associations of the exact sequence; no invented precedence."""
    if len(leaves)==1:
        return [leaves[0]]
    out=[]
    for i,op in enumerate(ops):
        variants=('or_inclusive','or_exclusive') if op=='or' else (op,)
        for l,r in product(_trees(leaves[:i+1],ops[:i]),_trees(leaves[i+1:],ops[i+1:])):
            for v in variants:
                out.append(dict(op=v,args=[l,r]))
                if len(out)>MAX_CANDIDATES:
                    raise OverflowError('scope candidate bound')
    return out

def _parse_sentence(source, start, end, language):
    """A full sentence span or failure; connector tokens never enter leaf spans."""
    original=_span(source,start,end)
    raw=original['text']
    # Boundary punctuation is not part of native morphological input.
    if raw[-1] not in ('.','।') and not (language=='english' and raw[-1]=='?'):
        return None
    body=raw[:-1]
    if not body.strip() or body!=body.strip():
        return None
    if language=='sanskrit' or language=='native':
        return dict(span=original,connectors=[],leaves=[_span(source,start,end-1)],
                    trees=[dict(leaf=0)],rules=[RULE['source'],RULE['clause']])
    if not body.isascii():
        return None
    if raw[-1]=='?':
        # Only the closed English auxiliary question adapter can consume this.
        if not re.fullmatch(rf'Does (?P<karta>{_N}) (?P<v>{_TWO}) the (?P<karman>{_N})',body,re.I):
            return None
        return dict(span=original,connectors=[],leaves=[_span(source,start,end-1)],
                    trees=[dict(leaf=0)],rules=[RULE['source'],RULE['clause'],RULE['english_aux']],question=True)
    # Controlled if A, then B. The connector includes the full delimiter.
    if body.startswith('If '):
        m=re.fullmatch(r'If ([^,;]+), then ([^,;]+)',body)
        if not m or any(CONNECTOR.search(x) for x in m.groups()):
            return None
        leaves=[_span(source,start+m.start(i),start+m.end(i)) for i in (1,2)]
        conn=[_span(source,start,start+3),_span(source,start+m.end(1),start+m.start(2))]
        return dict(span=original,connectors=conn,leaves=leaves,
                    trees=[dict(op='if_then',args=[dict(leaf=0),dict(leaf=1)])],
                    rules=[RULE['source'],RULE['clause'],RULE['conditional']])
    if any(x in body for x in ',;:()"'):
        return None
    hits=list(CONNECTOR.finditer(body))
    if len(hits)+1>MAX_LEAVES:
        raise OverflowError('clause bound')
    offsets=[0]+[h.end() for h in hits]
    stops=[h.start() for h in hits]+[len(body)]
    leaves=[_span(source,start+a,start+b) for a,b in zip(offsets,stops)]
    if any(not x['text'] or x['text']!=x['text'].strip() for x in leaves):
        return None
    ops=[h.group(1).replace(' ','_') for h in hits]
    # 'if' outside the recognized construction cannot become a leaf.
    if any(re.search(r'\b(if|then|unless|only if)\b',x['text'],re.I) for x in leaves):
        return None
    rules=[RULE['source'],RULE['clause']]
    if ops:rules.append(RULE['scope'])
    if 'or' in ops:rules.append(RULE['or'])
    if any(o in ('unless','only_if') for o in ops):rules.append(RULE['conditional'])
    if any(o in ('before','after') for o in ops):rules.append(RULE['temporal'])
    return dict(span=original,connectors=[_span(source,start+h.start(),start+h.end()) for h in hits],
                leaves=leaves,trees=_trees([dict(leaf=i) for i in range(len(leaves))],ops),rules=rules)

def _partition(source):
    """Require exact coverage by sentence spans and whitespace; no partial prefix."""
    out=[];cursor=0
    for m in SENTENCE.finditer(source):
        if source[cursor:m.start()].strip():return None
        a=m.start()
        while a<m.end() and source[a].isspace():a+=1
        if a==m.end():return None
        out.append((a,m.end()))
        cursor=m.end()
    if source[cursor:].strip() or not out:return None
    if len(out)>MAX_SENTENCES:raise OverflowError('sentence bound')
    return out

def _english42(source,entities,session,snapshot):
    """Surface-specific English auxiliary support, separate from Pāṇini.
    Only singular named catalog persons and bounded transitive predicates.
    No equivalence claim about English and Sanskrit surface grammar.
    """
    m=re.fullmatch(rf'(?P<karta>{_N}) does not (?P<v>{_TWO}) the (?P<karman>{_N})\.',source,re.I)
    act='assert';polarity='negative'
    if not m:
        m=re.fullmatch(rf'Does (?P<karta>{_N}) (?P<v>{_TWO}) the (?P<karman>{_N})\?',source,re.I)
        act='question';polarity='positive'
    if not m:return _english_leaf(source,entities,session,snapshot)
    f=m.groupdict()
    frame=_frame(f['v'].lower(),dict(karta=f['karta'],karman=f['karman']),polarity,act)
    tam=dict(language='english',tense='present',mood='interrogative' if act=='question' else 'indicative',
             voice='active',force='question' if act=='question' else 'statement',auxiliary='does')
    return _lift(source,frame,tam,entities,session=session,snapshot=snapshot,
                 grammar=dict(rule=RULE['english_aux'],construction='third_person_singular_do_support'))

def _substitute(tree, choices):
    if 'leaf' in tree:return dict(op='clause',index=tree['leaf'],meaning=choices[tree['leaf']]['meaning'])
    return dict(op=tree['op'],args=[_substitute(t,choices) for t in tree['args']])

def _assertion(candidate):
    m=candidate['meaning']
    # Native G4 meanings wrap the G3 structural meaning.
    m=m.get('structural_meaning',m)
    # G3 marks predicate intent via its bounded mood/speech_act profile; never
    # accept a missing speech act as an English assertion.
    return m.get('speech_act')=='assert'

def _conflicts(meanings, links):
    """Flag exact positive/negative assertion pairs for human contextual review.

    Only independent/additive adjacent statements are checked. This is a
    potential conflict, not a logical contradiction or verified truth claim:
    the event times or circumstances may differ.
    """
    result=[]
    for i,link in enumerate(links):
        if link['relation'] not in ('addition','unspecified'):continue
        a,b=meanings[i],meanings[i+1]
        if a.get('op')!='clause' or b.get('op')!='clause':continue
        x,y=a['meaning'],b['meaning']
        if x.get('speech_act')!='assert' or y.get('speech_act')!='assert':continue
        if {x.get('polarity'),y.get('polarity')}!={'positive','negative'}:continue
        if {k:v for k,v in x.items() if k!='polarity'}=={k:v for k,v in y.items() if k!='polarity'}:
            result.append([i,i+1])
    return result

def _analyze(source, *, language, session, snapshot, entities=(), grammar=None,
            catalog=None, encoding='IAST', participants=None, antecedents=None,
            vocabulary=None, relation_premises=None, reference_premises=None, _extension=None):
    """Analyze source against a closed bounded grammar; return review, never plan.

    Native clauses use selected G3/G4 grammar directly. Explicit link premises
    are keyed by zero-based sentence index, supplied only where the raw text has
    no recognized marker. Missing context never becomes a factual commitment.
    """
    if not isinstance(source,str) or not label_safe(session) or not label_safe(snapshot):
        raise ValueError('invalid source/session/snapshot')
    es=_snapshot_entities(entities)
    if relation_premises is None:relation_premises={}
    if not isinstance(relation_premises,dict) or any(type(k)!=str or v not in MARKERS.values() for k,v in relation_premises.items()):
        raise ValueError('invalid explicit relation premises')
    if reference_premises is None:reference_premises={}
    if not isinstance(reference_premises,dict) or any(not isinstance(k,str) or not re.fullmatch(r'\d+:\d+',k) or not isinstance(v,str) for k,v in reference_premises.items()):
        raise ValueError('invalid explicit reference premises')
    used_refs=set()
    # Bind native report fingerprints later as well, so grammar/backend changes
    # invalidate old selection receipts even with the same source and catalog.
    seed=[SCHEMA if _extension is None else _extension.SCHEMA,session,snapshot,source,language,[asdict(e) for e in es],catalog,encoding,participants,antecedents,vocabulary,relation_premises,reference_premises]
    binding=fingerprint(seed)
    base=dict(schema=SCHEMA,source=source,language=language,binding=binding,
              sentences=[],links=[],candidates=[],questions=[],rules=[RULE['authority']],
              authorized=False,executed=False,execution_eligible=False,exhaustive=False)
    def fail(reason,questions=None):
        return dict(base,status='needs_clarification',reason=reason,
                    questions=questions or [_question(binding,'restate','source','Please supply explicit clause boundaries and scope: '+reason)])
    if not source or len(source)>MAX_SOURCE or language not in ('english','sanskrit','native'):
        return fail('outside_source_profile')
    try:parts=_partition(source)
    except OverflowError:return fail('sentence_limit_no_truncation')
    if parts is None:return fail('unparsed_source_suffix_or_boundary')
    if set(relation_premises)-{str(i) for i in range(1,len(parts))}:return fail('unused_relation_premise')
    local=[];links=[];questions=[];reports=[]
    for i,(a,b) in enumerate(parts):
        marker=None
        if language=='english':
            marker=next((m for m in MARKERS if source[a:b].startswith(m)),None)
        if i==0 and marker:return fail('initial_discourse_marker_has_no_antecedent')
        if i:
            explicit=relation_premises.get(str(i))
            if marker and explicit and explicit!=MARKERS[marker]:return fail('conflicting_relation_premise')
            relation=MARKERS[marker] if marker else explicit or 'unspecified'
            links.append(dict(previous=i-1,current=i,relation=relation,
                provenance='surface_marker' if marker else 'explicit_premise' if explicit else 'unresolved',
                marker=_span(source,a,a+len(marker)) if marker else None,
                truth_verified=False,rule=RULE['discourse'] if relation!='unspecified' else RULE['unlinked']))
            if marker:a+=len(marker)
        try:parsed=(_parse_sentence if _extension is None else _extension.parse_sentence)(source,a,b,language)
        except OverflowError:return fail('sentence_scope_limit_no_truncation')
        if parsed is None:return fail('unsupported_sentence_construction')
        candidates=[]
        for j,leaf in enumerate(parsed['leaves']):
            key=f'{i}:{j}'
            if language=='english':
                src=leaf['text']
                pronoun=re.fullmatch(r'(.+ (?:reads|reviews|drafts|updates|owns|(?:will|did|must|may|can) (?:not )?(?:read|review|draft|update|own))) it',src,re.I)
                if key in reference_premises:
                    used_refs.add(key)
                    ref=reference_premises[key]
                    target=next((e for e in es if e.key==ref and e.kind=='document'),None)
                    if not pronoun or target is None:
                        r=dict(status='needs_evidence',reason='invalid_object_reference',candidates=[])
                    else:
                        # A reserved alias exists only in this leaf-local catalog.
                        # The original source is kept and the transformation is explicit.
                        alias='SclRefFortyTwoDocument'
                        if any(alias.casefold() in [a.casefold() for a in e.aliases] for e in es):
                            r=dict(status='needs_evidence',reason='reserved_alias_collision',candidates=[])
                        else:
                            local_es=tuple(Entity(e.key,e.kind,e.aliases+(alias,),e.provenance) if e.key==ref else e for e in es)
                            projected=pronoun.group(1)+' the '+alias+'.'
                            r=_english42(projected,local_es,session,snapshot)
                            leaf['reference']=dict(rule=RULE['reference'],referent=ref,projection=projected,source=src,scope=key)
                elif pronoun:
                    r=dict(status='needs_evidence',reason='object_reference_requires_explicit_identity',candidates=[])
                    leaf['reference_options']=[e.key for e in es if e.kind=='document']
                else:
                    r=(_english42 if _extension is None else _extension.english_leaf)(src+('?' if parsed.get('question') else '.'),es,session,snapshot)
                usable=r['status'] in ('represented','needs_confirmation')
            else:
                if grammar is None or catalog is None:return fail('explicit_native_grammar_and_catalog_required')
                from rc6.g4_ground import analyze as ground
                r=ground(leaf['text'],catalog,session=session,snapshot=snapshot,grammar=grammar,
                         encoding=encoding,participants=participants,antecedents=antecedents,vocabulary=vocabulary)
                usable=r['status'] in ('grounded_single','needs_confirmation') and not r.get('blocked_candidate_ids')
            if (r.get('grammar') or {}).get('rule')==RULE['english_aux'] and RULE['english_aux'] not in parsed['rules']:parsed['rules'].append(RULE['english_aux'])
            if _extension is not None:parsed['rules'].extend(r.get('extension_rules',[]))
            leaf['report']=r
            reports.append(r)
            candidates.append(r.get('candidates',[]) if usable else [])
        parsed['candidates']=[]
        if all(candidates):
            if any(len(t['args'])>0 for t in parsed['trees'] if 'args' in t) and any(not _assertion(c) for cs in candidates for c in cs):
                parsed['reason']='logical_composition_requires_assertions'
            elif len(parsed['trees'])*prod(map(len,candidates))>MAX_CANDIDATES:
                parsed['reason']='sentence_candidate_limit_no_truncation'
            else:
                parsed['candidates']=[_substitute(t,cs) for t in parsed['trees'] for cs in product(*candidates)]
        else:parsed['reason']='blocked_clause'
        local.append(parsed)
    if used_refs!=set(reference_premises):return fail('unused_reference_premise')
    binding=fingerprint([seed,reports,links]);base.update(binding=binding,sentences=local,links=links)
    for i,s in enumerate(local):
        if not s['candidates']:
            for j,l in enumerate(s['leaves']):
                if 'reference_options' in l:
                    questions.append(_question(binding,'object_reference',f'{i}:{j}','Which document does it refer to?',l['reference_options']))
            questions.append(_question(binding,'restate_or_ground',i,'Clarify the unresolved clause, entity or speech act in sentence '+str(i+1)+'.'))
    for link in links:
        if link['relation']=='unspecified':
            questions.append(_question(binding,'discourse_relation',link['current'],
                'How does this sentence relate to the previous sentence?',MARKERS.values()))
        if link['relation']=='otherwise':
            questions.append(_question(binding,'antecedent_scope',link['current'],
                'Which explicit condition or alternative does otherwise refer to?'))
    if questions and any(not s['candidates'] for s in local):return fail('unresolved_clause',questions)
    if prod(len(s['candidates']) for s in local)>MAX_CANDIDATES:
        return fail('paragraph_candidate_limit_no_truncation')
    rows={}
    for ms in product(*(s['candidates'] for s in local)):
        m=dict(sentences=list(ms),relations=links)
        rid=fingerprint(m)
        rows[rid]=dict(id=rid,meaning=m)
        for pair in _conflicts(ms,links):
            q=_question(binding,'possible_conflict',pair,'Do these opposite statements refer to the same time and circumstances?')
            if q not in questions:questions.append(q)
    base['candidates']=[rows[k] for k in sorted(rows)]
    if len(rows)>1:
        questions.append(_question(binding,'choose_interpretation','paragraph',
            'Which complete interpretation did you intend?',sorted(rows)))
    # Native G4 grounding does not by itself determine statement vs request.
    if language!='english':
        questions.append(_question(binding,'speech_act','paragraph','Is each sentence a statement, question, or requested action?'))
    base['rules']=sorted(set(base['rules']+[r for p in local for r in p['rules']]+[l['rule'] for l in links]+([RULE['clarify']] if questions else [])+([RULE['conflict']] if any(q['kind']=='possible_conflict' for q in questions) else [])+[RULE['bound']]))
    return dict(base,status='needs_clarification' if questions else 'bounded_review_ready',questions=questions)

def analyze(source, *, language, session, snapshot, entities=(), grammar=None,
            catalog=None, encoding='IAST', participants=None, antecedents=None,
            vocabulary=None, relation_premises=None, reference_premises=None):
    """CERT42 compatibility entry point; extension hooks are private."""
    return _analyze(source,language=language,session=session,snapshot=snapshot,
        entities=entities,grammar=grammar,catalog=catalog,encoding=encoding,
        participants=participants,antecedents=antecedents,vocabulary=vocabulary,
        relation_premises=relation_premises,reference_premises=reference_premises)

def resume(source, *, receipts=(), trusted_lookup, **kwargs):
    """Select only a complete candidate via host-authenticated, replay-bound receipt.
    All other question categories require new explicit premises/source. Never execute.
    """
    if not callable(trusted_lookup):raise ValueError('trusted lookup required')
    r=analyze(source,**kwargs)
    pending=[];confirmed=[]
    for q in r['questions']:
        if q['kind']!='choose_interpretation':
            pending.append(q);continue
        values=set()
        for token in receipts:
            v=trusted_lookup(token,kwargs['session'],kwargs['snapshot'],r['binding'],q['id'])
            if isinstance(v,str) and v in q['options']:values.add(v)
        if len(values)!=1:pending.append(q);continue
        confirmed.append(next(iter(values)))
    r.update(questions=pending,confirmed_candidate_ids=confirmed)
    if confirmed and not pending:r['status']='confirmed_bounded_interpretation'
    return r

def analyze_document(packet, documents=(), people=(), *, session, snapshot,
                     grammar=None, catalog=None, encoding='IAST',
                     participants=None, antecedents=None, vocabulary=None,
                     relation_premises=None, reference_premises=None):
    """Opt-in four-layer integration; retain the CERT31/RC5 route without mutation.

    A sentence-level interpretation is never a workflow authorization. Context
    not compiled by this new bounded grammar is explicitly returned for clarification.
    """
    from rc6.analyzer31 import analyze as inherited
    from rc6.review import Document
    from rc6.workflow import Person
    if not isinstance(packet,dict) or set(packet)!={'language','source','context'} or not isinstance(packet['context'],dict):
        raise ValueError('invalid packet')
    docs, persons=tuple(documents),tuple(people)
    if not all(isinstance(x,Document) for x in docs) or not all(isinstance(x,Person) for x in persons):
        raise ValueError('invalid host inventory')
    entities=[Entity(x.key,'document',x.aliases,x.provenance) for x in docs]+[Entity(x.key,'person',x.aliases,x.provenance) for x in persons]
    old=inherited(packet,docs,persons,session=session,snapshot=snapshot,
        grammar=grammar,catalog=catalog,encoding=encoding,participants=participants,
        antecedents=antecedents,vocabulary=vocabulary)
    a=analyze(packet['source'],language=packet['language'],entities=entities,
        session=session,snapshot=snapshot,grammar=grammar,catalog=catalog,
        encoding=encoding,participants=participants,antecedents=antecedents,
        vocabulary=vocabulary,relation_premises=relation_premises,reference_premises=reference_premises)
    questions=list(a['questions'])
    if packet['context']:
        questions.append(_question(fingerprint([a['binding'],packet['context']]),
            'uncompiled_context','context','How does the supplied context constrain this paragraph?'))
    return dict(schema='scl.rc6.alankar-document/1',source=packet['source'],
        context=packet['context'],clause=[s['leaves'] for s in a['sentences']],
        sentence=a['sentences'],paragraph=a,workflow=old['workflow'],
        compatibility_report=old,questions=questions,
        status='needs_clarification' if questions else a['status'],
        authorized=False,executed=False,execution_eligible=False,exhaustive=False)
