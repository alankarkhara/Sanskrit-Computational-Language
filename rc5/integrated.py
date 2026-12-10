"""RC5 E4.44: bounded English/native review, signed clarification and handoff.
No execution authority. Inherited profiles remain byte-for-byte unchanged.
English lowering preserves original RC4 paragraph alternatives and schedules;
P5.21 derives and verifies the typed grammatical graph for each alternative.
"""
from copy import deepcopy
from datetime import date
import re
from zoneinfo import ZoneInfo
import zoneinfo
from importlib.metadata import version as package_version
from core080.english_prose_rc4 import translate, verify_translation
from core080.paragraph_guards_rc4 import normalize_guard
from core080.grounded089 import sign, signature_ok
from grammar.nominal_productive_rc4 import generate_nominal
from rc5.e440_review import review as native_review
from rc5.e441_dialogue import features as native_features
from rc5.e436_semantics import canonical, digest, instant
from rc5.e445_clarification import clarify
from rc5.e46_certificate import digest as event_digest

PROFILE='RC5-E4.44'
MAX_CANDIDATES=256
ID=r'[A-Za-z_][A-Za-z0-9_]{0,31}'
ISO=r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})'
# SCL computational vocabulary declarations, not attestation of classical senses.
# Distinct predicates deliberately preserve access sharing vs transfer of custody.
EXTRA_VERBS=[dict(root=root,predicate=pred,stems={'active':{'present':stem}},roles={'kartā':'prathamā','karma':'dvitīyā','sampradāna':'caturthī'},nonfinite={}) for root,pred,stem in [('vibhaj','share','vibhaja'),('hastāntar','transfer','hastāntaraya')]]
VERBS={'observe':('read','paṭhati'),'share':('share','vibhajati'),'transfer':('transfer','hastāntarayati')}
ROLES={'actor':'prathamā','object':'dvitīyā','recipient':'caturthī'}

class Boundary(ValueError):
    pass

def _require(test,reason):
    if not test: raise Boundary(reason)

def _calendar_environment():
    # Do not silently take the host's older zone rules in the new gateway.
    _require(package_version('tzdata')=='2026.6' and not zoneinfo.TZPATH,'calendar review requires tzdata==2026.6 and PYTHONTZPATH set to the empty string')

def _normalise(source):
    # Entire recognized phrases only. Original bytes remain bound in the report.
    out=source; trace=[]
    rules=[('must',rf'(?P<a>\b{ID}) must (?=(?:read|share|transfer|send)\b)',r'have \g<a> '),
           ('address',rf'(^|(?<=\. ))({ID}), (?=(?:read|share|transfer|send)\b)',r'\1Have \2 '),
           ('success',rf'Once that share succeeds, have ({ID}) (read [^.]+? at {ISO})(?=\.|$)',r'Then have \1 \2 after the share succeeds')]
    for name,p,repl in rules:
        new=re.sub(p,repl,out,flags=re.I)
        if new!=out: trace.append(dict(rule=name,before=out,after=new));out=new
    return out,trace

def _question(code,message,source,trace=()):
    return dict(state='clarify_source',code=code,message=message,source=source,normalizations=list(trace),candidates={})

