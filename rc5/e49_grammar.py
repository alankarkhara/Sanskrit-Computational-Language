"""Additive bounded grammar review and attachment confirmation. No execution.
All compatible attachment combinations survive. Explicit test-key trust only.
"""
from itertools import product
from copy import deepcopy
import unicodedata
from rc5.canonical import canonical
from rc5.e210_morphology import compile_generated, ADJECTIVE_FORMS, ADDRESS
from rc5.e46_certificate import digest, verify
from rc5.e48_selective import deterministic_attachment_question
from core080.grounded089 import sign, signature_ok
from grammar.clause_tam_rc4 import analyze_clause

PROFILE='G5.2'

def compile_multiple(source):
    out=dict(profile=PROFILE,source=source,status='unsupported',candidates=[],authorized=False,executed=False)
    if type(source) is not str or len(source)>512:return out
    words=unicodedata.normalize('NFC',source).split()
    if not 1<=len(words)<=12:return out
    mods=[i for i,w in enumerate(words) if w in ADJECTIVE_FORMS]
    if len(mods)>3:return dict(out,status='hold',reason='modifier budget')
    if any(ADDRESS.analyze(words[i]) for i in mods):return dict(out,status='hold',reason='lexical segmentation ambiguous')
    # Do not remove an adjective from an adjacent participant-head slot.
    if any(i+1<len(words) and words[i+1] in ('saha','vinā') for i in mods):return dict(out,status='hold',reason='unsupported participant head')
    base=compile_generated(' '.join(w for i,w in enumerate(words) if i not in mods))
    if not base['candidates']:return dict(out,status=base['status'],reason=base.get('reason','no base reading'))
    rows={}
    for g in base['candidates']:
        heads={f'role:{r}':(h['liṅga'],h['vibhakti'],h['vacana']) for r,h in g['base']['roles'].items()}
        for k in ('address','participant'):
            h=g[k]
            if h:heads[k]=(h['gender'],h['case'],h['number'])
        options=[[dict(position=i,surface=words[i],lemma='nava',target=k,gender=f[0],case=f[1],number=f[2]) for k,f in heads.items() if f in ADJECTIVE_FORMS[words[i]]] for i in mods]
        for combo in product(*options):
            row=dict(base=g['base'],address=g['address'],participant=g['participant'],modifiers=list(combo))
            rows[canonical(row)]=row
            if len(rows)>256:return dict(out,status='hold',reason='candidate budget')
    return dict(out,status='single' if len(rows)==1 else 'ambiguous' if rows else 'hold',candidates=[rows[k] for k in sorted(rows)])

def review_tam(source):
    # Existing RC4 TAM engine is reused, not replaced or reclassified.
    try:r=analyze_clause(source)
    except (ValueError,TypeError,KeyError,OverflowError):return dict(status='unsupported',candidates=[],authorized=False,executed=False)
    return dict(status=r['status'],candidates=r['analyses'],authorized=False,executed=False)

def question(record,inputs,session,head,pub,costs=None):
    q=deterministic_attachment_question(record,inputs,session,head,pub,costs)
    if q is None:return None
    b=verify(record,inputs,session,head,pub,costs)
    rows=b['report']['candidates']; words=inputs['source'].split()
    mods=[w for w in words if w in ADJECTIVE_FORMS]
    if len(mods)!=1:return None
    choices=[]
    for c in q['choices']:
        row=next(r for r in rows if digest(r)==c['candidate_digest']); g=row['grammar']; t=c['target']
        if t.startswith('role:'):
            role=t.split(':',1)[1]; n=g['base']['roles'][role]; lemma=n['lemma']; case=n['vibhakti']; number=n['vacana']
            desc={'kartā':'actor','karma':'object or motion goal','karaṇa':'instrument','sampradāna':'recipient','apādāna':'source','adhikaraṇa':'location'}[role]
        else:
            n=g[t];lemma=n['lemma'];case=n['case'];number=n['number'];desc='addressed participant' if t=='address' else n['kind']
        surfaces=sorted({w.rstrip(',') for w in words if any(a.lemma==lemma and a.vibhakti==case and a.vacana==number for a in ADDRESS.analyze(w.rstrip(',')))})
        if len(surfaces)!=1:return None
        semantic={k:v for k,v in row.items() if k not in ('blockers','disposition')}
        choices.append(dict(target=t,surface=surfaces[0],lemma=lemma,role=desc,candidate_digest=c['candidate_digest'],semantic_digest=digest(semantic)))
    if len({(c['surface'],c['role']) for c in choices})!=len(choices):return None
    return dict(profile='J5.1-Q2',record_digest=digest(record),source=inputs['source'],modifier=mods[0],question=f"In ‘{inputs['source']}’, which participant or object does ‘{mods[0]}’ describe?",choices=choices,authorized=False,executed=False)

