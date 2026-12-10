"""P5.1 bounded cross-sentence inference, additive review-only profile.
Controlled English or G5.2 IAST first clause; no unrestricted prose or live effects.
"""
import re,json
from itertools import product
from copy import deepcopy
from rc5.e410_graph import Graph
from rc5.e49_grammar import compile_multiple
from rc5.e46_certificate import digest
from rc5.e4_joint import instant
from rc5.canonical import canonical
from core080.grounded089 import sign,signature_ok
PROFILE='P5.1'

def split(x):
    if type(x) is not dict or set(x)!={'source','entities','deadline','evidence','now'}:raise ValueError('input contract')
    s=deepcopy(x); e=s.pop('evidence'); now=s.pop('now')
    if type(s['source']) is not str or len(s['source'])>512:raise ValueError('source')
    if type(s['entities']) is not list or not 1<=len(s['entities'])<=16:raise ValueError('entities')
    for a in s['entities']:
        if type(a) is not dict or set(a)!={'id','version','lemma','name','kind','pronoun'} or any(type(v) is not str or not v for v in a.values()) or a['kind'] not in ('person','object') or a['pronoun'] not in (('he','she','they') if a['kind']=='person' else ('it',)):raise ValueError('entity')
    if len({(a['id'],a['version']) for a in s['entities']})!=len(s['entities']):raise ValueError('duplicate entity')
    if s['deadline'] is not None:instant(s['deadline'])
    if now is not None:instant(now)
    if type(e) is not dict or any(type(k) is not str or type(v) is not dict or set(v)!={'permission','approval','completed'} or any(z is not None and type(z) is not bool for z in v.values()) for k,v in e.items()):raise ValueError('evidence')
    return s,e,now

def ref(a):return [a['id'],a['version']]
def derive(s,compiler=compile_multiple):
    # All accepted syntax is explicitly anchored. Unknown prose never becomes a guessed plan.
    parts=s['source'].strip().split('. ')
    if len(parts)!=3 or not parts[-1].endswith('.'):return dict(status='unsupported',candidates=[])
    first,second,last=parts; last=last[:-1]
    scopes={'The deadline applies to both actions':('give','read'),'The deadline applies to giving only':('give',),'The deadline applies to reading only':('read',),'There is no deadline':()}
    if last not in scopes:return dict(status='unsupported',candidates=[])
    scope=scopes[last]
    if bool(scope)!=(s['deadline'] is not None):return dict(status='hold',candidates=[],reason='deadline declaration mismatch')
    m=re.fullmatch(r'(.+?) reads (.+?)( after receiving approval| after successful delivery| after the giving request)?',second)
    if not m:return dict(status='unsupported',candidates=[])
    who,obj,dep=m.groups(); dep={None:'none',' after receiving approval':'approval',' after successful delivery':'success',' after the giving request':'request'}[dep]
    entities=s['entities']; rows={}
    def find(token,kind,field='name',pool=None):
        return [a for a in (entities if pool is None else pool) if a['kind']==kind and a[field].casefold()==token.casefold()]
    em=re.fullmatch(r'(.+?) gives (.+?) to (.+)',first)
    bases=[]
    if em:
        a,o,b=em.groups()
        # Controlled indefinite article; entity registry supplies candidate identities.
        objects=find(o,'object')
        if o.startswith('a '):objects=list({tuple(ref(z)):z for z in objects+find(o[2:],'object')}.values())
        bases.append((find(a,'person'),objects,find(b,'person'),None))
    else:
        g=compiler(first)
        if g['status'] not in ('single','ambiguous'):return dict(status=g['status'],candidates=[])
        for row in g['candidates']:
            roles=row['base']['roles']
            if row['base']['verb']['dhātu']!='dā' or not {'kartā','karma','sampradāna'}<=roles.keys():return dict(status='unsupported',candidates=[])
            bases.append((find(roles['kartā']['lemma'],'person','lemma'),find(roles['karma']['lemma'],'object','lemma'),find(roles['sampradāna']['lemma'],'person','lemma'),row))
    for actors,objects,recipients,g in bases:
        for a,o,b in product(actors,objects,recipients):
            pool=list({tuple(ref(z)):z for z in (a,b,o)}.values())
            readers=find(who,'person','pronoun' if who.casefold() in ('he','she','they') else 'name',pool)
            books=find(obj,'object','pronoun' if obj.casefold()=='it' else 'name',pool)
            for reader,book in product(readers,books):
                give=dict(action='give',actor=ref(a),object=ref(o),recipient=ref(b),deadline=s['deadline'] if 'give' in scope else None,grammar=g)
                read=dict(action='read',actor=ref(reader),object=ref(book),deadline=s['deadline'] if 'read' in scope else None,dependency=dep,predecessor=digest(give) if dep in ('success','request') else None)
                row=dict(events=[give,read],scope=list(scope),force='statement_in_text')
                rows[canonical(row)]=row
                if len(rows)>256:return dict(status='hold',candidates=[],reason='candidate budget')
    return dict(status='single' if len(rows)==1 else 'ambiguous' if rows else 'conflict',candidates=[rows[k] for k in sorted(rows)])

