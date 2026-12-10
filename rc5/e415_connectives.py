"""P5.5 controlled IAST connectives over P5.4, not free Sanskrit syntax."""
import re
from copy import deepcopy
from rc5.e414_quantified import unpack, derive, review_quantified, ID, ROLES, Graph, digest, canonical, sign, signature_ok, strict_json
PROFILE='P5.5'
# SCL operator vocabulary; typed identifiers are not Sanskrit inflections.
ROLE={'kartā':'actor','karma':'object','sampradāna':'recipient','karaṇa':'instrument','adhikaraṇa':'location','apādāna':'source'}

def condition(text, depth=0):
    if depth>8: raise ValueError('condition depth')
    # Explicit parentheses and binary connectives, no implicit precedence.
    if text.startswith('na '): return {'not':condition(text[3:],depth+1)}
    if text.startswith('(') and text.endswith(')'):
        inner=text[1:-1]; level=0; splits=[]
        for i,c in enumerate(inner):
            if c=='(':level+=1
            elif c==')':level-=1
            if level<0:raise ValueError('parentheses')
            if level==0:
                for word,key in [(' ca ','all'),(' vā ','any')]:
                    if inner.startswith(word,i):splits.append((i,word,key))
        if level or len(splits)!=1:raise ValueError('explicit binary grouping required')
        i,w,k=splits[0];return {k:[condition(inner[:i],depth+1),condition(inner[i+len(w):],depth+1)]}
    m=re.fullmatch(rf'(sarve|kaścit) ({"|".join(ROLE)}) ({ID})',text)
    if m:
        q,r,f=m.groups();return {'forall' if q=='sarve' else 'exists':{'role':ROLE[r],'fact':f}}
    m=re.fullmatch(rf'({ID}) (sampanna|prārthita)',text)
    if m:return {'completed' if m[2]=='sampanna' else 'requested':m[1]}
    if re.fullmatch(ID,text):return {'fact':text}
    raise ValueError('condition syntax')

def lower(s):
    y=deepcopy(s); lines=[]; seen=set(); provenance=[]
    for line in s['source'].strip().splitlines():
        m=re.fullmatch(rf'({ID}): (.+)\.',line.strip())
        if not m:raise ValueError('event syntax')
        label,body=m.groups()
        if label in seen:raise ValueError('duplicate event')
        seen.add(label); meta=y['metadata'].get(label,{})
        if type(meta) is not dict:raise ValueError('metadata')
        meta=deepcopy(meta); extracted={}
        m=re.fullmatch(rf'(.+) yāvat ({ID})',body)
        if m:body=m[1];extracted['deadline']=m[2]
        if body.startswith('yadi '):
            parts=body[5:].split(' tarhi ')
            if len(parts)!=2:raise ValueError('conditional syntax')
            cond,body=parts;extracted['guard']=condition(cond)
        elif body.startswith('yadā '):
            m=re.fullmatch(rf'yadā ({ID}) (sampanna|prārthita) tadā (.+)',body)
            if not m:raise ValueError('temporal syntax')
            extracted['guard']={'completed' if m[2]=='sampanna' else 'requested':m[1]};body=m[3]
        for k,v in extracted.items():
            if k in meta and meta[k]!=v:raise ValueError('source/metadata conflict: '+k)
            meta[k]=v
        if meta:y['metadata'][label]=meta
        lines.append(f'{label}: {body}.');provenance.append({'label':label,'original':line.strip(),'clause':body,'extracted':extracted})
    y['source']='\n'.join(lines);return y,provenance

class NativeGraph(Graph):
    def evaluate(self,x):
        s,f,r,n=unpack(x)
        def compile_source():
            try:y,p=lower(s)
            except (ValueError,TypeError,RecursionError) as e:return {'status':'unsupported','reason':str(e),'candidates':[]},[]
            return derive(y),p
        d,p=self.node('connective_graph',s,compile_source)
        out=self.node('evidence',[d,f,r,n],lambda:review_quantified(d['candidates'],f,r,n))
        return dict(profile=PROFILE,status=d['status'],reason=d.get('reason'),source_derivation=p,candidates=out,authorized=False,executed=False)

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
