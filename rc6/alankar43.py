"""CERT43: explicit scope grammar and replay-checked SCL-D1 document transport.

This closed grammar extension is not an unrestricted English parser. Compilation
requires full bounded review, no unresolved question, and one selected meaning.
A document is evidence-bound semantic data, never executable authority.
"""
from itertools import product
import json
import re
import sys
from rc6 import alankar42 as prev
from rc6.clause import render_scl, parse_scl, _no_duplicates
from rc6.clause_c3 import _frame, _lift
from rc6.review import fingerprint

SCHEMA = 'scl.rc6.alankar43/1'
PREFIX = 'SCL-D1 '
MAX_WIRE = 262144
MAX_DEPTH = 8
RULE = dict(group='AL-SEN-005', not_scope='AL-SEN-006',
            quantifier='AL-EN-002', quant_scope='AL-SEN-007',
            passive='AL-EN-003', negative_quantifier='AL-EN-004', compile='AL-CMP-003', replay='AL-CMP-004')
VERBS = {'reads':'read','reviews':'review','drafts':'draft','updates':'update','owns':'own'}
PARTS = {'read':'read','reviewed':'review','drafted':'draft','updated':'update','owned':'own'}
Q = {'every':'forall','some':'exists','no':'forall'}
# Restrict determiner parsing to typed nouns with exact singular agreement.
SUB = r'(?:every person|some person|no person|[A-Za-z][A-Za-z0-9_-]*)'
OBJ = r'(?:every document|some document|no document|the [A-Za-z][A-Za-z0-9_-]*)'
ACTIVE = re.compile(rf'({SUB}) ({"|".join(VERBS)}) ({OBJ})', re.I)
PASSIVE = re.compile(rf'({OBJ}) is ({"|".join(PARTS)}) by ({SUB})', re.I)

def _term(text, kind, variable):
    m = re.fullmatch(r'(every|some|no) '+kind,text,re.I)
    if m:return variable,dict(kind=Q[m[1].lower()],variable=variable,type=kind)
    return text.removeprefix('the ') if kind=='document' else text,None

def english_leaf(source, entities, session, snapshot):
    """Bind quantifier frames using C1 and preserve both mixed scope readings."""
    body=source[:-1] if source.endswith('.') else ''
    m=ACTIVE.fullmatch(body)
    passive=False
    if m:
        sub,verb,obj=m.groups(); pred=VERBS[verb.lower()]
    else:
        m=PASSIVE.fullmatch(body)
        if not m:return prev._english42(source,entities,session,snapshot)
        obj,verb,sub=m.groups();pred=PARTS[verb.lower()];passive=True
    if obj.lower().startswith('the '):obj='the '+obj[4:]
    a,qa=_term(sub,'person','$p');b,qb=_term(obj,'document','$d')
    if not (qa or qb) and not passive:return prev._english42(source,entities,session,snapshot)
    qs=[q for q in ([qb,qa] if passive else [qa,qb]) if q]
    negative=bool(re.match(r'no person$',sub,re.I) or re.match(r'no document$',obj,re.I))
    if negative and len(qs)!=1:
        return dict(status='unsupported',reason='negative_quantifier_interaction',candidates=[])
    orders=[qs]
    if len(qs)==2 and qs[0]['kind']!=qs[1]['kind']:orders.append(qs[::-1])
    candidates=[];frames=[]
    rules=[RULE['quantifier']] if qs else []
    if len(orders)>1:rules.append(RULE['quant_scope'])
    if passive:rules.append(RULE['passive'])
    if negative:rules.append(RULE['negative_quantifier'])
    for order in orders:
        frame=_frame(pred,dict(karta=a,karman=b),'negative' if negative else 'positive');frame['quantifiers']=order
        tam=dict(language='english',tense='present',mood='indicative',
                 voice='passive' if passive else 'active',force='statement')
        r=_lift(source,frame,tam,entities,session=session,snapshot=snapshot,
                grammar=dict(construction='typed_quantified_transitive' if qs else 'typed_passive_transitive'))
        if r['status'] not in ('represented','needs_confirmation'):
            return dict(r,extension_rules=rules,candidates=[])
        wire=render_scl(frame)
        assert parse_scl(wire)==frame
        frames.append(wire);candidates.extend(r['candidates'])
    return dict(r,frame=None,frames=frames,extension_rules=rules,
                candidates=sorted(candidates,key=lambda c:c['id']),
                status='represented' if len(candidates)==1 else 'needs_confirmation')

