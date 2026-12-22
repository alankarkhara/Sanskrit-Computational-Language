"""Typed source-fixture translation, CERT33.

No arbitrary Rust execution, expected-form substitution, or constraint dropping.
Only immutable literal bindings, recognized constructors and audited helper
signatures are accepted. Ignored upstream tests are a separate forced stratum.
"""
from collections import Counter
from pathlib import Path
import argparse
import json
import re
from rc6.kashika_cert import scan, split, call, literal, array, enum, stripref, TIN, LA, SAN
from rc6.kashika_cert3 import ROOTS
from rc6.bridge_translate32 import atom, exp

class Translator:
    """One function's immutable bindings and explicitly imported affix names."""
    def __init__(self, file, env, krt_names=(), krt_glob=False):
        self.file, self.env = file, env
        self.krt_names, self.krt_glob = set(krt_names), krt_glob

    def resolve(self, xs, depth=0):
        """Dereference literal names only; reject cycles and depth overflow."""
        xs = stripref(xs)
        if depth > 12:
            raise ValueError("reference depth")
        if len(xs) == 1 and xs[0] in self.env:
            return self.resolve(self.env[xs[0]], depth+1)
        return xs

    def e(self, xs):
        return atom(enum(self.resolve(xs)))

    def krt(self, xs):
        xs = self.resolve(xs)
        if xs[:2] == ['Unadi','::']:
            return 'uRAdi:' + self.e(xs)
        if xs[:2] == ['Krt','::'] or (self.file=='kashika_3_3.rs' and xs[:2]==['K','::']):
            return self.e(xs)
        if len(xs)==1 and (xs[0] in self.krt_names or self.krt_glob):
            return self.e(xs)
        raise ValueError("unbound krt")

    def taddhita(self, xs):
        xs = self.resolve(xs)
        if xs[:2] != ['T','::']:
            raise ValueError("unbound taddhita")
        return self.e(xs)

    def root(self, xs, prefixes=(), sanadi=(), depth=0):
        """Preserve nominal-root sanadi choice and literal root antargana."""
        if depth > 12:
            raise ValueError("root depth")
        xs = self.resolve(xs)
        if self.file=='kashika_3_1.rs' and xs[:2]==['sanadi','('] and xs[-1]==')':
            a=split(xs[2:-1])
            if len(a)!=2:raise ValueError('sanadi arity')
            xs=['Dhatu','::','nama','(',*a[0],',','Some','(',*a[1],')',')']
        if xs[:4]==['Dhatu','::','nama','('] and xs[-1]==')':
            a = split(xs[4:-1])
            if len(a)!=2:
                raise ValueError("nama arity")
            base = self.stem(a[0], depth+1)
            opt = a[1]
            if opt==['None']:
                suffix=''
            elif opt[:2]==['Some','('] and opt[-1]==')' and enum(opt[2:-1]) in ('kAmyac','kyaN','kyac','Ric'):
                suffix=' '+self.e(opt[2:-1])
            else:
                raise ValueError("unrecognized nama option")
            base = f'(:nAmaDAtu {base}{suffix}'
        else:
            n,a=call(xs)
            if n in SAN and len(a)==1:
                # Nested sanadi order follows construction order.
                return self.root(a[0],prefixes,tuple(SAN[n])+tuple(sanadi),depth+1)
            if n in ROOTS and len(a)==2:
                base=f'(:DAtu ({atom(literal(a[0]))} {self.e(a[1])}) (vyatyAsa)'
                if ROOTS[n]:
                    base+=f' (antargana {ROOTS[n]})'
            elif n in self.env:
                # Pure one-argument root constructor closure with fixed gana.
                c=self.env[n]
                if len(a)!=1 or len(c)!=9 or c[:1]!=['|'] or c[2:3]!=['|'] or c[3] not in ROOTS or c[4:6]!=['(',c[1]] or c[6]!=',' or c[8]!=')':
                    raise ValueError("unreviewed closure")
                return self.root([c[3],'(',*a[0],',',c[7],')'],prefixes,sanadi,depth+1)
            else:
                raise ValueError("unsupported root constructor")
        if prefixes:
            base+=' (upasarga '+' '.join(atom(p) for p in prefixes)+')'
        if sanadi:
            base+=' (sanAdi '+' '.join(atom(s) for s in sanadi)+')'
        return base+')'

    def sup(self,x,case='Prathama',num='Eka',gender='Pum',depth=0):
        return f'(:sup {self.stem(x,depth+1)} {gender} {case} {num})'

    def compound(self,n,a,depth=0):
        """Translate exact Samasa constructor types and member inflections."""
        if depth>12:
            raise ValueError("compound depth")
        if n=='dvigu' and len(a)==3 and a[2] in (['true'],['false']):
            kind='samAhAradvigu' if a[2]==['true'] else 'dvigu'
            p=[self.sup(x,depth=depth) for x in a[:2]]
        elif n=='karmadharaya' and len(a)==2:
            kind='karmaDAraya'; p=[self.sup(x,depth=depth) for x in a]
        elif n=='tatpurusha' and len(a)==3:
            kind='tatpuruza';p=[self.sup(a[0],case=self.e(a[2]),depth=depth),self.sup(a[1],depth=depth)]
        elif n=='bahuvrihi' and len(a)==3 and a[2] in (['true'],['false']):
            kind='bahuvrIhi';p=[self.sup(x,num='Eka' if a[2]==['true'] else 'Bahu',depth=depth) for x in a[:2]]
        elif n=='avyaya_tatpurusha' and len(a)==2:
            kind='tatpuruza';p=[f'(:avyaya {atom(literal(self.resolve(a[0])))})',self.sup(a[1],depth=depth)]
        else:
            raise ValueError("unsupported compound constructor")
        return f'(:samAsa {kind} '+ ' '.join(p)+')'

    def stem(self,xs,depth=0):
        """Encode nested morphology; never erase required text constraints."""
        if depth>12:
            raise ValueError("stem depth")
        xs=self.resolve(xs)
        if len(xs)==1:
            return f'(:prAtipadika {atom(literal(xs))})'
        n,a=call(xs)
        if (n in ('nyap','phit') or n=='p' and self.file in ('kashika_1_4.rs','kashika_3_1.rs')) and len(a)==1:
            return f'(:{"nyAp" if n=="nyap" else "prAtipadika"} {atom(literal(a[0]))})'
        if n=='krdanta' and len(a)==3:
            return f'(:kft {self.root(a[1],array(a[0]),depth=depth+1)} {self.krt(a[2])})'
        if n=='taddhitanta' and len(a)==2:
            return f'(:tadDita {self.stem(a[0],depth+1)} {self.taddhita(a[1])})'
        if n=='upapada_krdanta' and len(a)==4:
            return f'(:kft {self.root(a[2],array(a[1]),depth=depth+1)} {self.krt(a[3])} (upapada {self.sup(a[0],depth=depth)}))'
        return self.compound(n,a,depth+1)

    def request(self,n,a):
        """Return (closed native request, expected set); no backend access."""
        if n in ('assert_has_san_tip','assert_has_san_ta') and self.file=='kashika_7_2.rs' and len(a)==3:
            n='assert_has_'+n.split('_')[-1];a=[a[0],['san','(',*a[1],')'],['Lat'],a[2]]
        if n=='assert_has_kvasu_su' and self.file=='kashika_7_2.rs' and len(a)==2:
            n='assert_has_sup_1s';a=[['krdanta','(','[',']',',',*a[0],',','Krt','::','kvasu',')'],['Pum'],a[1]]
        if n in ('assert_has_pum','assert_has_stri') and self.file=='kashika_4_1.rs' and len(a)==2:
            n,a='assert_has_sup_1s',[a[0],['Stri' if n.endswith('stri') else 'Pum'],a[1]]
        k=n.removeprefix('assert_has_')
        if k in TIN or k in LA:
            if len(a)!=(4 if k in TIN else 3):
                raise ValueError("tin arity")
            r=TIN[k] if k in TIN else dict(prayoga='Kartari',purusha='Prathama',vacana='Eka')
            l=self.e(a[2]) if k in TIN else LA[k]
            v={'Kartari':'kartari','Karmani':'karmaRi','Bhave':'BAve'}[r['prayoga']]
            q=dict(mode='tinanta',expression=f'(tiN {self.root(a[1],array(a[0]))} ({l} {v} {r["purusha"]} {r["vacana"]}))')
            if 'dhatu_pada' in r:q['dhatu_pada']=r['dhatu_pada']
        elif re.fullmatch(r'sup_[1-7s][sdp]',k) and len(a)==3:
            case=dict(zip('1234567s','Prathama Dvitiya Trtiya Caturthi Panchami Sasthi Saptami Sambodhana'.split()))[k[-2]]
            num=dict(zip('sdp',('Eka','Dvi','Bahu')))[k[-1]]
            q=dict(mode='subanta',expression=self.sup(a[0],case,num,self.e(a[1])).replace('(:sup','(sup',1))
        elif k in ('krdanta','artha_krdanta','upapada_krdanta','vibhakti_upapada_krdanta'):
            ix={'krdanta':(0,1,2,4),'artha_krdanta':(0,1,3,5),'upapada_krdanta':(1,2,3,5),'vibhakti_upapada_krdanta':(2,3,4,6)}[k]
            if len(a)!=ix[3]:raise ValueError("krt arity")
            opt=''
            if k=='artha_krdanta':opt=f' (arTa {self.e(a[2])})'
            if 'upapada' in k:opt=f' (upapada {self.sup(a[0],self.e(a[1]) if k.startswith("vibhakti") else "Prathama")})'
            q=dict(mode='krdanta',expression=f'(kft {self.root(a[ix[1]],array(a[ix[0]]))} {self.krt(a[ix[2]])}{opt})')
        elif k in ('taddhita','artha_taddhita') and len(a)==(3 if k=='taddhita' else 4):
            opt=f' (arTa {self.e(a[1])})' if k=='artha_taddhita' else ''
            q=dict(mode='taddhita',expression=f'(tadDita {self.stem(a[0])} {self.taddhita(a[-2])}{opt})')
        elif k=='samasas' and len(a)==2:
            c=self.resolve(a[0]); name,args=call(c);q=dict(mode='samasa',expression=self.compound(name,args).replace('(:samAsa','(samAsa',1))
        elif k in ('artha_tatpurusha','artha_bahuvrihi','bahuvrihi_no_kap'):
            if k=='artha_tatpurusha' and len(a)==5:
                c=self.compound('tatpurusha',a[:3]);artha=self.e(a[3])
            elif k=='artha_bahuvrihi' and len(a)==4:
                c=self.compound('bahuvrihi',[*a[:2],['false']]);artha=self.e(a[2])
            elif k=='bahuvrihi_no_kap' and len(a)==3:
                c=self.compound('bahuvrihi',[*a[:2],['false']]);artha='Samjnayam'
            else:raise ValueError("samasa arity")
            q=dict(mode='samasa',expression=c[:-1].replace('(:samAsa','(samAsa',1)+f' (arTa {artha}))')
        elif k in ('bahuvrihi','karmadharaya','dvitiya_tatpurusha','trtiya_tatpurusha','caturthi_tatpurusha','panchami_tatpurusha','sasthi_tatpurusha','saptami_tatpurusha','misc_tatpurusha','avyaya_tatpurusha','avyayibhava','avyaya_kevala') and len(a)==3:
            if k=='bahuvrihi':c=self.compound(k,[*a[:2],['false']])
            elif k in ('karmadharaya','avyaya_tatpurusha'):c=self.compound(k,a[:2])
            elif k in ('avyayibhava','avyaya_kevala'):
                c=f'(:samAsa {"avyayIBAva" if k=="avyayibhava" else "kevala"} (:avyaya {atom(literal(self.resolve(a[0])))}) {self.sup(a[1])})'
            else:
                case={'dvitiya':'Dvitiya','trtiya':'Trtiya','caturthi':'Caturthi','panchami':'Panchami','sasthi':'Sasthi','saptami':'Saptami','misc':'Sasthi'}[k.split('_')[0]]
                c=self.compound('tatpurusha',[*a[:2],[case]])
            q=dict(mode='samasa',expression=c.replace('(:samAsa','(samAsa',1))
        else:
            raise ValueError("unsupported helper")
        return q,exp(a[-1])

