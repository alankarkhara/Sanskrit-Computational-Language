"""Bounded immediate execution bridge. No implicit authority or external effects."""
import re
from itertools import product
from copy import deepcopy
from rc5 import integrated as g, e427_authority as math, e434_integrated as ops
from rc5.english_native import nominal
from rc5.e440_review import review
from rc5.e433_certification_intake import digest

# Explicit immediate forms only; no schedule, condition, custody transfer, or
# ambiguous English 'send' is silently lowered to the older operation profile.
# Fully specified controlled English forms; natural "send" is NOT mapped
# to simulated delivery, since share/transfer remain competing meanings.
OPERAND=r'(?:-?\d{1,30}|result of step [1-9][0-9]?)'
MATH=re.compile(r'Have (.+?) calculate (.+?): (add|subtract|multiply|divide|power) ('+OPERAND+r') and ('+OPERAND+r')\.')
DIRECT=re.compile(r'Have (.+?) (read|approve|uppercase) (.+?) now\.')
DELIVER=re.compile(r'Have (.+?) deliver (.+?) to (.+?) now\.')
RECEIVE=re.compile(r'Have (.+?) receive (.+?) from step ([1-9][0-9]?) now\.')
REPLACE=re.compile(r'Have (.+?) replace (.+?) content with "([^"\\\r\n]{1,1024})" now\.')
VERB={'calculate':'gaṇayati','read':'paṭhati','approve':'anumodayati','send':'preṣayati','receive':'labhayati','modify':'badalayati','transform':'parivartayati'}

def require(v,m):
    if not v: raise ValueError(m)

def _native_math(packet):
    """Retain complete native program, including branch and dependency expressions.
    Cross-check the old executable profile against the current P5.21 review.
    """
    x=dict(deepcopy(packet['context']),source=packet['source'])
    lines=[]
    for line in x['source'].splitlines():
        m=re.fullmatch(r'(e[0-9]+: .+) :: (.+)\.',line)
        require(m is not None,'each computation event needs an expression')
        lines.append(m[1]+'.')
    y=dict(deepcopy(x),source='\n'.join(lines));r=review(y)
    out=dict(route='math',review=r,native=y,execution_input=x,authorized=False,packet_digest=digest(packet),ready=False)
    if r['status']!='single' or len(r['candidates'])!=1:return out
    row=r['candidates'][0]
    if any(q['disposition']!='review_ready' for q in row['reviews']):return out
    compiled=math.c.plan(x)
    require([v[0] for v in compiled[0][1].values()]==row['events'],'execution/review meaning mismatch')
    require(all(v[1]['disposition']=='review_ready' for v in compiled[0][1].values()),'execution readiness mismatch')
    out['ready']=True;return out


def _english_steps(s):
    """Return exact parsed source steps, or None; do not silently drop clauses."""
    parts=re.split(r'(?<=\.) Then have ',s)
    if not 1<=len(parts)<=32:return None
    out=[]
    for i,part in enumerate(parts,1):
        t=part if i==1 else 'Have '+part
        m=MATH.fullmatch(t)
        if m:
            actor,obj,operator,a,b=m.groups();refs=[]
            def operand(v):
                if v.startswith('result of step '):
                    k=int(v.split()[-1]);require(1<=k<i,'forward or self result reference');refs.append(k);return '@e'+str(k)
                return str(int(v))
            expr=f'({operator} {operand(a)} {operand(b)})'
            # The explicit Then must be enforced by a dependency, never dropped.
            require(i==1 or i-1 in refs,'then requires a result of the preceding step')
            out.append(dict(predicate='calculate',names={'actor':actor,'object':obj},expression=expr,payload={}));continue
        m=DIRECT.fullmatch(t)
        if m:
            actor,pred,obj=m.groups();payload={'operation':'uppercase'} if pred=='uppercase' else {}
            out.append(dict(predicate='transform' if pred=='uppercase' else pred,names={'actor':actor,'object':obj},payload=payload));continue
        m=DELIVER.fullmatch(t)
        if m:
            actor,obj,recipient=m.groups();out.append(dict(predicate='send',names={'actor':actor,'object':obj,'recipient':recipient},payload={}));continue
        m=RECEIVE.fullmatch(t)
        if m:
            actor,obj,k=m.groups();k=int(k);require(1<=k<i,'invalid delivery reference')
            out.append(dict(predicate='receive',names={'actor':actor,'object':obj},payload={'delivery_from':k-1}));continue
        m=REPLACE.fullmatch(t)
        if m:
            actor,obj,text=m.groups();out.append(dict(predicate='modify',names={'actor':actor,'object':obj},payload={'text':text}));continue
        return None
    require(all('expression' in r for r in out) or all('expression' not in r for r in out),'mixed math/operation sequence unsupported')
    return out