def parse_sentence(source,start,end,language):
    """Explicit grouping and unary negation with exact leaf/operator spans.

    Unparenthesized operator precedence remains ambiguous; no preferred parse.
    Nested if uses the existing if_then representation and explicit delimiters.
    """
    body=source[start:end-1]
    if language!='english' or ('(' not in body and ')' not in body and not re.match(r'not every ',body,re.I)):
        return prev._parse_sentence(source,start,end,language)
    if source[end-1]!='.' or not body.isascii():return None
    leaves=[]; connectors=[]; rules={prev.RULE['source'],prev.RULE['clause']}
    def mark(a,b):
        connectors.append(prev._span(source,a,b))
    def walk(a,b,depth):
        if depth>MAX_DEPTH:raise OverflowError('nested scope bound')
        if a>=b or source[a:b]!=source[a:b].strip():raise ValueError('empty or padded group')
        t=source[a:b]
        level=0; heads=[]; top_closes=[]
        for i,c in enumerate(t):
            if c=='(':level+=1
            elif c==')':
                level-=1
                if level<0:raise ValueError('unbalanced group')
                if level==0:top_closes.append(i)
            elif level==0:heads.append(i)
        if level:raise ValueError('unclosed group')
        if t.startswith('(') and top_closes==[len(t)-1]:
            mark(a,a+1);mark(b-1,b);rules.add(RULE['group'])
            return walk(a+1,b-1,depth+1)
        # A conditional is recognized only with both explicit parenthesized operands.
        if t.lower().startswith('if ('):
            h=next((i for i in top_closes if t[i+1:].startswith(', then (')),None)
            if h is None or len(top_closes)!=2 or top_closes[-1]!=len(t)-1:raise ValueError('conditional delimiters')
            mark(a,a+3);mark(a+h+1,a+h+8)
            l=walk(a+3,a+h+1,depth+1);r=walk(a+h+8,b,depth+1)
            rules.add(prev.RULE['conditional'])
            return [dict(op='if_then',args=[x,y]) for x,y in product(l,r)]
        hs=set(heads)
        hits=[h for h in prev.CONNECTOR.finditer(t) if h.start() in hs]
        if hits:
            if re.match(r'not every ',t,re.I):raise ValueError('explicit negation grouping required')
            for h in hits:mark(a+h.start(),a+h.end())
            pieces=[walk(a+x,a+y,depth+1) for x,y in zip([0]+[h.end() for h in hits],[h.start() for h in hits]+[len(t)])]
            ops=[h[1].replace(' ','_') for h in hits]
            rules.add(prev.RULE['scope'])
            if 'or' in ops:rules.add(prev.RULE['or'])
            if any(o in ('unless','only_if') for o in ops):rules.add(prev.RULE['conditional'])
            if any(o in ('before','after') for o in ops):rules.add(prev.RULE['temporal'])
            out=[]
            for combo in product(*pieces):
                out.extend(prev._trees(list(combo),ops))
                if len(out)>prev.MAX_CANDIDATES:raise OverflowError('scope candidate bound')
            return out
        if re.match(r'not (?:\(|every )',t,re.I):
            # No bare "not some" or ambiguous quantifier-plus-negation inference.
            if t[4]!='(' and not re.match(r'every person ',t[4:],re.I):raise ValueError('negation scope')
            mark(a,a+4);rules.add(RULE['not_scope'])
            return [dict(op='not',args=[x]) for x in walk(a+4,b,depth+1)]
        if any(c in t for c in '(),;:?"') or re.search(r'\b(if|then|unless)\b',t,re.I):
            raise ValueError('unsupported grouped leaf')
        if len(leaves)>=prev.MAX_LEAVES:raise OverflowError('clause bound')
        idx=len(leaves);leaves.append(prev._span(source,a,b))
        return [dict(leaf=idx)]
    try:trees=walk(start,end-1,0)
    except ValueError:return None
    if len(trees)>prev.MAX_CANDIDATES:raise OverflowError('scope bound')
    # All interior characters must have exactly one syntax/leaf coverage.
    spans=sorted(leaves+connectors,key=lambda x:x['start'])
    if not spans or spans[0]['start']!=start or spans[-1]['end']!=end-1 or any(x['end']!=y['start'] for x,y in zip(spans,spans[1:])):
        return None
    return dict(span=prev._span(source,start,end),leaves=leaves,connectors=connectors,
                trees=trees,rules=sorted(rules))