def _english(source,ctx):
    normalized,trace=_normalise(source)
    # Status questions are non-directives, not requests to perform the queried event.
    m=re.fullmatch(rf'Did ({ID}) read ({ID}) at ({ISO})\?',source.strip(),re.I)
    intent='directive'; special=None
    if m:
        a,o,t=m.groups();intent='status_query'
        special=dict(actor=a,object=o,at=t,expected_effect='observe',verb='read',id='step1')
    # Date-only scheduling and deadlines preserve the actual precision. No fake time.
    m2=re.fullmatch(rf'Have ({ID}) read ({ID}) (on|by) (\d{{4}}-\d{{2}}-\d{{2}})\.',normalized.strip(),re.I)
    if m2:
        a,o,relation,v=m2.groups();date.fromisoformat(v)
        if ctx.get('calendar_zone') is not None:_calendar_environment()
        special=dict(actor=a,object=o,expected_effect='observe',verb='read',id='step1',at={'precision':'date','value':v,'zone':ctx.get('calendar_zone')})
        scopes=[]
        if relation.lower()=='by':
            special['at']=None
            scopes=[dict(id='deadline1',targets=['step1'],set={'deadline':dict(precision='date',value=v,zone=ctx.get('calendar_zone'),scope=['step1'])})]
        if not ctx.get('calendar_zone'):
            # Keep candidate meanings and request a missing zone as a separate issue.
            issue=dict(code='calendar_zone_required',message='Which calendar time zone governs this date?')
        else: issue=None
        return dict(state='review_translation',source=source,normalized_source=normalized,normalizations=trace,intent=intent,issue=issue,candidates={'reading1':dict(paragraph=dict(schema='scl.paragraph/1',task='english_workflow',steps=[special],scopes=scopes),steps=[],scope_witnesses=[])})
    if special:
        return dict(state='review_translation',source=source,normalized_source=normalized,normalizations=trace,intent=intent,candidates={'reading1':dict(paragraph=dict(schema='scl.paragraph/1',task='english_workflow',steps=[special],scopes=[]),steps=[],scope_witnesses=[])})
    if re.search(r'\bsoon\s*[.!?]?$',source,re.I):return _question('vague_time','What date and time, or explicit scheduling window, is intended?',source,trace)
    if re.search(r'\bat \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\s*[.!?]?$',source,re.I):return _question('time_zone','Which UTC offset or calendar time zone governs the local timestamp?',source,trace)
    r=translate(normalized,addressee=ctx.get('addressee'))
    _require(verify_translation(r),'inherited translation replay failed')
    return dict(r,original_source=source,normalized_source=normalized,normalizations=trace,intent=intent)

def _guard(raw):
    def leaf(v):
        _require(type(v) is dict and set(v)=={'fact','is'} and type(v['is']) is bool,'unsupported guard leaf')
        f={'fact':v['fact']};return f if v['is'] else {'not':f}
    return normalize_guard(raw,leaf)

def _matches(ctx,name,kind):
    _require(type(name) is str,'non-single symbolic participant requires clarification')
    rows=[e for e in ctx['entities'] if e['kind']==kind and (e['name'].casefold()==name.casefold() or e['id']==name)]
    _require(bool(rows),'unregistered participant: '+name)
    lemmas={e['lemma'] for e in rows}
    _require(len(lemmas)==1,'multiple lexical declarations for one name: '+name)
    return next(iter(lemmas)),{(e['id'],e['version']) for e in rows}

def _combine(gs):return gs[0] if len(gs)==1 else {'all':gs} if gs else None

