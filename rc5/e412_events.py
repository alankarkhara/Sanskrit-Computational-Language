"""P5.2 controlled event paragraphs, not an unrestricted natural-language parser."""
import re,json
from copy import deepcopy
from itertools import product
from rc5.e411_paragraph import ref, split as prior_split
from rc5.e410_graph import Graph
from rc5.e46_certificate import digest
from rc5.canonical import canonical
from rc5.e4_joint import instant
from core080.paragraph_guards_rc4 import normalize_guard,evaluate_guard
from core080.grounded089 import sign,signature_ok
PROFILE='P5.2'
ID=r'[A-Za-z][A-Za-z0-9_]{0,31}'
ROLES={'actor':'person','object':'object','recipient':'person','instrument':'object','location':'object','source':'person'}

def split(x):
    if type(x) is not dict or set(x)!={'source','entities','predicates','deadlines','facts','receipts','now'}:raise ValueError('input contract')
    s=deepcopy(x); facts=s.pop('facts'); receipts=s.pop('receipts'); now=s.pop('now')
    prior_split(dict(source='',entities=s['entities'],deadline=None,evidence={},now=now))
    if type(s['source']) is not str or len(s['source'])>16384:raise ValueError('source budget')
    p=s['predicates']; ds=s['deadlines']
    if type(p) is not dict or not 1<=len(p)<=32 or any(not re.fullmatch(ID,k) or type(v) is not list or len(v)!=len(set(v)) or 'actor' not in v or not set(v)<=ROLES.keys() for k,v in p.items()):raise ValueError('predicate registry')
    if type(ds) is not dict or len(ds)>32:raise ValueError('deadlines')
    for k,v in ds.items():
        if not re.fullmatch(ID,k):raise ValueError('deadline identifier')
        instant(v)
    if type(facts) is not dict or any(not re.fullmatch(ID,k) or (v is not None and type(v) is not bool) for k,v in facts.items()):raise ValueError('facts')
    if type(receipts) is not dict or any(not re.fullmatch('[a-f0-9]{64}',k) or type(v) is not dict or not set(v)<={'permission','completed','requested'} or any(z is not None and type(z) is not bool for z in v.values()) for k,v in receipts.items()):raise ValueError('receipts')
    return s,facts,receipts,now

def strict_json(text):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(text,object_pairs_hook=pairs)

def derive(s):
    # One event per line: e1: give(actor=Rama;object=book;recipient=Sita).
    # Guards are explicit JSON ASTs, not inferred from arbitrary prose.
    lines=s['source'].strip().splitlines()
    if not 1<=len(lines)<=32:return dict(status='unsupported',candidates=[],reason='event count')
    parsed=[]; seen=set()
    for line in lines:
        m=re.fullmatch(rf'({ID}): ({ID})\(([^()]*)\)(?: deadline=({ID}))?(?: if (.+))?\.',line.strip())
        if not m:return dict(status='unsupported',candidates=[],reason='syntax')
        label,pred,bindings,dl,g=m.groups()
        if label in seen or pred not in s['predicates'] or (dl is not None and dl not in s['deadlines']):return dict(status='unsupported',candidates=[],reason='registry or label')
        roles={}
        for binding in bindings.split(';'):
            k,sep,v=binding.partition('=')
            if not sep or k in roles or not v.strip():return dict(status='unsupported',candidates=[],reason='binding')
            roles[k]=v.strip()
        if set(roles)!=set(s['predicates'][pred]):return dict(status='unsupported',candidates=[],reason='role signature')
        def leaf(v):
            if type(v) is not dict or len(v)!=1:raise ValueError('guard leaf')
            k,n=next(iter(v.items()))
            if type(n) is not str or not re.fullmatch(ID,n) or k not in ('fact','completed','requested') or (k!='fact' and n not in seen):raise ValueError('guard reference')
            return v
        try: guard=normalize_guard(strict_json(g),leaf) if g else None
        except (ValueError,TypeError,RecursionError):return dict(status='unsupported',candidates=[],reason='guard')
        parsed.append((label,pred,roles,dl,guard));seen.add(label)
    rows=[[]]
    for label,pred,roles,dl,guard in parsed:
        expanded=[]
        for events in rows:
            prior={e['label']:e for e in events}; pool={tuple(v) for e in events for v in e['roles'].values()}
            domains=[]
            for k,v in sorted(roles.items()):
                if v.startswith('@'):
                    a,sep,b=v[1:].partition('.')
                    target=prior.get(a,{}).get('roles',{}).get(b) if sep else None
                    matches=[z for z in s['entities'] if ref(z)==target and z['kind']==ROLES[k]]
                elif v.casefold() in ('he','she','they','it'):
                    matches=[z for z in s['entities'] if tuple(ref(z)) in pool and z['kind']==ROLES[k] and z['pronoun']==v.casefold()]
                else:matches=[z for z in s['entities'] if z['kind']==ROLES[k] and z['name'].casefold()==v.casefold()]
                domains.append((k,matches))
            for values in product(*(v for _,v in domains)):
                # Bind receipt guards to complete preceding event digests, never just mutable labels.
                def bind(v):
                    k,n=next(iter(v.items()));return v if k=='fact' else {k:digest(prior[n])}
                event=dict(label=label,predicate=pred,roles={k:ref(v) for (k,_),v in zip(domains,values)},deadline_name=dl,deadline=s['deadlines'][dl] if dl else None,guard=normalize_guard(guard,bind) if guard else None)
                expanded.append(events+[event])
                if len(expanded)>256:return dict(status='hold',candidates=[],reason='candidate budget')
        rows=expanded
    unique={canonical(r):r for r in rows}
    return dict(status='single' if len(unique)==1 else 'ambiguous' if unique else 'conflict',candidates=[unique[k] for k in sorted(unique)])

