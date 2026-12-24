"""CERT87: closed, source-bound fixture helper expansion.

Never evaluate Rust, substitute a target form, or erase a required surface.
Only literal constructor signatures and exact audited closure templates are
expanded. These are research fixture translations, not automatic prose analysis.
"""
import re
from rc6.bridge_translate33 import Translator, key
from rc6.bridge_translate32 import atom, exp
from rc6.kashika_cert import call, array, literal, split, scan, tokens
from pathlib import Path

def _tokens(s):
    return [x for x,_ in tokens(s)]

# Map complete closure bodies, including the parameter order and the
# distinction between a root's spelling and the name of the local helper.
ROOT_CLOSURES = {
    tuple(_tokens('|u, gana| san(&d(u, gana))')): ('san',2),
    tuple(_tokens('|u, gana| d(u, gana).with_sanadi(&[Sanadi::Ric])')): ('Ric',2),
    tuple(_tokens('|u, gana| d(u, gana).with_sanadi(&[Sanadi::san])')): ('san',2),
    tuple(_tokens('|u, g| d(u, g).with_sanadi(&[Sanadi::san])')): ('san',2),
}
NAMA_CLOSURES = {
    tuple(_tokens('|prati| Dhatu::nama(prati, Some(Sanadi::kAmyac))')): ('kAmyac',False),
    tuple(_tokens('|prati| Dhatu::nama(prati, None)')): (None,False),
    tuple(_tokens('|prati| Dhatu::nama(p(prati), None)')): (None,True),
}

class Translator87(Translator):
    """Additive source translator; unchanged CERT33 fallback."""
    def root(self, xs, prefixes=(), sanadi=(), depth=0):
        if depth>12:raise ValueError('root depth')
        x=self.resolve(xs)
        try:n,a=call(x)
        except ValueError:return super().root(x,prefixes,sanadi,depth)
        if n in self.env:
            c=tuple(self.env[n])
            if c in ROOT_CLOSURES and len(a)==2 and self.file in ('kashika_1_3.rs','kashika_3_1.rs','kashika_6_1.rs'):
                if 'd' in self.env or (c==next(iter(ROOT_CLOSURES)) and 'san' in self.env):
                    raise ValueError('shadowed root helper')
                suffix,_=ROOT_CLOSURES[c]
                return super().root(['d','(',*self.resolve(a[0]),',',*self.resolve(a[1]),')'],
                                    prefixes,(suffix,)+tuple(sanadi),depth+1)
            if c in NAMA_CLOSURES and len(a)==1 and self.file=='kashika_3_1.rs':
                aff,p=NAMA_CLOSURES[c]
                if p and 'p' in self.env:raise ValueError('shadowed nominal helper')
                base=['p','(',*a[0],')'] if p else a[0]
                option=['None'] if aff is None else ['Some','(','Sanadi','::',aff,')']
                return super().root(['Dhatu','::','nama','(',*base,',',*option,')'],prefixes,sanadi,depth+1)
            # A shadowed built-in must never be used as that built-in.
            if n in ('kyac','kyan','san','yan','nic','san_nic','nic_san','yan_nic','yan_luk','d'):
                raise ValueError('unreviewed shadowed root helper')
        if n in ('kyac','kyan') and len(a)==1:
            aff={'kyac':'kyac','kyan':'kyaN'}[n]
            return super().root(['Dhatu','::','nama','(',*a[0],',','Some','(','Sanadi','::',aff,')',')'],prefixes,sanadi,depth+1)
        return super().root(x,prefixes,sanadi,depth)

    def stem(self,xs,depth=0):
        if depth>12:raise ValueError('stem depth')
        x=self.resolve(xs)
        if len(x)==1:return super().stem(x,depth)
        n,a=call(x)
        if n in self.env:raise ValueError('shadowed stem helper')
        if n=='kta' and self.file=='kashika_2_1.rs' and len(a)==2:
            return super().stem(['krdanta','(',*a[0],',',*a[1],',','Krt','::','kta',')'],depth)
        if n in ('artha_taddhitanta','create_artha_taddhita') and len(a)==(3 if n=='artha_taddhitanta' else 4):
            if n=='create_artha_taddhita':
                # test_utils explicitly names this argument _text and NEVER
                # calls with_require. It is a label, not a surface constraint.
                literal(self.resolve(a[0]));a=a[1:]
            return f'(:tadDita {self.stem(a[0],depth+1)} {self.taddhita(a[2])} (arTa {self.e(a[1])}))'
        if n in ('create_bahuvrihi','create_avyaya_tatpurusha') and len(a)==3:
            # Both audited helpers ignore _text; unlike create_krdanta.
            literal(self.resolve(a[0]))
            return self.compound('bahuvrihi',[*a[1:],['false']],depth+1) if n=='create_bahuvrihi' else self.compound('avyaya_tatpurusha',a[1:],depth+1)
        if n=='upapada_krdanta_with_vibhakti' and len(a)==5:
            return f'(:kft {self.root(a[3],array(self.resolve(a[2])),depth=depth+1)} {self.krt(a[4])} (upapada {self.sup(a[0],self.e(a[1]),depth=depth)}))'
        return super().stem(x,depth)

    def request(self,n,a):
        if n=='assert_has_hi' and self.file=='kashika_6_4.rs' and len(a)==3 and n not in self.env:
            return super().request('assert_has_sip',[a[0],a[1],['Lot'],a[2]])
        if n in ('assert_has_nal','assert_has_thal') and self.file=='kashika_6_1.rs' and len(a)==3:
            target={'assert_has_nal':'assert_has_tip','assert_has_thal':'assert_has_sip'}[n]
            if self.env.get(n)==_tokens(f'|x, y, z| {target}(x, y, Lit, z)') and target not in self.env:
                return super().request(target,[a[0],a[1],['Lit'],a[2]])
            raise ValueError('unreviewed affix assertion closure')
        if n in self.env:raise ValueError('shadowed assertion')
        return super().request(n,a)