def key(r):
    return tuple(r[k] for k in ('file','line','function','helper'))

def translate(source, previous, include_ignored=False):
    """Only source rows previously untranslated; ignored rows stay labelled."""
    pending={key(r):r for r in previous if not r.get('request')}
    output=[]; rejected=Counter()
    for path in sorted(Path(source).glob('kashika_*.rs')):
        raw=path.read_text()
        for label,fn,body,ignored in scan(path):
            # Only explicit #[ignore] is eligible for the forced stratum.
            m=re.search(r'((?:#\[[^\]]+\]\s*)+)fn\s+'+re.escape(fn)+r'\s*\(',raw)
            if not m or '#[test]' not in m[1] or 'cfg' in m[1] or 'should_panic' in m[1]:continue
            forced='#[ignore]' in m[1]
            if forced and not include_ignored:continue
            if ignored and not forced:continue
            ignored=forced
            try:stmts=split([x for x,_ in body],';')
            except ValueError:continue
            env={};names=set();glob=False;safe=True;offset=0
            for s in stmts:
                line=body[offset][1];offset+=len(s)+1
                if s[:1]==['use']:
                    if s==['use','Krt','::','*']:glob=True
                    elif s[:4]==['use','Krt','::','{'] and s[-1]=='}' and all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',x) or x==',' for x in s[4:-1]):names.update(x for x in s[4:-1] if x!=',')
                    elif s in (['use','vidyut_prakriya','::','args','::','TaddhitaArtha','::','*'],['use','vidyut_prakriya','::','args','::','KrtArtha','::','*'],['use','SamasaArtha','::','*']):pass
                    else:safe=False
                    continue
                if s[:1]==['let']:
                    if len(s)>3 and re.fullmatch(r'\w+',s[1]) and s[2]=='=' and s[1] not in env:
                        env[s[1]]=s[3:]
                    else:safe=False
                    continue
                try:n,a=call(s)
                except ValueError:safe=False;continue
                if not n.startswith('assert_'):safe=False;continue
                k=(path.name,line,fn,n)
                if k not in pending or not safe:continue
                try:
                    q,e=Translator(path.name,env,names,glob).request(n,a)
                    output.append(dict(pending[k],request=q,expected=e,status='translated_cert33',source_ignored=ignored))
                except (ValueError,KeyError,TypeError) as exc:rejected[str(exc)]+=1
    return output,dict(rejected)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('prior');p.add_argument('out');p.add_argument('--include-ignored',action='store_true');args=p.parse_args()
    rows,rejected=translate(args.source,json.load(open(args.prior)),args.include_ignored)
    Path(args.out).write_text(json.dumps(rows,indent=2)+'\n')
    print(json.dumps(dict(translated=len(rows),ignored=sum(r['source_ignored'] for r in rows),rejected=rejected),indent=2))
if __name__=='__main__':main()