def evidence_review(rows,e,now):
    out=[]
    for row in rows:
        give,read=row['events']; reports=[]
        for event in (give,read):
            facts=e.get(digest(event),{}); blocks=[]
            if facts.get('permission') is not True:blocks.append('permission_denied' if facts.get('permission') is False else 'permission_unknown')
            if event.get('dependency')=='approval' and facts.get('approval') is not True:blocks.append('approval_unverified')
            if event.get('dependency')=='success' and e.get(event['predecessor'],{}).get('completed') is not True:blocks.append('completion_unverified')
            # A stated request is not proof of a request being issued; this bounded profile has no request receipt field.
            if event.get('dependency')=='request':blocks.append('request_receipt_unrepresented')
            if event['deadline'] is not None:
                if now is None:blocks.append('clock_unknown')
                elif instant(now)>instant(event['deadline']):blocks.append('deadline_expired')
            reports.append(dict(event_digest=digest(event),blockers=blocks,disposition='denied' if facts.get('permission') is False else 'hold' if blocks else 'review_ready',completed=facts.get('completed')))
        out.append(dict(semantic=row,reviews=reports))
    return out

class ParagraphGraph(Graph):
    def evaluate(self,x):
        s,e,now=split(x); d=self.node('paragraph',s,lambda:derive(s,lambda source:self.node('grammar',source,lambda:compile_multiple(source)))); r=self.node('evidence',[d,e,now],lambda:evidence_review(d['candidates'],e,now))
        return dict(profile=PROFILE,status=d['status'],candidates=r,authorized=False,executed=False,reason=d.get('reason'))

def question(rows,source):
    if not 1<len(rows)<=16:return None
    # Exact finite minimax with stable field names; candidate-only partitioning.
    from functools import lru_cache
    fields={f'{i}:{k}':[r['semantic']['events'][i].get(k) for r in rows] for i,k in [(0,'actor'),(0,'object'),(0,'recipient'),(0,'grammar'),(1,'actor'),(1,'object')]}
    vals={k:[canonical(v) for v in v] for k,v in fields.items()}
    def groups(k,ids):
        out={}
        for i in ids:out.setdefault(vals[k][i],[]).append(i)
        return out
    @lru_cache(None)
    def opt(ids):
        if len(ids)==1:return 0,None
        best=(float('inf'),None)
        for k in sorted(vals):
            g=groups(k,ids)
            if len(g)>1:
                n=1+max(opt(tuple(v))[0] for v in g.values())
                if n<best[0]:best=n,k
        return best
    ids=tuple(range(len(rows)));n,k=opt(ids)
    if k is None:return None
    return dict(source=source,field=k,worst_questions=n,choices=[dict(value=json.loads(v),candidates=sorted(digest(rows[i]['semantic']) for i in ix)) for v,ix in sorted(groups(k,ids).items())])

def review(x,session,head,history,anchor,pub,graph=None):
    if type(session) is not str or not session or type(head) is not str or not head or type(history) is not list or len(history)>16 or digest(history)!=anchor:raise ValueError('trusted anchor')
    s,_,_=split(x);r=(graph or ParagraphGraph()).evaluate(x);rows=r['candidates']
    for i,a in enumerate(history):
        q=question(rows,s['source'])
        if q is None or type(a) is not dict or set(a)!={'body','signature'}:raise ValueError('answer shape')
        b=a['body']; expected=dict(profile=PROFILE,session=session,premise=digest(s),prefix=digest(history[:i]),question=digest(q),choice=b['choice'],authorized=False,executed=False)
        if canonical(b)!=canonical(expected) or not signature_ok(pub,b,a['signature']):raise ValueError('answer replay')
        c=[c for c in q['choices'] if canonical(c['value'])==canonical(b['choice'])]
        if len(c)!=1:raise ValueError('choice')
        rows=[z for z in rows if digest(z['semantic']) in c[0]['candidates']]
    return dict(r,session=session,head=head,input_digest=digest(x),history_digest=anchor,candidates=rows,status='single' if len(rows)==1 else 'ambiguous' if rows else r['status'],question=question(rows,s['source']))

def answer(x,session,head,history,anchor,pub,key,choice):
    r=review(x,session,head,history,anchor,pub);q=r['question'];s,_,_=split(x)
    if q is None or not any(canonical(choice)==canonical(c['value']) for c in q['choices']):raise ValueError('choice')
    b=dict(profile=PROFILE,session=session,premise=digest(s),prefix=anchor,question=digest(q),choice=choice,authorized=False,executed=False)
    return dict(body=b,signature=sign(key,b))

def issue(x,session,head,history,anchor,pub,key):
    b=review(x,session,head,history,anchor,pub);return dict(body=b,signature=sign(key,b))

def encode(rec,mode):
    if mode=='full':return canonical(rec).encode()
    if mode in ('scl_recipe','json_recipe'):return canonical(dict(profile=PROFILE,body_digest=digest(rec['body']),signature=rec['signature'])).encode()
    raise ValueError('mode')

def receive(wire,mode,x,session,head,history,anchor,pub):
    if type(wire) is not bytes or len(wire)>2_000_000:raise ValueError('wire budget')
    b=review(x,session,head,history,anchor,pub);rec=dict(body=b,signature=json.loads(wire)['signature'])
    if not signature_ok(pub,b,rec['signature']) or encode(rec,mode)!=wire:raise ValueError('wire replay')
    return rec