def census(source, *, candidate=Translator87, baseline=Translator):
    """Enumerate explicitly attributed, straight-line source fixtures.

    Retain only newly expressible rows relative to CERT33 and CERT32.
    The original 10,118-row census is not reconstructed by this narrower scan.
    """
    from rc6.bridge_translate32 import extra, B, request as old_request
    out=[]
    for path in sorted(Path(source).glob('kashika_*.rs')):
        raw=path.read_text()
        for label,fn,body,_ in scan(path):
            m=re.search(r'((?:#\[[^\]]+\]\s*)+)fn\s+'+re.escape(fn)+r'\s*\(',raw)
            if not m or '#[test]' not in m[1] or 'cfg' in m[1] or 'should_panic' in m[1]:continue
            ignored='#[ignore]' in m[1]
            try:stmts=split([x for x,_ in body],';')
            except ValueError:continue
            env={};names=set();glob=False;offset=0;safe=True
            for s in stmts:
                line=body[offset][1];offset+=len(s)+1
                if s[:1]==['use']:
                    if s==['use','Krt','::','*']:glob=True
                    elif s[:4]==['use','Krt','::','{'] and s[-1]=='}' and all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',x) or x==',' for x in s[4:-1]):names.update(x for x in s[4:-1] if x!=',')
                    elif s in (['use','vidyut_prakriya','::','args','::','TaddhitaArtha','::','*'],['use','vidyut_prakriya','::','args','::','KrtArtha','::','*'],['use','SamasaArtha','::','*']):pass
                    else:safe=False
                    continue
                if s[:1]==['let']:
                    if len(s)>3 and re.fullmatch(r'\w+',s[1]) and s[2]=='=' and s[1] not in env:env[s[1]]=s[3:]
                    else:safe=False
                    continue
                try:n,a=call(s)
                except ValueError:safe=False;continue
                if not n.startswith('assert_'):safe=False;continue
                if not safe:continue
                try:baseline(path.name,env,names,glob).request(n,a);continue
                except (ValueError,KeyError,TypeError):pass
                try:extra(n,a,env,path.name);continue
                except (ValueError,KeyError,TypeError,AttributeError):pass
                try:
                    r,e=B.request(n,a,env);old_request(r);continue
                except (ValueError,KeyError,TypeError,AttributeError):pass
                try:q,e=candidate(path.name,env,names,glob).request(n,a)
                except (ValueError,KeyError,TypeError):continue
                out.append(dict(file=path.name,line=line,function=fn,source_rule_id=label,helper=n,
                                source_ignored=ignored,request=q,expected=e,source_tokens=s))
    if len({key(r) for r in out})!=len(out):raise ValueError('nonunique source coordinates')
    return out
