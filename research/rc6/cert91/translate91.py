"""Closed additive source translation. Reject ambiguous binding or unreviewed scopes."""
import argparse,hashlib,json,re,sys
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(HERE.parent/'cert90'))
from translate import Translator90, _tokens, atom, exp, call, scan, split, literal, array, stripref, SANADI
from rc6.kashika_cert3 import ROOTS

class Translator91(Translator90):
    def resolve(self,xs,depth=0):
        xs=stripref(xs)
        if xs[-4:]==['.','clone','(',')']:xs=xs[:-4]
        return super().resolve(xs,depth)
    def krt(self,xs):
        x=self.resolve(xs)
        if len(x)==1 and x[0] in getattr(self,'unadi_names',set()):
            return super().krt(['Unadi','::',x[0]])
        return super().krt(x)
    def root(self,xs,prefixes=(),sanadi=(),depth=0):
        x=self.resolve(xs)
        try:n,a=call(x)
        except ValueError:return super().root(x,prefixes,sanadi,depth)
        if n in self.env and self.env[n]==['d_ghatadi'] and len(a)==2 and 'd_ghatadi' not in self.env:
            return super().root(['d_ghatadi','(',*a[0],',',*a[1],')'],prefixes,sanadi,depth+1)
        if self.file=='kashika_7_4.rs' and n=='kyac' and self.env.get(n)==_tokens('|prati| sanadi(phit(prati), Sanadi::kyac)') and len(a)==1 and not {'sanadi','phit'}&self.env.keys():
            return super().root(_tokens('Dhatu::nama(')+['phit','(',*a[0],')',',','Some','(','Sanadi','::','kyac',')',')'],prefixes,sanadi,depth+1)
        if n in self.env and len(a)==1 and self.file=='kashika_8_2.rs' and self.env[n]==_tokens('|text: &str| Dhatu::nama(phit(text), Some(Sanadi::Ric))') and 'phit' not in self.env:
            return super().root(_tokens('Dhatu::nama(')+['phit','(',*a[0],')',',','Some','(','Sanadi','::','Ric',')',')'],prefixes,sanadi,depth+1)
        if n in self.env and len(a)==2 and self.file=='kashika_7_3.rs' and self.env[n]==_tokens('|u, g| yan_luk(&d(u, g))') and not {'yan_luk','d'}&self.env.keys():
            return super().root(['d','(',*a[0],',',*a[1],')'],prefixes,('yaNluk',)+tuple(sanadi),depth+1)
        return super().root(x,prefixes,sanadi,depth)
    def stem(self,xs,depth=0):
        if depth>12:raise ValueError('stem depth')
        x=self.resolve(xs)
        if x[:4]==['Pratipadika','::','from','('] and x[-1]==')':return self.stem(x[4:-1],depth+1)
        if x[:4]==['vidyut_prakriya','::','args','::']:x=x[4:]
        if x[:3] in (['Pratipadika','::','avyaya'],['Pratipadika','::','basic']) and x[3:4]==['('] and x[-1]==')':
            v=x[4:-1]
            for suffix in ('.try_into().unwrap()','.try_into().expect("ok")'):
                t=_tokens(suffix)
                if v[-len(t):]==t:v=v[:-len(t)];break
            if v[:4]==['Slp1String','::','from','('] and v[-6:]==_tokens(').expect("ok")'):v=v[4:-6]
            return f'(:{"avyaya" if x[2]=="avyaya" else "prAtipadika"} {atom(literal(v))})'
        if x[:4]==['Samasa','::','builder','('] and x[4:]==[')']:raise ValueError('empty builder')
        if x[:5]==['Samasa','::','builder','(',')']:
            pref=_tokens('Samasa::builder().padas(vec![')
            if x[:len(pref)]!=pref:raise ValueError('unreviewed samasa builder')
            tail=_tokens(']).samasa_type(SamasaType::')
            positions=[i for i in range(len(pref),len(x)) if x[i:i+len(tail)]==tail]
            if len(positions)!=1:raise ValueError('unreviewed samasa builder')
            i=positions[0];j=i+len(tail)
            typ={'Avyayibhava':'avyayIBAva','Tatpurusha':'tatpuruza','Bahuvrihi':'bahuvrIhi','Karmadharaya':'karmaDAraya'}.get(x[j])
            if not typ or x[j+1:]!=_tokens(').build().unwrap()'):raise ValueError('unreviewed builder tail')
            return f'(:samAsa {typ} '+' '.join(self.member(a,depth+1) for a in split(x[len(pref):i]))+')'
        try:n,a=call(x)
        except ValueError:return super().stem(x,depth)
        if n=='avyaya' and self.file in ('kashika_3_4.rs','kashika_7_1.rs') and len(a)==1 and n not in self.env:
            return f'(:avyaya {atom(literal(self.resolve(a[0])))})'
        if n=='k' and self.file=='kashika_8_2.rs' and self.env.get(n)==['krdanta'] and 'krdanta' not in self.env and len(a)==3:
            return super().stem(['krdanta','(',*sum((v+[','] for v in a),[])[:-1],')'],depth)
        if n=='karmadharaya_bahu' and self.file=='kashika_6_4.rs' and len(a)==1 and n not in self.env:
            return self.compound('karmadharaya',[['"bahu"'],a[0]],depth+1)
        if n=='basic' and self.file=='kashika_2_2.rs' and len(a)==1 and n not in self.env:
            return f'(:prAtipadika {atom(literal(self.resolve(a[0])))})'
        if n=='phit' and len(a)==1 and n not in self.env:return f'(:prAtipadika {atom(literal(self.resolve(a[0])))})'
        if self.file=='kashika_4_1.rs' and n=='stri' and len(a)==2 and self.env.get(n)==_tokens('|x: &str, y: &str| dvigu(x, y, true).with_stri(true)') and 'dvigu' not in self.env:
            return self.compound('dvigu',[*a,['true']],depth+1)[:-1]+' (strI true))'
        if n=='upa_krt' and getattr(self,'upa_alias',False) and len(a)==4 and n not in self.env:
            return super().stem(['upapada_krdanta','(',*sum((v+[','] for v in a),[])[:-1],')'],depth)
        if self.file=='kashika_3_3.rs' and n=='create_lrt_sat' and len(a)==3 and self.env.get(n)==_tokens('|text, dhatu: &Dhatu, krt: BaseKrt| { Krdanta::builder().lakara(Lrt).dhatu(dhatu.clone()).krt(krt).require(text).build().unwrap() }'):
            return f'(:kft {self.root(a[1])} {self.krt(a[2])} (lakAra Lrt) (require {atom(literal(self.resolve(a[0])))}))'
        return super().stem(x,depth)
    def sup(self,x,case='Prathama',num='Eka',gender='Pum',depth=0):
        stem=self.stem(x,depth+1)
        marker=' source-subanta' if stem.startswith('(:avyaya ') else ''
        return f'(:sup {stem} {gender} {case} {num}{marker})'
    def pada(self,x,depth=0):
        x=self.resolve(x)
        for name,head in [('from_text','source-text'),('nipata','source-nipata')]:
            if x[:4]==['Pada','::',name,'('] and x[-1]==')':
                return f'(:{head} {atom(literal(self.resolve(x[4:-1])))})'
        if x[-4:]==['.','into','(',')']:x=x[:-4]
        if x[:4]==['Subanta','::','new','('] and x[-1]==')':
            a=split(x[4:-1])
            if len(a)!=4:raise ValueError('subanta arity')
            return self.sup(a[0],self.e(a[2]),self.e(a[3]),self.e(a[1]),depth)
        n,a=call(x)
        if self.env.get(n)==['Pada','::','from_text'] and len(a)==1:
            return f'(:source-text {atom(literal(self.resolve(a[0])))})'
        if n not in self.env and re.fullmatch('sup_[1-7][sdp]',n) and len(a)==3:
            literal(self.resolve(a[0])) # upstream label is unused
            return self.sup(a[1],dict(zip('1234567','Prathama Dvitiya Trtiya Caturthi Panchami Sasthi Saptami'.split()))[n[-2]],dict(zip('sdp',('Eka','Dvi','Bahu')))[n[-1]],self.e(a[2]),depth)
        raise ValueError('unreviewed typed Pada')
    def member(self,x,depth):
        x=self.resolve(x)
        if x[:4]==['Subanta','::','avyaya','('] and x[-1]==')':
            return f'(:sup {self.stem(x[4:-1],depth+1)} source-avyaya)'
        if x[:4]==['Subanta','::','new','('] and x[-1]==')':
            a=split(x[4:-1])
            if len(a)!=4:raise ValueError('subanta arity')
            return self.sup(a[0],self.e(a[2]),self.e(a[3]),self.e(a[1]),depth)
        n,a=call(x)
        if n=='prathama_bahu' and len(a)==2 and n not in self.env:
            return self.sup(a[0],num='Bahu',gender=self.e(a[1]),depth=depth)
        raise ValueError('unreviewed member')
    def compound(self,n,a,depth=0):
        if depth>12:raise ValueError('compound depth')
        if self.file=='kashika_2_2.rs' and n not in self.env:
            if n=='bahuvrihi_of_padas' and len(a)==1 and a[0][:3]==['vec','!','['] and a[0][-1]==']':
                return '(:samAsa bahuvrIhi '+' '.join(self.member(x,depth+1) for x in split(a[0][3:-1]))+' (arTa Samjnayam))'
            if n=='saha_bahuvrihi' and len(a)==2:
                return '(:samAsa bahuvrIhi (:sup (:prAtipadika saha) source-avyaya) '+self.sup(a[0],case=self.e(a[1]),depth=depth)+')'
            if n=='gati_samasa' and len(a)==2:
                return f'(:samAsa tatpuruza (:sup {self.stem(a[0],depth+1)} source-avyaya) (:sup (:kft {self.root(a[1])} ktvA) source-avyaya))'
        return super().compound(n,a,depth)
    def request(self,n,a):
        if n=='assert_samasa_rules' and self.file=='kashika_2_2.rs' and len(a)==3 and n not in self.env:
            b=self.stem(a[0])
            if not b.startswith('(:samAsa '):raise ValueError('not compound')
            used,unused=map(literal,[self.resolve(a[1]),self.resolve(a[2])])
            if not all(re.fullmatch(r'\d+\.\d+\.\d+',v) for v in (used,unused)):raise ValueError('invalid rule')
            self.rule_checks=dict(every_variant_uses=used,every_variant_excludes=unused,nonempty=True)
            return dict(mode='samasa',expression=b.replace('(:samAsa','(samAsa',1)),[]
        if n in ('assert_has_tip_no_agama','assert_has_ta_no_agama') and self.file=='kashika_6_4.rs' and len(a)==4 and getattr(self,'no_agama_helper',False):
            pada={'assert_has_tip_no_agama':'Parasmaipada','assert_has_ta_no_agama':'Atmanepada'}[n]
            if self.env.get(n)!=_tokens(f'|a, b, c, d| assert_has_no_agama(a, b, DhatuPada::{pada}, c, d)') or 'assert_has_no_agama' in self.env:raise ValueError('unreviewed no-agama alias')
            return dict(mode='tinanta',dhatu_pada=pada,expression=f'(tiN {self.root(a[1],array(self.resolve(a[0])))} ({self.e(a[2])} kartari Prathama Eka) (mANyoge true))'),exp(a[3])
        if n=='assert_has_samasas' and len(a)==2 and n not in self.env:
            b=self.stem(a[0])
            if not b.startswith('(:samAsa '):raise ValueError('not a compound')
            return dict(mode='samasa',expression=b.replace('(:samAsa','(samAsa',1)),exp(a[1])
        if n=='assert_apavada' and self.file=='kashika_3_2.rs' and len(a)==2 and self.env.get(n)==_tokens('|upapada, result| { assert_has_upapada_krdanta(upapada, &[], &kf, Krt::aR, &[result]); assert_has_upapada_krdanta(upapada, &[], &kf, Krt::wa, &[]); }') and 'assert_has_upapada_krdanta' not in self.env:
            q,e=super().request('assert_has_upapada_krdanta',[a[0],['[',']'],['kf'],['Krt','::','aR'],['[',*a[1],']']])
            q2,e2=super().request('assert_has_upapada_krdanta',[a[0],['[',']'],['kf'],['Krt','::','wa'],['[',']']])
            self.additional_checks=[dict(request=q2,expected=e2)]
            return q,e
        if n=='assert_has_vakya' and len(a)==3 and n not in self.env:
            return dict(mode='vakya',expression='(vAkya '+' '.join(self.pada(x) for x in a[:2])+')'),exp(a[-1])
        if self.file=='kashika_2_4.rs' and n in ('assert_has_ta','assert_has_thas') and len(a)==3:
            target={'assert_has_ta':'assert_has_ta','assert_has_thas':'assert_has_thaas'}[n]
            if self.env.get(n)==_tokens(f'|prefixes, dhatu, expected| {{ {target}(prefixes, dhatu, Lun, expected); }}') and (target==n or target not in self.env):
                t=Translator91(self.file,{k:v for k,v in self.env.items() if k!=n},self.krt_names,self.krt_glob)
                return t.request(target,[*a[:2],['Lun'],a[2]])
        if n=='assert_has_iw' and self.file=='kashika_3_4.rs' and len(a)==3 and self.env.get(n)==_tokens('|dhatu, lakara, exp| { assert_has_iw(&[], &dhatu, lakara, exp); }'):
            t=Translator91(self.file,{k:v for k,v in self.env.items() if k!=n},self.krt_names,self.krt_glob)
            return t.request(n,[['[',']'],*a])
        if n=='assert_has_ta_bhave' and self.file=='kashika_3_1.rs' and len(a)==3 and self.env.get(n)==_tokens('|dhatu: &Dhatu, la: Lakara, expected: &[&str]| { let args = Tinanta::builder().dhatu(dhatu.clone()).prayoga(Prayoga::Bhave).purusha(Purusha::Prathama).vacana(Vacana::Eka).lakara(la).build().unwrap(); Tester::default().assert_has_tinantas(&args, expected); }'):
            return dict(mode='tinanta',expression=f'(tiN {self.root(a[0])} ({self.e(a[1])} BAve Prathama Eka))'),exp(a[2])
        if n=='assert_has_lrt_sat' and self.file=='kashika_3_2.rs' and len(a)==3 and n not in self.env:
            return dict(mode='krdanta',expression=f'(kft {self.root(a[0])} {self.krt(a[1])} (lakAra Lrt))'),exp(a[2])
        if n=='assert_has_subantas_raw' and self.file=='kashika_8_4.rs' and len(a)==5 and n not in self.env:
            return dict(mode='subanta',expression=self.sup(a[0],self.e(a[2]),self.e(a[3]),self.e(a[1])).replace('(:sup','(sup',1)),exp(a[4])
        if n=='assert_has_tfc' and self.file=='kashika_3_1.rs' and len(a)==3 and self.env.get(n)==_tokens('|u, gana, expected| { assert_has_krdanta(&[], &d(u, gana), Krt::tfc, expected); }') and not {'d','assert_has_krdanta'}&self.env.keys():
            return super().request('assert_has_krdanta',[['[',']'],['d','(',*a[0],',',*a[1],')'],['Krt','::','tfc'],a[2]])
        return super().request(n,a)

