"""Conservative extension of the inherited literal fixture translator.
Adds exact scoped imports and explicit raw Pada::from_text pairs only.
No dropping required surface constraints or inferred semantic values.
"""
from pathlib import Path
import json,re,sys
from rc6.kashika_cert import scan,split,call,literal,array,enum,stripref
from rc6.kashika_cert3 import LiteralBridge
B=LiteralBridge.__new__(LiteralBridge)
KRT_ALIASES=set()
def atom(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9_^~\\/'-]+",x):raise ValueError('nonliteral atom')
    return x
def root(r):
    x=r['literal_root'];opts=''
    if x['antargana']:opts+=' (antargana '+atom(x['antargana'])+')'
    if r.get('prefixes'):opts+=' (upasarga '+' '.join(map(atom,r['prefixes']))+')'
    if r.get('sanadi'):opts+=' (sanAdi '+' '.join(map(atom,r['sanadi']))+')'
    return '(:DAtu ('+atom(x['aupadeshika'])+' '+atom(x['gana'])+') (vyatyAsa)'+opts+')'
def stem(r):
    if 'stem_expr' in r:return expr(r['stem_expr'],True)
    return '(:'+('nyAp' if r['stem_kind']=='nyap' else 'prAtipadika')+' '+atom(r['stem'])+')'
def expr(r,nested=False):
    m=r['mode'];pre=':' if nested else ''
    if m=='tinanta':
        prayoga={'Kartari':'kartari','Karmani':'karmaRi','Bhave':'BAve'}[r['prayoga']]
        return f'({pre}tiN {root(r)} ({r["lakara"]} {prayoga} {r["purusha"]} {r["vacana"]}))'
    if m=='subanta':return f'({pre}sup {stem(r)} {r["linga"]} {r["vibhakti"]} {r["vacana"]})'
    if m=='krdanta':return f'({pre}kft {root(r)} {r["krt"]}' + (' (arTa '+r['artha']+')' if 'artha' in r else '')+(' (upapada '+r['upapada']+')' if 'upapada' in r else '')+')'
    if m=='taddhita':return f'({pre}tadDita {stem(r)} {r["taddhita"]}'+(' (arTa '+r['artha']+')' if 'artha' in r else '')+')'
    raise ValueError('unsupported mode')
def request(r):
    o=dict(mode=r['mode'],expression=expr(r))
    if 'dhatu_pada' in r:o['dhatu_pada']=r['dhatu_pada']
    return o
def krt(xs,filename):
    if len(xs)==1 and xs[0] in KRT_ALIASES:xs=['Krt','::',xs[0]]
    if xs[:2]==['Unadi','::']:return 'uRAdi:'+atom(enum(xs))
    if xs[:2]==['Krt','::'] or (filename=='kashika_3_3.rs' and xs[:2]==['K','::']):return atom(enum(xs))
    raise ValueError('unknown native Krt alias')
def exp(a):return sorted(set(x.replace(' ','') for x in array(a)))
def extra(name,args,env,file):
    def ev(a):
        seen=set()
        while len(a)==1 and a[0] in env:
            if a[0] in seen:raise ValueError('recursive variable')
            seen.add(a[0]);a=env[a[0]]
        return atom(enum(a))
    def s(a):return stem(B.stem(a,env))
    def pp(a,case='Prathama',num='Eka'):return f'(:sup {s(a)} Pum {case} {num})'
    def kr(pre,rt,aff,**opts):return request(dict(mode='krdanta',prefixes=array(pre),**B.root(rt,env),krt=krt(aff,file),**opts))
    if name=='assert_has_sandhi' and len(args)==3:return dict(mode='sandhi',words=[literal(x) for x in args[:2]]),exp(args[-1])
    if name=='assert_has_artha_taddhita' and len(args)==4 or name=='assert_blocked' and len(args)==3 and file=='kashika_4_1.rs':
        if args[2][:2]!=['T','::']:raise ValueError('unverified taddhita alias')
        q=request(dict(mode='taddhita',**B.stem(args[0],env),taddhita=atom(enum(args[2])),artha=ev(args[1])))
        return q,exp(args[-1]) if len(args)==4 else []
    if name=='assert_has_krdanta' and len(args)==4:return kr(*args[:3]),exp(args[-1])
    if name=='assert_krt_blocked' and len(args)==3 and file=='kashika_3_3.rs':return kr(*args),[]
    if name=='assert_has_bhave_krdanta' and len(args)==4 and file=='kashika_3_3.rs':return kr(*args[:3],artha='Bhava'),exp(args[-1])
    if name=='assert_has_artha_krdanta' and len(args)==5:return kr(args[0],args[1],args[3],artha=ev(args[2])),exp(args[-1])
    if name=='assert_has_upapada_krdanta' and len(args)==5:return kr(*args[1:4],upapada=pp(args[0])),exp(args[-1])
    if name=='assert_has_vibhakti_upapada_krdanta' and len(args)==6:return kr(*args[2:5],upapada=pp(args[0],atom(enum(args[1])))),exp(args[-1])
    samasa={'assert_has_bahuvrihi':('bahuvrIhi','Prathama','Bahu'),'assert_has_karmadharaya':('karmaDAraya','Prathama','Eka'),'assert_has_sasthi_tatpurusha':('tatpuruza','Sasthi','Eka'),'assert_has_dvitiya_tatpurusha':('tatpuruza','Dvitiya','Eka'),'assert_has_trtiya_tatpurusha':('tatpuruza','Trtiya','Eka'),'assert_has_caturthi_tatpurusha':('tatpuruza','Caturthi','Eka'),'assert_has_panchami_tatpurusha':('tatpuruza','Panchami','Eka'),'assert_has_saptami_tatpurusha':('tatpuruza','Saptami','Eka'),'assert_has_misc_tatpurusha':('tatpuruza','Sasthi','Eka')}
    if name in samasa and len(args)==3:
        kind,case,num=samasa[name]
        return dict(mode='samasa',expression=f'(samAsa {kind} {pp(args[0],case,num)} {pp(args[1],num=num)})'),exp(args[-1])
    if name in ('assert_has_dvandva','assert_has_samahara_dvandva') and len(args)==2:
        kind='dvandva' if name=='assert_has_dvandva' else 'samAhAradvandva'
        parts=' '.join(f'(:sup (:prAtipadika {atom(x)}) Pum Prathama Eka)' for x in array(args[0]))
        return dict(mode='samasa',expression=f'(samAsa {kind} {parts})'),exp(args[-1])
    if name in ('assert_has_avyayibhava','assert_has_avyaya_tatpurusha','assert_has_avyaya_kevala') and len(args)==3:
        kind={'assert_has_avyayibhava':'avyayIBAva','assert_has_avyaya_tatpurusha':'tatpuruza','assert_has_avyaya_kevala':'kevala'}[name]
        return dict(mode='samasa',expression=f'(samAsa {kind} (:avyaya {atom(literal(args[0]))}) {pp(args[1])})'),exp(args[-1])
    raise ValueError('unsupported literal helper')

def translate(source,old):
    key=lambda r:(r['file'],r['line'],r['function'],r['helper'])
    pending={key(r):r for r in old if r['status']=='not_translated'}
    output=[]
    for path in sorted(Path(source).glob('kashika_*.rs')):
      for label,fn,body,ignored in scan(path):
        if ignored:continue
        try:stmts=split([x for x,_ in body],';')
        except ValueError:continue
        env={};safe=True;offset=0;KRT_ALIASES.clear()
        for s in stmts:
          line=body[offset][1];offset+=len(s)+1
          if s[:1]==['use']:
            # Only pure local enum imports whose meanings are explicit.
            if s[:4]==['use','Krt','::','{'] and s[-1]=='}' and all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',x) or x==',' for x in s[4:-1]):
              KRT_ALIASES.update(x for x in s[4:-1] if x!=',')
            elif s==['use','vidyut_prakriya','::','args','::','TaddhitaArtha','::','*']:pass
            elif s==['use','vidyut_prakriya','::','args','::','KrtArtha','::','*']:pass
            else:safe=False
            continue
          if s[:1]==['let']:
            if len(s)>3 and re.fullmatch(r'\w+',s[1]) and s[2]=='=' and s[1] not in env:env[s[1]]=s[3:]
            else:safe=False
            continue
          try:name,args=call(s)
          except ValueError:safe=False;continue
          if not name.startswith('assert_'):safe=False;continue
          k=(path.name,line,fn,name)
          if not safe or k not in pending:continue
          try:
            if name=='assert_has_vakya' and len(args)==3:
              def raw(a):
                a=stripref(a);x=env[a[0]] if len(a)==1 and a[0] in env else a
                if x[:4]!=['Pada','::','from_text','('] or x[-1]!=')':raise ValueError('not raw Pada')
                return literal(x[4:-1])
              q,e=dict(mode='sandhi',words=[raw(a) for a in args[:2]]),exp(args[-1])
            else:
              try:q,e=extra(name,args,env,path.name)
              except (ValueError,KeyError,TypeError):
                if name=='assert_has_krdanta' and len(args)==4 and len(args[2])==1 and args[2][0] in KRT_ALIASES:
                  args=[args[0],args[1],['Krt','::',args[2][0]],args[3]]
                if name=='assert_has_stri' and path.name=='kashika_4_1.rs' and len(args)==2:
                  q,e=dict(mode='stri',expression='(strI '+stem(B.stem(args[0],env))+')'),exp(args[1])
                else:
                  r,e=B.request(name,args,env);q=request(r)
            output.append(dict(pending[k],request=q,expected=e,status='translated_cert32'))
          except (ValueError,KeyError,TypeError,AttributeError):pass
    return output
if __name__=='__main__':
    source,prior,out=sys.argv[1:];rows=json.load(open(prior));new=translate(source,rows)
    json.dump(new,open(out,'w'),ensure_ascii=False,indent=2);print(len(new))
