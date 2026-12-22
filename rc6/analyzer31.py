"""Opt-in four-layer review coordinator; never an unrestricted-language oracle.

Source and evidence survive review. Only host-authenticated receipts can select
a candidate, and no review is an execution permit.
"""
from copy import deepcopy
from dataclasses import asdict
import re
from rc6.review import Document,fingerprint,label_safe
from rc6.workflow import Person, analyze as workflow
from rc6.clause import Entity
from rc6.clause_c5 import analyze_english as clause
from rc5.runtime import analyze_prose
MAX_CHARS=16384
MAX_SPANS=32
SCHEMA='scl.rc6.analyzer31/1'
BOUNDARY=re.compile(r'(?<=[.!?।])\s+|\n[ \t]*\n+')

def _spans(text):
    """Tentative boundaries with exactly reconstructable offsets, no completeness claim."""
    out=[];start=0
    for m in BOUNDARY.finditer(text):
        if len(out)>=MAX_SPANS-1:break
        out.append((start,m.start()));start=m.start()
    out.append((start,len(text)))
    return [dict(start=a,end=b,text=text[a:b]) for a,b in out if a!=b]

def _q(binding,kind,field,text,options=(),step=None):
    q=dict(kind=kind,field=field,text=text,options=list(options),step=step)
    return dict(q,id=fingerprint([binding,q]))

def analyze(packet,documents=(),people=(),*,session,snapshot,grammar=None,catalog=None,encoding='IAST',participants=None,antecedents=None,vocabulary=None):
    if type(packet) is not dict or set(packet)!={'language','source','context'} or not isinstance(packet['source'],str) or not isinstance(packet['context'],dict) or not label_safe(session) or not label_safe(snapshot):
        raise ValueError('invalid source or session contract')
    s=packet['source'];s.encode('utf8')
    documents=tuple(documents);people=tuple(people)
    if not all(isinstance(d,Document) for d in documents) or not all(isinstance(p,Person) for p in people):
        raise ValueError('invalid host inventory records')
    binding=fingerprint([SCHEMA,session,snapshot,packet,[asdict(x) for x in documents],[asdict(x) for x in people],catalog,encoding,participants,antecedents,vocabulary])
    spans=_spans(s)
    base=dict(schema=SCHEMA,source=s,binding=binding,session=session,snapshot=snapshot,authorized=False,executed=False,execution_eligible=False,unrestricted_semantics_certified=False,
              clause=dict(scope='not_analyzed'),sentence=dict(scope='tentative_boundaries',spans=spans),paragraph=dict(scope='not_analyzed'),workflow=dict(scope='not_analyzed'),questions=[])
    def fallback(reason):
        return dict(base,status='needs_restatement',reason=reason,questions=[_q(binding,'restate','source','Please restate the request, including the intended action, entities, conditions and scope.')])
    if not s or len(s)>MAX_CHARS:return fallback('empty_or_analysis_limit')
    if packet['language']=='english':
        try:baseline=analyze_prose(deepcopy(packet))
        except (ValueError,TypeError,KeyError,IndexError,RecursionError):baseline=dict(mode='unavailable',execution_eligible=False)
        base['compatibility_report']=baseline
        es=[Entity(x.key,'document',x.aliases,x.provenance) for x in documents]+[Entity(x.key,'person',x.aliases,x.provenance) for x in people]
        # Each local result is a hypothesis only; paragraph scope may override.
        local=[]
        for span in spans:
            t=span['text'].strip()
            if not t:continue
            try:r=clause(t,es,session=session,snapshot=snapshot)
            except (ValueError,TypeError,KeyError,IndexError,RecursionError):r=dict(status='unsupported')
            local.append(dict(span=span,review=r,scope='isolated_hypothesis'))
        base['clause']=dict(scope='local_hypotheses',reports=local)
        wr=workflow(s,documents,people,session=session,snapshot=snapshot)
        base['workflow']=dict(scope='whole_source_bounded_grammar',report=wr)
        if wr['status']!='unsupported':
            base['sentence']['scope']='whole_source_workflow_steps'
            base['paragraph']=dict(scope='whole_source_bounded_workflow',steps=wr['steps'],restrictions=wr.get('restrictions',[]))
            qs=[]
            if packet['context']:
                qs.append(_q(binding,'supply_evidence_or_restate','context','Confirm how the supplied context constrains the workflow; this bounded route has not compiled it.'))
            for u in wr['unresolved']:
                k=u['field'];i=u['step'];step=next((v for v in wr['steps'] if v['id']==i),{})
                slot=(step.get('guard') or {}).get('by') if k=='approver' else step.get(k)
                if i>len(wr['steps']) and k=='object' and len(wr.get('restrictions',[]))==1:slot=wr['restrictions'][0]['object']
                opts=slot.get('choices',[]) if isinstance(slot,dict) else []
                if u['reason']=='multiple_matches' and len(opts)>1:
                    qs.append(_q(binding,'choose_identity',k,f'Which {k} did you mean in step {i}?',opts,i))
                else:
                    qs.append(_q(binding,'supply_evidence_or_restate',k,f'Please clarify {k} in step {i}: {u["reason"]}.',step=i))
            # A local conditional has an unspecified scope in the inherited
            # analyzer. Require restatement rather than presume downstream scope.
            for step in wr['steps']:
                guard=step.get('guard')
                if guard and guard.get('scope')=='not_specified':
                    qs.append(_q(binding,'restate_scope','guard',f'Does approval govern only step {step["id"]} or other steps as well? Restate its exact scope.',step=step['id']))
            return dict(base,status='needs_clarification' if qs else 'bounded_review_ready',questions=qs)
        # Preserve existing compatible route, never claim it as new whole grammar.
        if baseline.get('mode')=='full_scl':
            base['paragraph']=dict(scope='inherited_whole_source_review',report=baseline.get('whole_review'))
            return dict(base,status='inherited_review_route',questions=[],inherited_resume_required=True)
        # A local clause result must not erase an unsupported workflow or other sentence.
        return fallback(wr.get('reason') or 'unresolved_whole_source')
    if packet['language'] in ('sanskrit','native'):
        if grammar is None:return fallback('explicit_grammar_profile_required')
        try:
            ctx=dict(encoding=encoding,participants=participants,antecedents=antecedents)
            if catalog is not None:
                from rc6.g4_ground import analyze as ground
                cr=ground(s,catalog,session=session,snapshot=snapshot,grammar=grammar,vocabulary=vocabulary,**ctx)
            elif vocabulary is not None:cr=grammar.analyze_connected(s,vocabulary,**ctx)
            else:cr=grammar.analyze(s,**ctx)
        except (ValueError,TypeError,KeyError,IndexError,RecursionError):return fallback('grammar_profile_rejected')
        base['clause']=dict(scope='whole_source_bounded_clause',report=cr)
        if cr.get('status') in ('structural_single','grounded_single') and not cr.get('unresolved'):
            # A grounded single clause is not a complete paragraph or execution plan.
            return dict(base,status='bounded_clause_review',questions=[_q(binding,'confirm_scope','speech_act','Is this a statement, a question, or a requested action?')])
        if len(cr.get('candidates',[]))>1:
            opts=[dict(id=x['id'],meaning=x['meaning']) for x in cr['candidates']]
            qs=[_q(binding,'choose_clause_candidate','clause','Which interpretation did you intend?',opts)]
            if cr.get('status')=='needs_evidence' or cr.get('unresolved') or cr.get('blocked_candidate_ids'):
                qs.append(_q(binding,'supply_evidence_or_restate','clause_evidence','Please supply missing lexical, identity or contextual evidence.'))
            qs.append(_q(binding,'confirm_scope','speech_act','Is this a statement, a question, or a requested action?'))
            return dict(base,status='needs_clarification',questions=qs)
        return fallback(cr.get('reason') or 'clause_evidence_or_scope_missing')
    return fallback('unsupported_language_profile')

