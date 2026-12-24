"""Closed source-bound bridge expansion on the reconciled CERT89 residue."""
import argparse,hashlib,json,re,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'research/rc6/cert89'))
from replay import Translator89
from rc6.bridge_translate87 import _tokens
from rc6.bridge_translate32 import atom,exp,extra
from rc6.kashika_cert import call,scan,split,literal,array,enum,stripref
from rc6.kashika_cert3 import ROOTS

BLOCKED_FILES={f'kashika_{a}_{b}.rs' for a,b in [(4,1),(4,2),(4,3),(4,4),(5,1),(5,2),(5,3)]}
SANADI={'san','Ric','yaN','yaNluk','kyac','kyaN','kAmyac'}

class Translator90(Translator89):
    def root(self,xs,prefixes=(),sanadi=(),depth=0):
        x=self.resolve(xs)
        if depth>12:raise ValueError('root depth')
        # Exact method calls on literal unmodified mula constructors or bindings.
        for i in range(1,len(x)-3):
            if x[i:i+3]==['.','with_sanadi','('] and x[-1]==')':
                base=x[:i]
                if base[-4:]==['.','clone','(',')']:base=base[:-4]
                base=self.resolve(base)
                n,a=call(base)
                if n not in ROOTS or n in self.env or len(a)!=2:raise ValueError('sanadi replacement needs plain mula')
                sa=stripref(x[i+3:-1])
                if sa[:1]!=['['] or sa[-1:]!=[']']:raise ValueError('sanadi array')
                parts=split(sa[1:-1])
                if any(len(p)!=3 or p[:2]!=['Sanadi','::'] or p[2] not in SANADI for p in parts):raise ValueError('unbound sanadi')
                return super().root(base,prefixes,tuple(p[2] for p in parts)+tuple(sanadi),depth+1)
            if x[i:i+3]==['.','with_artha','('] and x[-1]==')' and x[i+3:i+5]==['DhatuArtha','::'] and len(x[i+3:-1])==3:
                s=self.root(x[:i],prefixes,sanadi,depth+1)
                if not s.startswith('(:DAtu ') or ' (arTa ' in s:raise ValueError('invalid dhatu artha')
                return s[:-1]+f' (arTa {self.e(x[i+3:-1])}))'
        try:n,a=call(x)
        except ValueError:return super().root(x,prefixes,sanadi,depth)
        if n=='sanadi' and self.file=='kashika_3_1.rs' and n not in self.env and len(a)==2 and len(a[1])==1 and a[1][0] in SANADI and getattr(self,'sanadi_glob',False):
            return super().root(['sanadi','(',*a[0],',','Sanadi','::',a[1][0],')'],prefixes,sanadi,depth+1)
        if n=='nic_d' and self.file=='kashika_7_3.rs' and n not in self.env and len(a)==2 and not {'d','nic'}&self.env.keys():
            return super().root(['d','(',*a[0],',',*a[1],')'],prefixes,('Ric',)+tuple(sanadi),depth+1)
        if n in self.env and len(a)==2 and self.file=='kashika_6_1.rs' and self.env[n]==_tokens('|u, g| d(u, g).with_sanadi(&[Sanadi::Ric])') and 'd' not in self.env:
            return super().root(['d','(',*a[0],',',*a[1],')'],prefixes,('Ric',)+tuple(sanadi),depth+1)
        if n in self.env and len(a)==1 and self.file in ('kashika_6_1.rs','kashika_6_4.rs','kashika_7_2.rs'):
            for aff in [('san',),('yaN',),('Ric',),('Ric','Ric')]:
                pat='|d: &Dhatu| d.clone().with_sanadi(&['+', '.join('Sanadi::'+s for s in aff)+'])'
                if self.env[n]==_tokens(pat):
                    base=self.resolve(a[0])
                    h,v=call(base)
                    if h not in ROOTS or h in self.env or len(v)!=2:raise ValueError('closure replacement needs plain mula')
                    return super().root(base,prefixes,aff+tuple(sanadi),depth+1)
        return super().root(x,prefixes,sanadi,depth)

    def stem(self,xs,depth=0):
        x=self.resolve(xs)
        if depth>12:raise ValueError('stem depth')
        if x[-5:] in (['.','with_stri','(','true',')'],['.','with_stri','(','false',')']):
            base=self.stem(x[:-5],depth+1)
            if not base.startswith('(:samAsa ') or ' (strI ' in base:raise ValueError('compound stri only')
            return base[:-1]+f' (strI {x[-2]}))'
        try:n,a=call(x)
        except ValueError:return super().stem(x,depth)
        if n=='kd' and self.file=='kashika_5_1.rs' and len(a)==2 and self.env.get(n)==_tokens('|x, y| karmadharaya(x, y)') and 'karmadharaya' not in self.env:
            return self.compound('karmadharaya',a,depth+1)
        if n=='nan_tatpurusha' and self.file=='kashika_5_1.rs' and len(a)==1 and n not in self.env:
            return f'(:samAsa tatpuruza (:avyaya naY) {self.sup(a[0],depth=depth)})'
        return super().stem(x,depth)

    def request(self,n,a):
        if n in ('assert_has_sandhi','assert_has_vakya') and len(a)==3 and n not in self.env:
            def raw(x):
                x=self.resolve(x)
                if n=='assert_has_vakya':
                    if x[:4]!=['Pada','::','from_text','('] or x[-1]!=')':raise ValueError('typed Pada not raw')
                    x=x[4:-1]
                return literal(x)
            return dict(mode='sandhi',words=[raw(x) for x in a[:2]]),exp(a[-1])
        if n=='assert_blocked' and self.file in BLOCKED_FILES and len(a)==3 and n not in self.env:
            return super().request('assert_has_artha_taddhita',[*a,['&','[',']']])
        if n=='assert_no_aR' and self.file=='kashika_4_3.rs' and len(a)==2 and n not in self.env and 'assert_blocked' not in self.env:
            return super().request('assert_has_artha_taddhita',[*a,['T','::','aR'],['&','[',']']])
        if n=='assert_has_devata_aR' and self.file=='kashika_7_3.rs' and len(a)==3 and not {n,'devata_dvandva'}&self.env.keys():
            b='(:samAsa dvandva '+' '.join(self.sup(x) for x in a[:2])+')'
            return dict(mode='taddhita',expression=f'(tadDita {b} aR (arTa SaAsyaDevata))'),exp(a[-1])
        if n=='assert_has_pradi_tatpurusha' and self.file=='kashika_6_2.rs' and len(a)==4 and not {n,'get_tester'}&self.env.keys() and self.resolve(a[0])==['get_tester','(',')']:
            b=self.compound('avyaya_tatpurusha',a[1:3])
            return dict(mode='samasa',expression=b.replace('(:samAsa','(samAsa',1),svaras=True),exp(a[-1])
        if n in ('assert_has_bahuvrihi_of_no_kap','assert_has_avyaya_kevala_n') and n not in self.env:
            if n=='assert_has_bahuvrihi_of_no_kap' and len(a)==2:
                members=[f'(:avyaya {atom(x)})' if x in ('naY','iva') else self.sup(['"'+x+'"'],num='Bahu') for x in array(self.resolve(a[0]))]
                return dict(mode='samasa',expression='(samAsa bahuvrIhi '+' '.join(members)+' (arTa Samjnayam))'),exp(a[-1])
            if n=='assert_has_avyaya_kevala_n' and len(a)==3:
                members=[f'(:avyaya {atom(literal(self.resolve(a[0])))})']+[self.sup(['"'+x+'"']) for x in array(self.resolve(a[1]))]
                return dict(mode='samasa',expression='(samAsa kevala '+' '.join(members)+')'),exp(a[-1])
        if n=='assert_has_kta' and self.file=='kashika_7_2.rs' and len(a)==3 and self.env.get(n)==_tokens('|w, x, y| assert_has_krdanta(w, &x, Krt::kta, y)') and 'assert_has_krdanta' not in self.env:
            return super().request('assert_has_krdanta',[a[0],a[1],['Krt','::','kta'],a[2]])
        if n=='assert_has_san_lat' and self.file=='kashika_7_2.rs' and len(a)==3 and self.env.get(n)==_tokens('|u, gana, exp| { let dhatu = d(u, gana).with_sanadi(&[Sanadi::san]); assert_has_lat(&[], &dhatu, exp); }') and not {'d','assert_has_lat'}&self.env.keys():
            return super().request('assert_has_lat',[['[',']'],['d','(',*a[0],',',*a[1],')','.','with_sanadi','(','&','[','Sanadi','::','san',']',')'],a[2]])
        return super().request(n,a)