def _english_execution(packet,steps):
    ctx=packet['context'];require(not ctx.get('metadata') and not ctx.get('deadlines'),'explicit immediate route cannot discard external constraints')
    x={k:deepcopy(ctx[k]) for k in ('entities','predicates','lexicon')};x.update(metadata={},deadlines={},facts=deepcopy(ctx.get('facts',{})),member_facts=deepcopy(ctx.get('member_facts',{})),receipts=deepcopy(ctx.get('receipts',{})),now=ctx.get('now'))
    lines=[];wanted=[]
    for i,step in enumerate(steps,1):
        words=[];choices=[]
        for role,text in step['names'].items():
            word,b,modifier=nominal(text,role,ctx);require('allowed' in b and not modifier,'explicit unmodified identities required');words.append(word);choices.append(sorted(b['allowed']))
        label='e'+str(i);lines.append(f'{label}: '+ ' '.join(words+[VERB[step['predicate']]])+'.');wanted.append(set(product(*choices)))
    x['source']='\n'.join(lines);r=review(x);route='math' if 'expression' in steps[0] else 'operation'
    out=dict(route=route,review=r,native=x,authorized=False,packet_digest=digest(packet),ready=False)
    # Complete exact role correspondence, not merely a single matching parse.
    # Explicit independently named roles imply a Cartesian candidate set.
    count=1
    for w in wanted:count*=len(w)
    require(count<=256,'candidate budget')
    actual=set()
    for c in r['candidates']:
        require(len(c['events'])==len(steps),'event count');key=[]
        for i,(e,step) in enumerate(zip(c['events'],steps)):
            roles=e['roles'];require(e['label']=='e'+str(i+1) and e['predicate']==step['predicate'] and set(roles)==set(step['names']) and all(len(v)==1 for v in roles.values()),'frame mismatch')
            key.append(tuple(tuple(roles[k][0]) for k in step['names']))
        actual.add(tuple(key))
    require(actual==set(product(*wanted)),'native/English identity coverage mismatch')
    if len(r['candidates'])!=1 or any(q['disposition']!='review_ready' for q in r['candidates'][0]['reviews']):return out
    row=r['candidates'][0]
    if route=='math':
        native=dict(deepcopy(x),source='\n'.join(line[:-1]+' :: '+step['expression']+'.' for line,step in zip(lines,steps)))
        compiled=math.c.plan(native);require([v[0] for v in compiled[0][1].values()]==row['events'],'execution/review meaning mismatch');out['execution_input']=native
    else:
        plan=[]
        for line,step,e in zip(lines,steps,row['events']):
            native=dict(deepcopy(x),source=line);require(ops.op.derive(native)==e,'single-step operation changes meaning')
            payload=step['payload']
            if 'delivery_from' in payload:
                prior=row['events'][payload['delivery_from']];require(prior['predicate']=='send' and prior['roles']['recipient']==e['roles']['actor'] and prior['roles']['object']==e['roles']['object'],'delivery identity mismatch')
            plan.append(dict(kind='direct',input=native,payload=payload))
        out['execution_plan']=plan
    out['ready']=True;return out


def prepare(packet):
    """One entry point: controlled execution where exact, otherwise review only.
    No unsupported or partly lowered instruction authorizes execution.
    """
    require(type(packet) is dict and set(packet)=={'language','source','context'},'packet contract')
    s=packet['source'];ctx=packet['context'];require(type(s) is str and 0<len(s)<=16384 and type(ctx) is dict,'source/context contract')
    try:
        if packet['language']=='native' and ' :: ' in s:return _native_math(packet)
        steps=_english_steps(s) if packet['language']=='english' else None
        if steps:return _english_execution(packet,steps)
        return {'route':'communication','review':g.evaluate(packet),'authorized':False}
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,RecursionError) as exc:
        return dict(route='hold',reason=str(exc),authorized=False,ready=False,packet_digest=digest(packet))

def executable(packet,session,head):
    require(isinstance(session,str) and session and isinstance(head,str) and head,'trusted session/head required')
    p=prepare(packet);require(p.get('ready') is True,'unique review-ready execution route required')
    # Bind original English, context, reviewed semantics and expression to the
    # actual inherited permits through the head (math) or run identifier (ops).
    binding=digest({'session':session,'head':head,'packet':packet,'prepared':p})
    x=deepcopy(p['native'])
    if p['route']=='math':
        if 'execution_input' in p:x=deepcopy(p['execution_input'])
        else:x['source']=x['source'][:-1]+' :: '+p['expression']+'.'
        return p['route'],x,binding
    return p['route'],deepcopy(p['execution_plan']),binding

def execute(packet,session,head,ledger,authorize,controller_pub,result_key,workflow_key,*,now=None):
    route,x,b=executable(packet,session,head)
    if route=='math':return math.execute(x,session,b,authorize,controller_pub,result_key,workflow_key,ledger)
    require(type(now) is int and now>=0,'trusted simulator clock required')
    return ledger.run(b[:32],x,now,authorize,controller_pub,result_key,workflow_key)

def verify(record,packet,session,head,ledger,controller_pub,result_pub,workflow_pub,*,checkpoint=None,now=None):
    try:
        route,x,b=executable(packet,session,head)
        if route=='math':return math.verify(record,x,session,b,controller_pub,result_pub,workflow_pub,ledger)
        require(checkpoint is not None and type(now) is int,'trusted checkpoint and clock required')
        return record['body']['plan']==ops.w.digest(x) and record['body']['time']==now and ledger.audit(controller_pub,result_pub,workflow_pub,checkpoint).get(b[:32])==record
    except (ValueError,TypeError,KeyError,AttributeError):return False

from rc5.e445_clarification import clarify
