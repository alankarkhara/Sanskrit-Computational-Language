"""P5.3: bounded native G5.2 clauses -> event graph; no execution.
One line per event: label: IAST clause. Metadata is separately supplied.
Links constrain identity, not grammatical case; all admitted candidates retained.
"""
import re,json
from itertools import product
from copy import deepcopy
from rc5.e412_events import split,ID,ROLES,review_events,ref,normalize_guard,strict_json
from rc5.e49_grammar import compile_multiple
from rc5.e410_graph import Graph
from rc5.e46_certificate import digest
from rc5.canonical import canonical
from core080.grounded089 import sign,signature_ok
PROFILE='P5.3'
PRED={'dā':'give','paṭh':'read','gam':'go','likh':'write','bhū':'be','ānī':'bring','nī':'lead'}
ROLE={'kartā':'actor','karma':'object','sampradāna':'recipient','karaṇa':'instrument','adhikaraṇa':'location','apādāna':'source'}

def unpack(x):
    if type(x) is not dict or 'metadata' not in x:raise ValueError('input contract')
    y=deepcopy(x); m=y.pop('metadata');s,f,r,n=split(y)
    if type(m) is not dict or len(m)>32:raise ValueError('metadata')
    s['metadata']=m
    return s,f,r,n

def derive(s,compiler=compile_multiple):
    def fail(status,reason):return dict(status=status,reason=reason,candidates=[])
    lines=s['source'].strip().splitlines(); parsed=[]; seen=set()
    if not 1<=len(lines)<=32:return fail('unsupported','event count')
    for line in lines:
        m=re.fullmatch(rf'({ID}): (.+)\.',line.strip())
        if not m:return fail('unsupported','syntax')
        label,clause=m.groups()
        if label in seen:return fail('unsupported','duplicate label')
        meta=s['metadata'].get(label,{})
        if type(meta) is not dict or not set(meta)<={'links','deadline','guard'}:return fail('unsupported','metadata')
        links=meta.get('links',{}); dl=meta.get('deadline'); guard=meta.get('guard')
        if type(links) is not dict or any(k not in ROLES or type(v) is not str or not re.fullmatch(rf'{ID}\.{ID}',v) or v.split('.')[0] not in seen or v.split('.')[1] not in ROLES for k,v in links.items()):return fail('unsupported','link')
        if dl is not None and (type(dl) is not str or dl not in s['deadlines']):return fail('unsupported','deadline')
        def leaf(v):
            if type(v) is not dict or len(v)!=1:raise ValueError('guard leaf')
            k,n=next(iter(v.items()))
            if type(n) is not str or not re.fullmatch(ID,n) or k not in ('fact','completed','requested') or (k!='fact' and n not in seen):raise ValueError('guard reference')
            return v
        try:guard=normalize_guard(guard,leaf) if guard is not None else None
        except (TypeError,ValueError,RecursionError):return fail('unsupported','guard')
        g=compiler(clause)
        if g['status'] not in ('single','ambiguous'):return fail(g['status'],'grammar: '+label)
        readings=[]
        for row in g['candidates']:
            base=row['base']; pred=PRED.get(base['verb']['dhātu']); roles=base['roles']
            # Singular registry entries only. Do not drop unsupported grammatical readings.
            if pred not in s['predicates'] or not set(roles)<=ROLE.keys() or any(h['vacana']!='ekavacana' for h in roles.values()) or row['address'] or row['participant']:return fail('hold','unmapped grammatical reading: '+label)
            mapped={ROLE[k]:h for k,h in roles.items()}
            if set(mapped)!=set(s['predicates'][pred]) or not set(links)<=mapped.keys():return fail('hold','unmapped role signature: '+label)
            readings.append((row,pred,mapped))
        parsed.append((label,clause,readings,links,dl,guard));seen.add(label)
    if not set(s['metadata'])<=seen:return fail('unsupported','unknown metadata event')
    rows=[[]]
    for label,clause,readings,links,dl,guard in parsed:
        expanded={}
        for events in rows:
            prior={e['label']:e for e in events}
            for grammar,pred,mapped in readings:
                domains=[]
                for role,h in sorted(mapped.items()):
                    matches=[a for a in s['entities'] if a['kind']==ROLES[role] and a['lemma']==h['lemma']]
                    if role in links:
                        p,k=links[role].split('.');target=prior[p]['roles'].get(k);matches=[a for a in matches if ref(a)==target]
                    domains.append((role,matches))
                for values in product(*(v for _,v in domains)):
                    def bind(v):
                        k,n=next(iter(v.items()));return v if k=='fact' else {k:digest(prior[n])}
                    event=dict(label=label,predicate=pred,roles={k:ref(v) for (k,_),v in zip(domains,values)},deadline_name=dl,deadline=s['deadlines'][dl] if dl else None,guard=normalize_guard(guard,bind) if guard is not None else None,grammar=grammar,source=clause,force='statement_in_text')
                    seq=events+[event];expanded[canonical(seq)]=seq
                    if len(expanded)>256:return fail('hold','candidate budget')
        rows=[expanded[k] for k in sorted(expanded)]
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else 'conflict',candidates=rows)

class NativeGraph(Graph):
    def evaluate(self,x):
        s,f,r,n=unpack(x)
        d=self.node('native_graph',s,lambda:derive(s));out=self.node('evidence',[d,f,r,n],lambda:review_events(d['candidates'],f,r,n))
        return dict(profile=PROFILE,status=d['status'],reason=d.get('reason'),candidates=out,authorized=False,executed=False)

def issue(x,session,head,key):
    if type(session) is not str or not session or type(head) is not str or not head:raise ValueError('session/head')
    b=dict(session=session,head=head,input_digest=digest(x),review=NativeGraph().evaluate(x));return dict(body=b,signature=sign(key,b))

def encode(rec,mode):
    if mode=='full':return canonical(rec).encode()
    if mode in ('scl_recipe','json_recipe'):return canonical(dict(profile=PROFILE,body_digest=digest(rec['body']),signature=rec['signature'])).encode()
    raise ValueError('mode')

def receive(wire,mode,x,session,head,pub):
    if type(wire) is not bytes or len(wire)>4_000_000:raise ValueError('wire')
    b=dict(session=session,head=head,input_digest=digest(x),review=NativeGraph().evaluate(x));rec=dict(body=b,signature=strict_json(wire.decode())['signature'])
    if not signature_ok(pub,b,rec['signature']) or encode(rec,mode)!=wire:raise ValueError('replay')
    return rec
