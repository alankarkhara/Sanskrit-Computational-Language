"""CERT46 bounded embedded-clause review. Source-preserving, non-executable.

Only the declared English constructions are parsed here. Sanskrit inventory
entries are hypotheses for future independently adjudicated construction tests.
No candidate implies truth, authorization, or a complete unrestricted parse.
"""
from dataclasses import asdict
from itertools import product
import json
from pathlib import Path
import re
from rc6.clause_c3 import _snapshot_entities
from rc6.alankar43 import english_leaf
from rc6.review import fingerprint, label_safe, norm

MAX_DEPTH=8
MAX_CANDIDATES=128
MAX_SOURCE=4096
RULES=dict(complement='AL-46-COMPLEMENT', relative='AL-46-RELATIVE',
           subordinate='AL-46-SUBORDINATE', scope='AL-46-SCOPE',
           replay='AL-46-REPLAY')
PREFIX='SCL-E1 '
INVENTORY=Path(__file__).resolve().parents[1]/'research/rc6/cert46/constructions.json'
NAME=r'[A-Za-z][A-Za-z0-9_-]*'
RESERVED=set('he she it they we you i me him her them us who whom which that this these those someone somebody everyone nobody anyone something everything nothing'.split())
# Exclude construction markers from inherited free-text role slots.
MARKER=re.compile(r'\b(?:that|who|whom|which|if|then|before|after|because|although|while|unless|and|or|says|said|believes|believed|reports|reported)\b',re.I)

class Block(ValueError):
    pass

def construction_inventory():
    """Return the versioned construction inventory, not a coverage percentage."""
    return json.loads(INVENTORY.read_text(encoding='utf8'))

def _canonical(x):
    return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)

def _combine(op, children, **fields):
    n=1
    for cs in children:n*=len(cs)
    if n>MAX_CANDIDATES:raise Block('candidate_limit')
    return [dict(op=op,args=list(xs),**fields) for xs in product(*children)]

def _top(text):
    """Return depth-zero character positions; reject unmatched punctuation."""
    level=0;top=set()
    for i,c in enumerate(text):
        if level==0:top.add(i)
        if c=='(':level+=1
        elif c==')':
            level-=1
            if level<0:raise Block('unbalanced_group')
    if level:raise Block('unbalanced_group')
    return top

def _entity_options(alias,kind,es):
    if alias.lower() in RESERVED:raise Block('unresolved_pronoun')
    opts=[dict(id=e.key,type=e.kind,provenance=e.provenance) for e in es
          if e.kind==kind and norm(alias) in map(norm,e.aliases)]
    if not opts:raise Block('unbound_entity')
    if len(opts)>MAX_CANDIDATES:raise Block('candidate_limit')
    return opts

def _leaf(text,es,session,snapshot):
    if MARKER.search(text) or any(c in text for c in '(),;:!?'):
        raise Block('unsupported_or_ambiguous_attachment')
    if any(w.lower() in RESERVED for w in re.findall(NAME,text)):
        raise Block('unresolved_pronoun')
    r=english_leaf(text+'.',es,session,snapshot)
    if r['status'] not in ('represented','needs_confirmation') or not r['candidates']:
        raise Block('unresolved_leaf:'+str(r.get('reason') or r['status']))
    if len(r['candidates'])>MAX_CANDIDATES:raise Block('candidate_limit')
    if any(c['meaning'].get('speech_act')!='assert' for c in r['candidates']):
        raise Block('non_assertion_operand')
    return [dict(op='clause',meaning=c['meaning']) for c in r['candidates']]