def _lower(candidate,ctx,intent,source):
    p=candidate['paragraph']; steps=p['steps']; declarations=deepcopy(ctx['lexicon']); declared={v['predicate']:v for v in declarations['verbs']}
    for v in EXTRA_VERBS:
        if v['predicate'] in declared:_require(declared[v['predicate']]==v,'conflicting bridge predicate declaration')
        else:declarations['verbs'].append(deepcopy(v))
    predicates=deepcopy(ctx.get('predicates',{}));meta={};deadlines={};lines=[];bindings={};expected={};times={};force={};exclusive=set();scopes={}
    # Do not erase mandatory force during the narrowly supported English
    # normalization. Only attach it when original sentence-to-step mapping
    # is explicit; otherwise request a revised construction.
    mandatory=set()
    if re.search(r'\bmust\b',source,re.I):
        original_sentences=re.split(r'\.\s+',source.strip().rstrip('.'))
        _require(len(original_sentences)==len(steps),'mandatory force scope not mapped')
        mandatory={steps[i]['id'] for i,s in enumerate(original_sentences) if re.search(r'\bmust\b',s,re.I)}
    for scope in p['scopes']:
        _require(set(scope)=={'id','set','targets'} and type(scope['targets']) is list and set(scope['set'])<={'guard','deadline'},'unsupported scope structure')
        for label in scope['targets']:
            scopes.setdefault(label,[]).append(scope)
    for step in steps:
        label=step['id']; _require(set(step)<={'id','actor','object','recipient','at','verb','expected_effect','after','needs'},'unmapped step fields')
        _require(step['expected_effect'] in VERBS,'unmapped operation')
        pred,verb=VERBS[step['expected_effect']]; _require(step['verb']==pred,'operation/effect conflict')
        roles=['actor','object']+(['recipient'] if 'recipient' in step else [])
        _require(roles==(['actor','object'] if pred=='read' else ['actor','object','recipient']),'operation role mismatch')
        if pred in predicates:_require(set(predicates[pred])==set(roles),'predicate role conflict')
        predicates[pred]=roles
        bound={};names=[];links={}
        for role in roles:
            v=step.get(role)
            if isinstance(v,dict) and role=='object' and set(v)=={'same_as'}:
                prior=v['same_as'];_require(prior in bindings,'forward object reference');lemma,allowed=bindings[prior]['object'];links[role]=prior+'.object'
            else:
                lemma,allowed=_matches(ctx,v,'object' if role=='object' else 'person')
            bound[role]=(lemma,allowed);names.append(generate_nominal(lemma,ROLES[role],'ekavacana',declarations['nouns'])['surface'])
        for w in next((x['witnesses'] for x in candidate.get('steps',[]) if x['step']==label),[]):
            if w.get('rule_id')=='SCL-EN-ACTOR-CARRY':
                prior=w['inherited_from'];_require(prior in bindings,'forward actor reference');links['actor']=prior+'.actor'
        bindings[label]=bound;expected[label]={k:v[1] for k,v in bound.items()};gs=[];ds=[]
        for scope in scopes.get(label,[]):
            if 'guard' in scope['set']:gs.append(_guard(scope['set']['guard']))
            if 'deadline' in scope['set']:
                name=scope['id'];v=scope['set']['deadline'];ds.append(name)
                if isinstance(v,dict):decl=deepcopy(v)
                else:
                    # RC4 before is exclusive; P5.21 checks inclusive bounds;
                    # wrapper below preserves the stricter original semantics.
                    instant(v);decl=dict(precision='instant',value=v,zone=None,scope=scope['targets']);exclusive.add(name)
                _require(set(decl['scope'])==set(scope['targets']),'deadline scope mismatch');deadlines[name]=decl
        _require(len(ds)<=1,'multiple deadlines on one event outside bridge domain')
        for prior in step.get('needs',[]):_require(prior in bindings and prior!=label,'completion dependency');gs.append({'completed':prior})
        md={}
        if links:md['links']=links
        if ds:md['deadline']=ds[0]
        g=_combine(gs)
        if g:md['guard']=g
        if md:meta[label]=md
        lines.append(f'{label}: '+ ' '.join(names+[verb])+'.')
        times[label]=dict(at=deepcopy(step.get('at')),after=deepcopy(step.get('after',[])),needs=deepcopy(step.get('needs',[])))
        force[label]='mandatory' if label in mandatory else 'directive' if intent=='directive' else None
    _require(set(scopes)<=set(bindings),'unknown scope target')
    x=dict(source='\n'.join(lines),entities=deepcopy(ctx['entities']),predicates=predicates,lexicon=declarations,metadata=meta,deadlines=deadlines,facts=deepcopy(ctx.get('facts',{})),receipts={},member_facts=deepcopy(ctx.get('member_facts',{})),now=ctx.get('now'))
    r=native_review(x)
    _require(r['status'] in ('single','ambiguous') and r['candidates'],'native grammatical derivation unavailable: '+str(r.get('reason')))
    out=[]
    for c in r['candidates']:
        # Lexical homonyms may introduce graph candidates. Keep exactly those
        # compatible with explicit English identity constraints. Do not select a version.
        if any(set(e['roles'])!=set(expected[e['label']]) or any(len(v)!=1 or tuple(v[0]) not in expected[e['label']][k] for k,v in e['roles'].items()) for e in c['events']):continue
        events=deepcopy(c['events']); semantic=[]
        # Native event digests do not include the English scheduled time or
        # force. Never reuse a native-only receipt for an English event.
        # The authenticated controller may provide receipts keyed by the exact
        # English graph, source, intent, and event label. The binding includes
        # every version, predecessor, scope, and timestamp in the paragraph.
        keys={e['label']:digest(dict(profile=PROFILE,source=source,intent=intent,paragraph=p,events=events,label=e['label'])) for e in events}
        receipt_map=ctx.get('receipts',{})
        _require(type(receipt_map) is dict,'receipt map')
        mapped={event_digest(e):receipt_map[keys[e['label']]] for e in events if keys[e['label']] in receipt_map}
        if mapped:
            checked=native_review(dict(x,receipts=mapped))
            match=[z for z in checked['candidates'] if z['events']==events]
            _require(len(match)==1,'receipt replay graph mismatch');reviews=deepcopy(match[0]['reviews'])
        else:reviews=deepcopy(c['reviews'])
        for e,rr in zip(events,reviews):
            lab=e['label']; tm=times[lab]; blockers=list(rr['blockers']); t=tm['at']; precision='unspecified'
            if isinstance(t,str):
                try: instant(t);precision='timestamp'
                except ValueError:
                    _require(re.fullmatch(ISO,t) is None,'invalid literal timestamp');precision='structured';blockers.append('schedule_resolution_required')
            elif isinstance(t,dict) and t.get('precision')=='date':
                precision='date_only'
                if t.get('zone') is None:blockers.append('calendar_zone_unknown')
                else:ZoneInfo(t['zone'])
            elif t is not None:precision='structured';blockers.append('schedule_resolution_required')
            if e['deadline_name'] in exclusive:
                cutoff=instant(e['deadline']['value']); now=ctx.get('now')
                if now is not None and instant(now)>=cutoff:blockers.append('exclusive_deadline_expired')
                if precision=='timestamp' and instant(t)>=cutoff:blockers.append('scheduled_time_conflicts_with_deadline')
            if intent=='status_query':
                # Query completion requires receipt, not execution permission.
                # Receipt is bound to exact queried event digest; never fabricate it.
                rr['query_completion']=receipt_map.get(keys[lab],{}).get('completed')
                rr['disposition']='status_known' if rr['query_completion'] is not None else 'status_unknown'
            elif blockers and rr['disposition']!='denied':rr['disposition']='hold'
            # A semantic review is not a scheduling/execution permit. Explicit
            # chronological contradictions still block a planned directive.
            if intent=='directive' and precision=='timestamp':
                current=instant(t)
                if ctx.get('now') is not None and current<instant(ctx['now']):blockers.append('scheduled_time_in_past')
                for prev in set(tm['after']+tm['needs']):
                    _require(prev in times,'unknown scheduled predecessor')
                    other=times[prev]['at']
                    if isinstance(other,str):
                        try:
                            if instant(other)>=current:blockers.append('scheduled_order_conflict')
                        except ValueError:blockers.append('schedule_resolution_required')
                    else:blockers.append('schedule_resolution_required')
                if blockers and rr['disposition']!='denied':rr['disposition']='hold'
            rr['blockers']=sorted(set(blockers));rr['schedule']=tm;rr['precision']=precision;rr['receipt_key']=keys[lab]
            # Preserve semantic guard labels and scope, original schedule, force, and graph roles.
            semantic.append(dict(label=lab,predicate=e['predicate'],roles=e['roles'],intent=intent,directive_force=force[lab],schedule=tm,guard=meta.get(lab,{}).get('guard'),deadline_name=e['deadline_name'],deadline=e['deadline'],deadline_exclusive=e['deadline_name'] in exclusive,scope_bindings=deepcopy(scopes.get(lab,[])),mode=e['mode'],modifiers=e['grammar']['modifiers']))
        out.append(dict(semantic=semantic,native_source=x['source'],native_input_digest=digest(x),native_events=events,reviews=reviews,paragraph=deepcopy(p),source_derivation=r['source_derivation'],authorized=False,executed=False))
    _require(bool(out),'no graph satisfies all explicit English bindings')
    return out