def analyze(source, **context):
    r=prev._analyze(source,_extension=sys.modules[__name__],**context)
    # Surface negation over a quantifier needs an explicit scope choice.
    # These alternatives are restatements, not automatically selected meanings.
    if not r['candidates'] and context.get('language')=='english':
        m=re.fullmatch(r'Every person does not (read|review|draft|update|own) (the [A-Za-z][A-Za-z0-9_-]*)\.',source,re.I)
        if m:
            v=m[1].lower();obj=m[2]
            q=prev._question(r['binding'],'quantifier_negation_restatement','source',
                'Do you mean none of the people perform the action, or not all of them do?',
                ['No person '+v+'s '+obj+'.','Not every person '+v+'s '+obj+'.'])
            r['questions']=[q]
    return dict(r,schema=SCHEMA)

def resume(source, *, receipts=(), trusted_lookup, **context):
    """Only a host-authenticated, context-bound selection can narrow candidates."""
    if not callable(trusted_lookup):raise ValueError('trusted lookup required')
    r=analyze(source,**context);pending=[];confirmed=[]
    for q in r['questions']:
        if q['kind']!='choose_interpretation':pending.append(q);continue
        vals=set()
        for token in receipts:
            v=trusted_lookup(token,context['session'],context['snapshot'],r['binding'],q['id'])
            if isinstance(v,str) and v in q['options']:vals.add(v)
        if len(vals)==1:confirmed.append(next(iter(vals)))
        else:pending.append(q)
    r.update(questions=pending,confirmed_candidate_ids=confirmed)
    if confirmed and not pending:r['status']='confirmed_bounded_interpretation'
    return r

def _canonical(obj):
    return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)

def compile_prose(source, *, receipts=(), trusted_lookup=None, **context):
    """Produce SCL-D1 only for complete bounded review, never on raw fallback."""
    r=analyze(source,**context) if trusted_lookup is None else resume(source,receipts=receipts,trusted_lookup=trusted_lookup,**context)
    out=dict(source=source,status='needs_clarification',wire=None,review=r,
             authorized=False,executed=False)
    if r['questions'] or r['status'] not in ('bounded_review_ready','confirmed_bounded_interpretation'):return out
    cs=r['candidates']
    if r.get('confirmed_candidate_ids'):cs=[c for c in cs if c['id'] in r['confirmed_candidate_ids']]
    if len(cs)!=1:return out
    p=dict(schema='scl.rc6.document/1',source=source,binding=r['binding'],
           language=r['language'],session=context['session'],snapshot=context['snapshot'],
           candidate=cs[0],rules=sorted(set(r['rules']+[RULE['compile'],RULE['replay']])),
           purpose='semantic_review_only')
    wire=PREFIX+_canonical(p)
    if len(wire)>MAX_WIRE:
        out['review']=dict(r,questions=[prev._question(r['binding'],'size','source','Split the document into explicitly related smaller units.')])
        return out
    return dict(out,status='compiled_bounded_review',wire=wire)

def verify_document(wire, *, receipts=(), trusted_lookup=None, **context):
    """Strict canonical parse AND full replay; syntax or digest alone is insufficient."""
    try:
        if not isinstance(wire,str) or len(wire)>MAX_WIRE or not wire.startswith(PREFIX):return None
        value=json.loads(wire[len(PREFIX):],object_pairs_hook=_no_duplicates,
                         parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
        if not isinstance(value,dict) or set(value)!={'schema','source','binding','language','session','snapshot','candidate','rules','purpose'}:return None
        if not isinstance(value['source'],str) or PREFIX+_canonical(value)!=wire:return None
        r=compile_prose(value['source'],receipts=receipts,trusted_lookup=trusted_lookup,**context)
        if r['wire']!=wire:return None
        return value
    except (ValueError,TypeError,RecursionError,OverflowError,KeyError):return None