def _relative(t,es,session,snapshot):
    """Nonrestrictive subject relatives with commas and typed shared head.

    The two derived leaf fragments are explicitly synthetic binder inputs.
    The original sentence is retained; no restrictive interpretation is claimed.
    """
    m=re.fullmatch(rf'({NAME}), who ([^,]+), ([^,]+)',t)
    if m:
        h,sub,main=m.groups(); role='karta';kind='person';gap=role
        a=h+' '+sub;b=h+' '+main
    else:
        m=re.fullmatch(rf'([Tt]he ({NAME})), which ({NAME}) ([^,]+), ([^,]+)',t)
        if not m:return None
        full,h,actor,verb,main=m.groups()
        # Object gap is admitted only for a single finite transitive verb.
        if not re.fullmatch(r'reads|reviews|drafts|updates|owns|reviewed|drafted|updated|owned',verb):raise Block('unsupported_object_gap')
        a=actor+' '+verb+' the '+h;b=full+' '+main
        role='karman';kind='document';gap=role
    heads=_entity_options(h,kind,es)
    left=_leaf(a,es,session,snapshot);right=_leaf(b,es,session,snapshot)
    if len(left)*len(right)*len(heads)>MAX_CANDIDATES:raise Block('candidate_limit')
    out=[]
    for x,y,head in product(left,right,heads):
        if x['meaning'].get('roles',{}).get(role)==head and y['meaning'].get('roles',{}).get(role)==head:
            out.append(dict(op='nonrestrictive_relative',head=head,gap_role=gap,
                            supplement=x,matrix=y,synthetic_binder_inputs=[a,b]))
    if not out:raise Block('relative_head_role_mismatch')
    return out

def _parse(t,es,session,snapshot,depth=0):
    if depth>MAX_DEPTH:raise Block('depth_limit')
    if not t or t.strip()!=t:raise Block('empty_or_padded_operand')
    top=_top(t)
    def walk(s):return _parse(s,es,session,snapshot,depth+1)
    if t.startswith('(') and t.endswith(')') and top=={0}:
        return walk(t[1:-1])
    # Complement with bare scope is accepted only if there are no competing
    # attachment markers at depth zero. Explicit groups fix attachment.
    comp=re.fullmatch(rf'({NAME}) (says|said|believes|believed|reports|reported) that (.+)',t,re.I)
    # Explicit binary coordination: both operands grouped; no implicit precedence.
    hits=[m for m in re.finditer(r' (and|or) ',t,re.I) if m.start() in top]
    if hits:
        if len(hits)!=1:raise Block('coordination_requires_grouping')
        h=hits[0];a=t[:h.start()];b=t[h.end():]
        if not (a.startswith('(') and a.endswith(')') and b.startswith('(') and b.endswith(')')):
            raise Block('coordination_attachment_requires_grouping')
        ac,bc=walk(a),walk(b)
        if h[1].lower()=='and':return _combine('and',[ac,bc])
        if 2*len(ac)*len(bc)>MAX_CANDIDATES:raise Block('candidate_limit')
        return _combine('or_inclusive',[ac,bc])+_combine('or_exclusive',[ac,bc])
    # Fronted subordinate with one comma at depth zero. Nested operands must
    # be grouped if they contain an additional top-level comma.
    sub=re.match(r'(If|Before|After|Because|Although) ',t,re.I)
    if sub:
        commas=[i for i in top if t[i]==',']
        if len(commas)!=1:raise Block('subordinate_attachment_requires_delimiter')
        i=commas[0];right=t[i+1:]
        if not right.startswith(' '):raise Block('subordinate_delimiter')
        right=right[1:];op=sub[1].lower()
        if op=='if':
            if not right.lower().startswith('then '):raise Block('explicit_then_required')
            right=right[5:]
        # Before/after direction is matrix-before/after-subordinate, not
        # source order. No guarantee that either event occurred.
        a,b=walk(t[sub.end():i]),walk(right)
        return _combine(dict(before='matrix_before_subordinate',
                             after='matrix_after_subordinate',because='stated_reason',
                             although='concessive_contrast').get(op, 'if_then'),[a,b],
                        argument_order=['subordinate','matrix'])
    if comp:
        actor,verb,embedded=comp.groups()
        if any(t[i]==',' for i in top):raise Block('complement_attachment_requires_grouping')
        opts=_entity_options(actor,'person',es)
        verb=verb.lower();predicate=dict(says='say',said='say',believes='believe',believed='believe',reports='report',reported='report')[verb]
        return _combine('propositional_attitude',[[dict(op='speaker',entity=e) for e in opts],walk(embedded)],
                        predicate=predicate,tense='past' if verb in ('said','believed','reported') else 'present',
                        embedded_truth='not_asserted_by_report_itself')
    rel=_relative(t,es,session,snapshot)
    if rel is not None:return rel
    return _leaf(t,es,session,snapshot)