def evaluate(packet):
    """Return complete admitted candidate collection, or explicit boundary.
    Packet: source, language ('english'/'native'), context. No private gold.
    """
    _require(type(packet) is dict and set(packet)=={'source','language','context'},'packet contract')
    source,language,ctx=packet['source'],packet['language'],packet['context']
    _require(type(source) is str and bool(source) and len(source)<=16384,'source budget')
    base=dict(profile=PROFILE,source=source,language=language,authorized=False,executed=False)
    try:
        if language=='native':
            if any(isinstance(d,dict) and d.get('precision')=='date' and d.get('zone') is not None for d in ctx.get('deadlines',{}).values()):_calendar_environment()
            x=dict(deepcopy(ctx),source=source);r=native_review(x);rows=[]
            for c in r['candidates']:
                rows.append(dict(semantic=deepcopy(c['events']),native_source=source,native_input_digest=digest(x),native_events=c['events'],reviews=c['reviews'],source_derivation=r.get('source_derivation'),authorized=False,executed=False))
            return dict(base,status=r['status'],reason=r.get('reason'),candidates=rows,translation=None)
        _require(language=='english','language')
        t=_english(source,ctx)
        if not t['candidates']:
            from rc5.english_native import derive as derive_templates
            extra=derive_templates(source,ctx) if t['state']=='unsupported' else None
            if extra is not None:
                return dict(base,status=extra['status'],reason=extra['reason'],translation=dict(state='native_template',source=source,native_source=extra['native_source'],legacy_boundary=t),candidates=extra['candidates'])
            return dict(base,status=t['state'],reason=t.get('message'),code=t.get('code'),translation=t,candidates=[])
        rows={}
        for c in t['candidates'].values():
            for row in _lower(c,ctx,t['intent'],source):
                k=digest(row['semantic'])
                derivation={v:deepcopy(row[v]) for v in ('native_source','native_events','native_input_digest','source_derivation','paragraph','reviews')}
                if k not in rows:rows[k]=dict(row,derivations=[])
                rows[k]['derivations'].append(derivation)
                _require(len(rows)<=MAX_CANDIDATES,'candidate budget; no partial result')
        return dict(base,status='single' if len(rows)==1 else 'ambiguous',reason=None,issue=t.get('issue'),translation=t,candidates=[rows[k] for k in sorted(rows)])
    except (ValueError,TypeError,KeyError,IndexError,RecursionError,OverflowError) as exc:
        return dict(base,status='unsupported',reason=f'{type(exc).__name__}: {exc}',candidates=[])