def census():
    source=ROOT/'rc6-native/scl-cert-runner/tests/kashika'
    manifest=json.loads((ROOT/'research/rc6/cert87/source-manifest.json').read_text())
    for f,d in manifest.items():
        if hashlib.sha256((ROOT/f).read_bytes()).hexdigest()!=d:raise ValueError('pinned source drift: '+f)
    inv=json.loads((ROOT/'research/rc6/cert89/inventory.json').read_text())['bridge']['residual']
    pending={(r['file'],r['current_line'],r['function'],r['helper']):r for r in inv}
    out=[]; reasons={}; safe_imports=[_tokens(s) for s in ('use vidyut_prakriya::args::TaddhitaArtha::*','use vidyut_prakriya::args::KrtArtha::*','use SamasaArtha::*','use TaddhitaArtha::*','use KrtArtha::*','use Sanadi::*')]
    for path in sorted(source.glob('kashika_*.rs')):
        raw=path.read_text()
        for label,fn,body,_ in scan(path):
            m=re.search(r'((?:#\[[^\]]+\]\s*)+)fn\s+'+re.escape(fn)+r'\s*\(',raw)
            if not m or '#[test]' not in m[1] or 'cfg' in m[1] or 'should_panic' in m[1]:continue
            ignored='#[ignore]' in m[1]
            try:stmts=split([x for x,_ in body],';')
            except ValueError:continue
            env={};names=set();glob=False;offset=0;safe=True;san_glob=False
            for s in stmts:
                line=body[offset][1];offset+=len(s)+1
                if s[:1]==['use']:
                    if s==['use','Krt','::','*']:glob=True
                    elif len(s)==4 and s[:3]==['use','Krt','::'] and re.fullmatch(r'[A-Za-z]\w*',s[3]):names.add(s[3])
                    elif s[:4]==['use','Krt','::','{'] and s[-1]=='}' and all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',x) or x==',' for x in s[4:-1]):names.update(x for x in s[4:-1] if x!=',')
                    elif s in safe_imports:
                        if s==_tokens('use Sanadi::*'):san_glob=True
                    else:safe=False
                    continue
                if s[:1]==['let']:
                    if len(s)>3 and re.fullmatch(r'\w+',s[1]) and s[2]=='=' and s[1] not in env:env[s[1]]=s[3:]
                    else:safe=False
                    continue
                try:n,a=call(s)
                except ValueError:safe=False;continue
                if not n.startswith('assert_'):safe=False;continue
                k=(path.name,line,fn,n)
                if k not in pending:continue
                if not safe:reasons[k]='unsafe preceding statement';continue
                try:
                    t=Translator90(path.name,env,names,glob);t.sanadi_glob=san_glob
                    q,e=t.request(n,a)
                except (ValueError,KeyError,TypeError) as exc:reasons[k]=str(exc);continue
                out.append(dict(pending[k],source_rule_id=label,source_ignored=ignored,request=q,expected=e,source_tokens=s))
    keys={(x['file'],x['current_line'],x['function'],x['helper']) for x in out}
    if len(keys)!=len(out):raise ValueError('duplicate')
    left=[dict(v,reason=reasons.get(k,'unparsed or unsupported scope')) for k,v in pending.items() if k not in keys]
    return out,left

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    out,left=census();Path(a.output).write_text(json.dumps(dict(rows=out,remaining=left),indent=2)+'\n')
    print(json.dumps(dict(translated=len(out),ignored=sum(r['source_ignored'] for r in out),remaining=len(left),reasons=Counter(x['reason'] for x in left),helpers=Counter(x['helper'] for x in out)),indent=2))