def _rules(tree):
    op=tree['op']
    if op=='clause':return set()
    if op=='nonrestrictive_relative':
        return {RULES['relative']} | _rules(tree['supplement']) | _rules(tree['matrix'])
    ids=set()
    if op=='propositional_attitude':ids.add(RULES['complement'])
    elif op in ('and','or_inclusive','or_exclusive'):ids.add(RULES['scope'])
    elif op!='speaker':ids.add(RULES['subordinate'])
    for child in tree.get('args',[]):ids.update(_rules(child))
    return ids

def analyze_constructions(source, *, language, session, snapshot, entities=()):
    """Review a single explicitly bounded English sentence; no guessed context."""
    base=dict(schema='scl.rc6.construction-review/1',source=source,language=language,
              authorized=False,executed=False,execution_eligible=False,candidates=[],wire=None)
    if not isinstance(source,str) or not label_safe(session) or not label_safe(snapshot):
        raise ValueError('invalid input or binding')
    try:
        es=_snapshot_entities(entities)
        if language!='english':raise Block('language_not_in_CERT46_surface_profile')
        if not source.isascii() or not 1<=len(source)<=MAX_SOURCE or not source.endswith('.') or '.' in source[:-1]:
            raise Block('single_bounded_sentence_required')
        trees=_parse(source[:-1],es,session,snapshot)
        # New profile is restricted to composition. Plain leaf semantics stay
        # in CERT43; the profile is never a competing generic leaf compiler.
        if all(x['op']=='clause' for x in trees):raise Block('use_existing_leaf_profile')
        cs={fingerprint(x):x for x in trees}
        binding=fingerprint([base['schema'],source,language,session,snapshot,[asdict(e) for e in sorted(es,key=lambda e:e.key)]])
        candidates=[dict(id=k,meaning=cs[k]) for k in sorted(cs)]
        result=dict(base,binding=binding,candidates=candidates,
                    status='bounded_review_ready' if len(cs)==1 else 'needs_clarification',reason=None,
                    rules=sorted(set().union(*(_rules(x) for x in cs.values()))),
                    source_tokens=[dict(start=m.start(),end=m.end(),text=m.group()) for m in re.finditer(r'\s+|[^\s]+',source)])
        if len(cs)!=1:result['question']=dict(kind='choose_interpretation',options=[c['id'] for c in candidates],id=fingerprint([binding,candidates]))
        return result
    except (Block,ValueError,TypeError,RecursionError,OverflowError) as exc:
        return dict(base,status='needs_clarification',reason=str(exc),question=dict(kind='clarify_or_restate',prompt='Provide explicit construction scope and grounded references.'))

def compile_constructions(source, **context):
    """Standalone bounded review transport; not the unified workflow compiler."""
    r=analyze_constructions(source,**context)
    if r['status']!='bounded_review_ready':return r
    wire=PREFIX+_canonical(dict(schema=r['schema'],source=source,binding=r['binding'],
                    candidate=r['candidates'][0],rules=sorted(set(r['rules']+[RULES['replay']])),purpose='semantic_review_only'))
    if len(wire)>262144:return dict(r,status='needs_clarification',reason='wire_limit')
    return dict(r,wire=wire,status='compiled_bounded_review')

def verify_constructions(wire, source, **context):
    """Recompute on independent source and catalog; reject any nonexact wire."""
    if not isinstance(wire,str) or len(wire)>262144:return None
    try:
        r=compile_constructions(source,**context)
        return r if r['wire']==wire else None
    except (ValueError,TypeError,RecursionError,OverflowError):return None