def static(packet):
    p=deepcopy(packet)
    for k in ('facts','member_facts','receipts','now'):p['context'].pop(k,None)
    return p

def _fields(row):
    if 'paragraph' not in row:return native_features(row['semantic'])
    f={}
    for e in row['semantic']:
        k=e['label']+'.'
        for field in ('predicate','intent','directive_force','schedule','guard','deadline','deadline_name','deadline_exclusive','scope_bindings','mode','modifiers'):f[k+field]=e[field]
        for role,v in e['roles'].items():f[k+'role.'+role]=v
        for sub in e.get('subordinate_actions',[]):f[k+'subordinate.'+sub['label']]=sub
    return f

def _plan(packet,history):
    r=evaluate(packet); rows={digest(c['semantic']):c for c in r['candidates']}; ids=sorted(rows);fs={k:dict(_fields(v),candidate_id=k) for k,v in rows.items()}
    def q():
        keys=sorted(set.intersection(*(set(fs[k]) for k in ids))-{'candidate_id'}) if ids else []
        plan=clarify([fs[k] for k in ids],keys);mapping={digest(fs[k]):k for k in ids}
        if 'remaining' in plan:plan['remaining']=[mapping[k] for k in plan['remaining']]
        for o in plan.get('options',[]):o['candidates']=[mapping[k] for k in o['candidates']]
        return plan
    for field,a in history:
        v=q();_require(v['status']=='question' and field==v['field'],'question order')
        o=[o for o in v['options'] if o['answer']==a];_require(len(o)==1,'answer outside question');ids=o[0]['candidates']
    v=q();v.update(premise=digest(static(packet)),authorized=False,executed=False)
    if v.get('status')=='question':
        label,_,field=v['field'].partition('.')
        readable={'predicate':'operation','role.actor':'actor','role.object':'object and version','role.recipient':'recipient','scope_bindings':'condition/deadline scope','guard':'condition or successful predecessor','deadline':'deadline','schedule':'schedule or ordering','modifiers':'modifier attachment'}
        v['question_text']=f'For {label}, which {readable.get(field,field)} is intended?'
        v['original_source']=packet['source']
    return v,rows,r

