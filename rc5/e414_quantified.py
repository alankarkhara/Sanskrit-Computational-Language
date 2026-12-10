"""P5.4: finite-domain nominal groups and explicit quantified evidence; no execution.
One line per event: label: IAST clause. Metadata is separately supplied.
Links constrain identity, not grammatical case; all admitted candidates retained.
"""
import re,json
from itertools import product, combinations
from copy import deepcopy
from rc5.e412_events import split,ID,ROLES,review_events,ref,normalize_guard,strict_json
from rc5.e49_grammar import compile_multiple
from rc5.e410_graph import Graph
from rc5.e46_certificate import digest
from rc5.canonical import canonical
from core080.grounded089 import sign,signature_ok
PROFILE='P5.4'
PRED={'dā':'give','paṭh':'read','gam':'go','likh':'write','bhū':'be','ānī':'bring','nī':'lead'}
ROLE={'kartā':'actor','karma':'object','sampradāna':'recipient','karaṇa':'instrument','adhikaraṇa':'location','apādāna':'source'}

def unpack(x):
    if type(x) is not dict or 'metadata' not in x:raise ValueError('input contract')
    y=deepcopy(x); m=y.pop('metadata'); mf=y.pop('member_facts',{});s,f,r,n=split(y)
    if type(mf) is not dict or any(not re.fullmatch('[a-f0-9]{64}',k) or (v is not None and type(v) is not bool) for k,v in mf.items()):raise ValueError('member facts')
    f={'ordinary':f,'member':mf}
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
        if type(meta) is not dict or not set(meta)<={'links','deadline','guard','mode'}:return fail('unsupported','metadata')
        links=meta.get('links',{}); dl=meta.get('deadline'); guard=meta.get('guard'); mode=meta.get('mode')
        if mode not in (None,'collective','distributive'):return fail('unsupported','mode')
        if type(links) is not dict or any(k not in ROLES or type(v) is not str or not re.fullmatch(rf'{ID}\.{ID}',v) or v.split('.')[0] not in seen or v.split('.')[1] not in ROLES for k,v in links.items()):return fail('unsupported','link')
        if dl is not None and (type(dl) is not str or dl not in s['deadlines']):return fail('unsupported','deadline')
        def leaf(v):
            if type(v) is not dict or len(v)!=1:raise ValueError('guard leaf')
            k,n=next(iter(v.items()))
            if k in ('forall','exists'):
                if type(n) is not dict or set(n)!={'role','fact'} or n['role'] not in ROLES or type(n['fact']) is not str or not re.fullmatch(ID,n['fact']):raise ValueError('quantifier')
                return v
            if type(n) is not str or not re.fullmatch(ID,n) or k not in ('fact','completed','requested') or (k!='fact' and n not in seen):raise ValueError('guard reference')
            return v
        try:guard=normalize_guard(guard,leaf) if guard is not None else None
        except (TypeError,ValueError,RecursionError):return fail('unsupported','guard')
        g=compiler(clause)
        if g['status'] not in ('single','ambiguous'):return fail(g['status'],'grammar: '+label)
        readings=[]
        for row in g['candidates']:
            base=row['base']; pred=PRED.get(base['verb']['dhātu']); roles=base['roles']
            # Preserve all admitted number readings; no implicit quantifier.
            if pred not in s['predicates'] or not set(roles)<=ROLE.keys() or any(h['vacana'] not in ('ekavacana','dvivacana','bahuvacana') for h in roles.values()) or row['address'] or row['participant']:return fail('hold','unmapped grammatical reading: '+label)
            mapped={ROLE[k]:h for k,h in roles.items()}
            if set(mapped)!=set(s['predicates'][pred]) or not set(links)<=mapped.keys():return fail('hold','unmapped role signature: '+label)
            readings.append((row,pred,mapped))
        parsed.append((label,clause,readings,links,dl,guard,mode));seen.add(label)
    if not set(s['metadata'])<=seen:return fail('unsupported','unknown metadata event')
    rows=[[]]
    for label,clause,readings,links,dl,guard,mode in parsed:
        expanded={}
        for events in rows:
            prior={e['label']:e for e in events}
            for grammar,pred,mapped in readings:
                domains=[]
                for role,h in sorted(mapped.items()):
                    matches=[a for a in s['entities'] if a['kind']==ROLES[role] and a['lemma']==h['lemma']]
                    groups=[]
                    size={'ekavacana':1,'dvivacana':2,'bahuvacana':3}[h['vacana']]
                    for count in range(size, len(matches)+1 if size==3 else size+1):
                        for group in combinations(sorted(matches,key=lambda a:ref(a)),count):
                            if len({a['id'] for a in group})!=count:continue
                            groups.append([ref(a) for a in group])
                            if len(groups)>256:return fail('hold','participant budget')
                    if role in links:
                        p,k=links[role].split('.');target=prior[p]['roles'].get(k);groups=[g for g in groups if g==target]
                    domains.append((role,groups))
                for values in product(*(v for _,v in domains)):
                    def bind(v):
                        k,n=next(iter(v.items()))
                        if k in ('forall','exists'):
                            if n['role'] not in bound:raise ValueError('quantifier role absent')
                            return {k:{'role':n['role'],'fact':n['fact'],'members':bound[n['role']]}}
                        return v if k=='fact' else {k:digest(prior[n])}
                    bound={k:v for (k,_),v in zip(domains,values)}
                    try: g=normalize_guard(guard,bind) if guard is not None else None
                    except ValueError:return fail('unsupported','quantifier role absent')
                    event=dict(label=label,predicate=pred,roles=bound,mode=mode,deadline_name=dl,deadline=s['deadlines'][dl] if dl else None,guard=g,grammar=grammar,source=clause,force='statement_in_text')
                    seq=events+[event];expanded[canonical(seq)]=seq
                    if len(expanded)>256:return fail('hold','candidate budget')
        rows=[expanded[k] for k in sorted(expanded)]
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else 'conflict',candidates=rows)