def premise(inputs,costs):
    # Only dynamic execution evidence is excluded. Source, object version,
    # constraints and costs are retained; even irrelevant domain changes reask.
    v=deepcopy(inputs)
    for k in ('permission','completed','now'):v.pop(k,None)
    for o in v['objects']:o.pop('approved',None)
    return digest(dict(inputs=v,costs=costs))

def confirm(record,inputs,session,head,pub,key,choice,costs=None):
    q=question(record,inputs,session,head,pub,costs)
    if q is None or type(choice) is not str:raise ValueError('no admitted question')
    selected=[c for c in q['choices'] if c['semantic_digest']==choice]
    if len(selected)!=1:raise ValueError('invalid answer')
    b=dict(profile='J5.1-Q2-C1',session=session,issued_head=head,question_digest=digest(q),premise=premise(inputs,costs),choice=choice,authorized=False,executed=False)
    return dict(body=b,signature=sign(key,b))

def resume(answer,anchor,record,inputs,session,head,pub,costs=None):
    # Anchor must come from trusted current confirmation registry, not sender.
    out=dict(status='reask',candidate=None,authorized=False,executed=False)
    try:
        if type(answer) is not dict or set(answer)!={'body','signature'} or digest(answer)!=anchor:return out
        b=answer['body']
        if set(b)!={'profile','session','issued_head','question_digest','premise','choice','authorized','executed'} or b['profile']!='J5.1-Q2-C1' or b['session']!=session or b['authorized'] is not False or b['executed'] is not False:return out
        if not signature_ok(pub,b,answer['signature']) or b['premise']!=premise(inputs,costs):return out
        q=question(record,inputs,session,head,pub,costs)
        if q is None or not any(c['semantic_digest']==b['choice'] for c in q['choices']):return out
        rows=verify(record,inputs,session,head,pub,costs)['report']['candidates']
        matched=[r for r in rows if digest({k:v for k,v in r.items() if k not in ('blockers','disposition')})==b['choice']]
        if len(matched)!=1:return out
        return dict(out,status='confirmed_review',candidate=matched[0])
    except (ValueError,TypeError,KeyError,AttributeError):return out

def review_subordinate(source):
    """Expose inherited relation evidence without treating textual order as fact."""
    from grammar.causal_roles_rc4 import analyze_cause
    from grammar.infinitival_relations_rc4 import is_infinitive_token
    from grammar.participial_relations_rc4 import is_context_participle
    if type(source) is not str or not (';' in source or any(is_infinitive_token(w) or is_context_participle(w) for w in source.split())):
        return dict(status='unsupported',report=None,authorized=False,executed=False)
    try:r=analyze_cause(source)
    except (ValueError,TypeError,KeyError,OverflowError):return dict(status='unsupported',report=None,authorized=False,executed=False)
    return dict(status=r['status'],report=r,authorized=False,executed=False)