def resume(packet,session,records,anchor,pub):
    _require(type(session) is str and bool(session) and digest(records)==anchor,'confirmation anchor')
    history=[]
    for record in records:
        q,_,_=_plan(packet,history);b=record['body'];a=b['answer']
        expected=dict(session=session,premise=q['premise'],previous=digest(history),question=digest(q),field=q.get('field'),answer=a)
        _require(q['status']=='question' and b==expected and signature_ok(pub,b,record['signature']) and a in [o['answer'] for o in q['options']],'invalid signed confirmation')
        history.append((b['field'],a))
    q,rows,r=_plan(packet,history)
    if q['status']=='unique_candidate':q['candidate']=deepcopy(rows[q['remaining'][0]])
    if not rows:q['source_boundary']={k:r.get(k) for k in ('status','reason','code')}
    if r.get('issue'):q['source_issue']=r['issue']
    return q

def confirm(packet,session,records,anchor,pub,answer,key):
    q=resume(packet,session,records,anchor,pub);_require(q['status']=='question' and answer in [o['answer'] for o in q['options']],'invalid answer')
    history=[(r['body']['field'],r['body']['answer']) for r in records]
    b=dict(session=session,premise=q['premise'],previous=digest(history),question=digest(q),field=q['field'],answer=answer)
    return dict(body=b,signature=sign(key,b))

def _body(packet,session,head,records,anchor,pub):
    _require(type(head) is str and bool(head),'trusted context head required')
    q=resume(packet,session,records,anchor,pub);r=evaluate(packet)
    # Compact replay recipe: source and context digest bound, receiver rederives.
    return dict(profile=PROFILE,session=session,head=head,packet_digest=digest(packet),history_digest=anchor,review_digest=digest(r),dialogue_digest=digest(q),authorized=False,executed=False)

def issue(packet,session,head,records,anchor,pub,key):
    b=_body(packet,session,head,records,anchor,pub)
    return dict(body=b,signature=sign(key,b))

def verify(record,packet,session,head,records,anchor,pub):
    try:return record['body']==_body(packet,session,head,records,anchor,pub) and signature_ok(pub,record['body'],record['signature'])
    except (ValueError,KeyError,TypeError,IndexError):return False

# Source-level clarification is distinct from narrowing an existing candidate set.
# Any corrected text/zone/addressee must be supplied explicitly by a trusted
# controller. A signed amendment records that confirmation; it is not permission.
def _amended(packet,change):
    r=evaluate(packet)
    _require(r['status']=='clarify_source' or r.get('issue'),'no source clarification requested')
    _require(type(change) is dict and len(change)==1,'one source clarification change required')
    p=deepcopy(packet);field,v=next(iter(change.items()))
    if field=='source':
        _require(type(v) is str and bool(v) and v!=p['source'] and len(v)<=16384,'corrected source required');p['source']=v
    elif field=='calendar_zone':
        _require((r.get('issue') or {}).get('code')=='calendar_zone_required' and type(v) is str,'calendar zone question required');ZoneInfo(v);p['context']['calendar_zone']=v
    elif field=='addressee':
        _require(r.get('code')=='addressee' and type(v) is str,'addressee question required');_matches(p['context'],v,'person');p['context']['addressee']=v
    else:raise Boundary('unsupported source amendment field')
    return p