def resume(packet,documents=(),people=(),*,session,snapshot,receipts=(),trusted_lookup,**kw):
    """Replay exact analysis and accept identity selections only from host lookup.
    No arbitrary answer payload, no source rewriting, no permit issuance.
    Missing evidence and non-identity questions require new source/context.
    """
    r=analyze(packet,documents,people,session=session,snapshot=snapshot,**kw)
    remaining=[];confirmed=[];receipts=tuple(receipts)
    if not callable(trusted_lookup):raise ValueError('trusted host lookup required')
    for q in r['questions']:
        if q['kind'] not in ('choose_identity','choose_clause_candidate'):
            remaining.append(q);continue
        found=[]
        for token in receipts:
            ans=trusted_lookup(token,session,snapshot,r['binding'],q['id'])
            if isinstance(ans,str) and ans in [o['id'] for o in q['options']]:found.append(ans)
        if len(set(found))!=1:
            remaining.append(q);continue
        # A selection is scoped to exactly this occurrence; never filter the inventory globally.
        selected=next(o for o in q['options'] if o['id']==found[0])
        confirmed.append(dict(question=q['id'],field=q['field'],step=q['step'],selected=selected))
    result=dict(r,questions=remaining,confirmed=confirmed)
    if confirmed and not remaining:
        result['status']='confirmed_bounded_interpretation'
        result['next_gate']='independent_plan_compilation_and_authorization'
        result['selected_overlay']={'source_binding':r['binding'],'selections':confirmed,'scope':'bounded_review_only'}
    return result