def modifier_plan(report, costs=None):
    """Minimax partition of complete G5.2 candidates by occurrence target.
    When attachments alone cannot distinguish complete candidates, abstain.
    Costs apply to token occurrences, not lemma strings. At most 16 rows.
    """
    from functools import lru_cache
    rows=report['candidates']; out=dict(status='unresolved',question=None,worst_cost=None,authorized=False,executed=False)
    if report.get('profile')!=PROFILE or not 1<=len(rows)<=16:return out
    if len(rows)==1:return dict(out,status='resolved',worst_cost=0)
    ids=[m['position'] for m in rows[0]['modifiers']]
    if not ids or any([m['position'] for m in r['modifiers']]!=ids for r in rows):return out
    costs={i:1 for i in ids} if costs is None else costs
    if set(costs)!=set(ids) or any(type(v) is not int or v<=0 for v in costs.values()):raise ValueError('invalid occurrence costs')
    vals={i:[next(m['target'] for m in r['modifiers'] if m['position']==i) for r in rows] for i in ids}
    @lru_cache(None)
    def opt(indices):
        if len(indices)==1:return (0,None)
        best=(float('inf'),None)
        for i in ids:
            groups={}
            for j in indices:groups.setdefault(vals[i][j],[]).append(j)
            if len(groups)==1:continue
            score=costs[i]+max(opt(tuple(g))[0] for g in groups.values())
            if score<best[0]:best=(score,i)
        return best
    cost,i=opt(tuple(range(len(rows))))
    if i is None:return out
    groups={}
    for j,r in enumerate(rows):groups.setdefault(vals[i][j],[]).append(digest(r))
    surface=next(m['surface'] for m in rows[0]['modifiers'] if m['position']==i)
    return dict(out,status='ask',worst_cost=cost,question=dict(source=report['source'],position=i,surface=surface,options=groups))

def review_tam_modifiers(source, config=None):
    """Joint bounded TAM + adjective review, without vocative or particle
    extensions. Retain the inherited analysis and an explicit source-position
    map rather than silently rewriting its offsets. No new stem rules.
    """
    out=dict(profile='G5.2-TAM',source=source,status='unsupported',candidates=[],authorized=False,executed=False)
    if type(source) is not str or len(source)>512:return out
    words=unicodedata.normalize('NFC',source).split()
    if not 1<=len(words)<=12 or any(',' in w or w in ('saha','vinā') for w in words):return out
    mods=[i for i,w in enumerate(words) if w in ADJECTIVE_FORMS]
    if len(mods)>3:return dict(out,status='hold',reason='modifier budget')
    if mods:
        from grammar.nominal_productive_rc4 import nominal_analyses
        try:
            # Avoid deleting a nominal homograph, including declared stems.
            if any(nominal_analyses(words[i],(config or {}).get('nouns',{})) or ADDRESS.analyze(words[i]) for i in mods):
                return dict(out,status='hold',reason='lexical segmentation ambiguous')
        except (TypeError,ValueError,AttributeError):return out
    mapping=[i for i in range(len(words)) if i not in mods]
    try:report=analyze_clause(' '.join(words[i] for i in mapping),config)
    except (ValueError,TypeError,KeyError,OverflowError):return out
    rows={}
    for a in report['analyses']:
        heads={f'role:{r}':(h['liṅga'],h['vibhakti'],h['vacana']) for r,h in a['bindings'].items()}
        options=[[dict(position=i,surface=words[i],lemma='nava',target=k,gender=f[0],case=f[1],number=f[2]) for k,f in heads.items() if f in ADJECTIVE_FORMS[words[i]]] for i in mods]
        for combo in product(*options):
            row=dict(inherited_analysis=a,base_source=report['input'],base_to_source_positions=mapping,modifiers=list(combo))
            rows[canonical(row)]=row
            if len(rows)>256:return dict(out,status='hold',reason='candidate budget')
    return dict(out,status='single' if len(rows)==1 else 'ambiguous' if rows else 'hold',candidates=[rows[k] for k in sorted(rows)])