def census():
    src=ROOT/'rc6-native/scl-cert-runner/tests/kashika'
    manifest=json.loads((HERE.parent/'cert87/source-manifest.json').read_text())
    for f,d in manifest.items():
        if hashlib.sha256((ROOT/f).read_bytes()).hexdigest()!=d:raise ValueError('pinned source drift: '+f)
    inv=json.loads((HERE.parent/'cert90/fixture-plans.json').read_text())['remaining']
    pending={(r['file'],r['current_line'],r['function'],r['helper']):r for r in inv}
    safe_imports=[_tokens(s) for s in ('use vidyut_prakriya::args::TaddhitaArtha::*','use vidyut_prakriya::args::KrtArtha::*','use SamasaArtha::*','use TaddhitaArtha::*','use KrtArtha::*','use Sanadi::*',
        'use Taddhita as T','use vidyut_prakriya::args::StriArtha','use vidyut_prakriya::args::SamasaArtha::Samjnayam','use TaddhitaArtha::TasyaApatyam','use TaddhitaArtha::AbhutaTadbhava','use vidyut_prakriya::args::{Dhatu, Sanadi}','use Vacana::*','use Vibhakti::*')]
    out=[];reasons={}
    for path in sorted(src.glob('kashika_*.rs')):
        raw=path.read_text()
        for label,fn,body,_ in scan(path):
            if not any(k[0]==path.name and k[2]==fn for k in pending):continue
            m=re.search(r'((?:#\[[^\]]+\]\s*)+)fn\s+'+re.escape(fn)+r'\s*\(',raw)
            if not m or '#[test]' not in m[1] or 'cfg' in m[1] or 'should_panic' in m[1]:continue
            no_agama_helper=False
            if path.name=='kashika_6_4.rs' and fn=='sutra_6_4_74':
                prefix=_tokens('''fn assert_has_no_agama(prefixes: &[&str], dhatu: &Dhatu, pada: DhatuPada, lakara: Lakara, expected: &[&str],) {
                    use vidyut_prakriya::Vyakarana;
                    let args=Tinanta::builder().dhatu(dhatu.clone().with_prefixes(prefixes)).prayoga(Prayoga::Kartari).purusha(Purusha::Prathama).vacana(Vacana::Eka).lakara(lakara).pada(pada).skip_at_agama(true).build().unwrap();
                    let t=Tester::new(Vyakarana::new()); t.assert_has_tinantas(&args,expected);
                }''')
                if [x for x,_ in body[:len(prefix)]]==prefix:
                    body=body[len(prefix):];no_agama_helper=True
            try:stmts=split([x for x,_ in body],';')
            except ValueError:continue
            env={};names=set();unadi=set();glob=False;offset=0;safe=True;san_glob=False;upa_alias=False
            for s in stmts:
                line=body[offset][1];offset+=len(s)+1
                if s[:7]==_tokens('#[allow(non_snake_case)]'):s=s[7:]
                if s[:1]==['use']:
                    if s==['use','Krt','::','*']:glob=True
                    elif len(s)==4 and s[:3] in (['use','Krt','::'],['use','K','::']) and re.fullmatch(r'[A-Za-z]\w*',s[3]) and (s[1]=='Krt' or path.name=='kashika_3_3.rs'):names.add(s[3])
                    elif len(s)==4 and s[:3]==['use','Unadi','::'] and re.fullmatch(r'[A-Za-z]\w*',s[3]):unadi.add(s[3])
                    elif s[:4]==['use','Krt','::','{'] and s[-1]=='}' and all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',x) or x==',' for x in s[4:-1]):names.update(x for x in s[4:-1] if x!=',')
                    elif s==_tokens('use upapada_krdanta as upa_krt') and path.name=='kashika_3_2.rs':upa_alias=True
                    elif s in safe_imports:
                        if s==_tokens('use Sanadi::*'):san_glob=True
                    else:safe=False
                    continue
                if s[:1]==['let']:
                    if len(s)>3 and re.fullmatch(r'\w+',s[1]) and s[2]=='=':
                        n=s[1]
                        # No retroactive capture of a prior binding. Reject if
                        # any surviving expression or the new RHS references it.
                        if n in env and (n in s[3:] or any(n in v for k,v in env.items() if k!=n)):safe=False
                        else:env[n]=s[3:]
                    else:safe=False
                    continue
                try:n,a=call(s)
                except ValueError:safe=False;continue
                if not n.startswith('assert_'):safe=False;continue
                k=(path.name,line,fn,n)
                if k not in pending:continue
                if not safe:reasons[k]='unsafe preceding statement';continue
                try:
                    t=Translator91(path.name,env,names,glob);t.sanadi_glob=san_glob;t.unadi_names=unadi;t.upa_alias=upa_alias;t.no_agama_helper=no_agama_helper
                    q,e=t.request(n,a)
                except (ValueError,KeyError,TypeError) as exc:reasons[k]=str(exc);continue
                row=dict(pending[k],source_rule_id=label,source_ignored='#[ignore]' in m[1],request=q,expected=e,source_tokens=s)
                if getattr(t,'additional_checks',None):row['additional_checks']=t.additional_checks
                if getattr(t,'rule_checks',None):row['rule_checks']=t.rule_checks
                out.append(row)
    ids={(r['file'],r['current_line'],r['function'],r['helper']) for r in out}
    if len(ids)!=len(out):raise ValueError('duplicate')
    return out,[dict(v,reason=reasons.get(k,'unparsed or unsupported scope')) for k,v in pending.items() if k not in ids]

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();rows,left=census()
    Path(a.output).write_text(json.dumps(dict(rows=rows,remaining=left),indent=2)+'\n')
    print(json.dumps(dict(translated=len(rows),ignored=sum(r['source_ignored'] for r in rows),remaining=len(left),reasons=Counter(r['reason'] for r in left),mode=Counter(r['request']['mode'] for r in rows)),indent=2))