def member_key(fact,member):return digest([fact,member])

def review_quantified(rows,facts,receipts,now):
    from core080.paragraph_guards_rc4 import evaluate_guard
    from rc5.e4_joint import instant
    def leaf(v):
        k,n=next(iter(v.items()))
        if k=='fact':return facts['ordinary'].get(n)
        if k in ('forall','exists'):
            vals=[facts['member'].get(member_key(n['fact'],m)) for m in n['members']]
            dominating=k=='exists'
            if any(z is dominating for z in vals):return dominating
            return None if None in vals else not dominating
        return receipts.get(n,{}).get(k)
    out=[]
    for events in rows:
        reviews=[]
        for e in events:
            p=receipts.get(digest(e),{}).get('permission'); t=evaluate_guard(e['guard'],leaf) if e['guard'] else True
            blockers=[]
            if p is not True:blockers.append('permission_denied' if p is False else 'permission_unknown')
            if t is not True:blockers.append('condition_false' if t is False else 'condition_unknown')
            groups=sum(len(v)>1 for v in e['roles'].values())
            if groups and e['mode'] is None:blockers.append('group_mode_unknown')
            if groups>1 and e['mode']=='distributive':blockers.append('distribution_pairing_unknown')
            if e['deadline'] is not None:
                if now is None:blockers.append('clock_unknown')
                elif instant(now)>instant(e['deadline']):blockers.append('deadline_expired')
            reviews.append(dict(event_digest=digest(e),guard_truth=t,blockers=blockers,disposition='denied' if p is False else 'hold' if blockers else 'review_ready'))
        out.append(dict(events=events,reviews=reviews))
    return out

class NativeGraph(Graph):
    def evaluate(self,x):
        s,f,r,n=unpack(x)
        d=self.node('native_graph',s,lambda:derive(s));out=self.node('evidence',[d,f,r,n],lambda:review_quantified(d['candidates'],f,r,n))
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