def review_events(rows,facts,receipts,now):
    def leaf(v):
        k,n=next(iter(v.items()));return facts.get(n) if k=='fact' else receipts.get(n,{}).get(k)
    out=[]
    for events in rows:
        review=[]
        for e in events:
            p=receipts.get(digest(e),{}).get('permission'); t=evaluate_guard(e['guard'],leaf) if e['guard'] else True
            blockers=[]
            if p is not True:blockers.append('permission_denied' if p is False else 'permission_unknown')
            if t is not True:blockers.append('condition_false' if t is False else 'condition_unknown')
            if e['deadline'] is not None:
                if now is None:blockers.append('clock_unknown')
                elif instant(now)>instant(e['deadline']):blockers.append('deadline_expired')
            review.append(dict(event_digest=digest(e),guard_truth=t,blockers=blockers,disposition='denied' if p is False else 'hold' if blockers else 'review_ready'))
        out.append(dict(events=events,reviews=review))
    return out

class EventGraph(Graph):
    def evaluate(self,x):
        s,f,r,n=split(x);d=self.node('event_graph',s,lambda:derive(s));out=self.node('evidence',[d,f,r,n],lambda:review_events(d['candidates'],f,r,n))
        return dict(profile=PROFILE,status=d['status'],reason=d.get('reason'),candidates=out,authorized=False,executed=False)

def issue(x,session,head,key):
    if not isinstance(session,str) or not session or not isinstance(head,str) or not head:raise ValueError('session/head')
    body=dict(session=session,head=head,input_digest=digest(x),review=EventGraph().evaluate(x));return dict(body=body,signature=sign(key,body))

def encode(rec,mode):
    if mode=='full':return canonical(rec).encode()
    if mode in ('scl_recipe','json_recipe'):return canonical(dict(profile=PROFILE,body_digest=digest(rec['body']),signature=rec['signature'])).encode()
    raise ValueError('mode')

def receive(wire,mode,x,session,head,pub):
    if type(wire) is not bytes or len(wire)>4_000_000:raise ValueError('wire')
    b=dict(session=session,head=head,input_digest=digest(x),review=EventGraph().evaluate(x));rec=dict(body=b,signature=json.loads(wire)['signature'])
    if not signature_ok(pub,b,rec['signature']) or encode(rec,mode)!=wire:raise ValueError('replay')
    return rec