def amend(packet,session,previous,change,key):
    _require(type(session) is str and bool(session),'session');new=_amended(packet,change)
    b=dict(profile=PROFILE,session=session,previous=previous,before=digest(static(packet)),change=deepcopy(change),after=digest(static(new)))
    return dict(body=b,signature=sign(key,b))

def replay_amendments(original,session,records,anchor,pub):
    _require(digest(records)==anchor,'source amendment anchor')
    packet=deepcopy(original);prefix=[]
    for rec in records:
        b=rec['body'];new=_amended(packet,b['change'])
        expected=dict(profile=PROFILE,session=session,previous=digest(prefix),before=digest(static(packet)),change=b['change'],after=digest(static(new)))
        _require(b==expected and signature_ok(pub,b,rec['signature']),'invalid source amendment');prefix.append(rec);packet=new
    return packet

def handoff(original,session,head,amendments,amendment_anchor,confirmations,confirmation_anchor,controller_pub,sender_key):
    """Return a portable source-replay message. Receiver has trusted context,
    expected session/head and controller anchors independently. Source is sent.
    The sender's signature is separate from the controller's clarification key.
    """
    final=replay_amendments(original,session,amendments,amendment_anchor,controller_pub)
    dialogue=resume(final,session,confirmations,confirmation_anchor,controller_pub)
    r=evaluate(final)
    body=dict(profile=PROFILE,session=session,head=head,original_source=original['source'],language=original['language'],original_packet_digest=digest(original),amendments=deepcopy(amendments),amendment_anchor=amendment_anchor,confirmations=deepcopy(confirmations),confirmation_anchor=confirmation_anchor,final_packet_digest=digest(final),review_digest=digest(r),dialogue_digest=digest(dialogue),authorized=False,executed=False)
    _require(type(head) is str and bool(head),'trusted head')
    return canonical(dict(body=body,signature=sign(sender_key,body)))

def receive(wire,context,session,head,amendment_anchor,confirmation_anchor,controller_pub,sender_pub,expected_source_digest=None):
    from rc5.e412_events import strict_json
    _require(type(wire) is str and len(wire)<=2_000_000,'wire size');rec=strict_json(wire)
    _require(type(rec) is dict and set(rec)=={'body','signature'},'wire schema');b=rec['body']
    keys={'profile','session','head','original_source','language','original_packet_digest','amendments','amendment_anchor','confirmations','confirmation_anchor','final_packet_digest','review_digest','dialogue_digest','authorized','executed'}
    _require(type(b) is dict and set(b)==keys and signature_ok(sender_pub,b,rec['signature']),'sender signature/schema')
    _require(b['profile']==PROFILE and b['session']==session and b['head']==head and b['amendment_anchor']==amendment_anchor and b['confirmation_anchor']==confirmation_anchor and b['authorized'] is False and b['executed'] is False,'trusted context or authority mismatch')
    original=dict(source=b['original_source'],language=b['language'],context=deepcopy(context))
    if expected_source_digest is not None:_require(digest(original['source'])==expected_source_digest,'source mismatch')
    _require(digest(original)==b['original_packet_digest'],'context digest mismatch')
    final=replay_amendments(original,session,b['amendments'],amendment_anchor,controller_pub)
    r=evaluate(final);q=resume(final,session,b['confirmations'],confirmation_anchor,controller_pub)
    _require(digest(final)==b['final_packet_digest'] and digest(r)==b['review_digest'] and digest(q)==b['dialogue_digest'],'semantic replay mismatch')
    return dict(profile=PROFILE,packet=final,review=r,dialogue=q,authorized=False,executed=False)
