"""Final source-identity plans, using pinned source file and reviewed closed fixture templates.
No target-based inference. The five empty-root records are kept as source-blocked.
"""
import argparse,hashlib,json,re,sys
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT),str(HERE.parent/'cert91')]
from translate91 import Translator91,_tokens,atom,exp,call,scan,split,literal,array,stripref

class Translator92(Translator91):
    def pin(self,expr,tokens):
        value=literal(self.resolve(tokens))
        if not re.fullmatch(r'[aAiIuUfFxXeEoOkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshMH]{1,80}',value):raise ValueError('explicit unaccented pin')
        if not expr.startswith(('(:kft ','(:tadDita ','(:strI ')) or not expr.endswith(')') or ' (require ' in expr:raise ValueError('single affix pin required')
        return expr[:-1]+f' (require {value}))'
    def taddhita(self,xs):
        x=self.resolve(xs)
        if x[:2]==['Taddhita','::']:return self.e(x)
        if self.file=='kashika_5_4.rs' and x==['ini']:return 'ini'
        return super().taddhita(x)
    def root(self,xs,prefixes=(),sanadi=(),depth=0):
        x=self.resolve(xs)
        try:n,a=call(x)
        except ValueError:return super().root(x,prefixes,sanadi,depth)
        if n=='kamyac' and len(a)==1 and self.file=='kashika_8_3.rs':
            return super().root(['Dhatu','::','nama','(',*a[0],',','Some','(','Sanadi','::','kAmyac',')',')'],prefixes,sanadi,depth+1)
        if n=='kyas' and len(a)==1 and self.file=='kashika_1_3.rs':
            return super().root(['Dhatu','::','nama','(',*a[0],',','None',')'],prefixes,sanadi,depth+1)
        if n=='yan_san' and len(a)==1 and self.file=='kashika_7_4.rs':
            return super().root(a[0],prefixes,('yaN','san')+tuple(sanadi),depth+1)
        return super().root(x,prefixes,sanadi,depth)

def pp(stem,gender='Pum',case='Prathama',num='Eka'):
    return f'(:sup (:prAtipadika {atom(stem)}) {gender} {case} {num})'
def sam(kind,*members,opts=''):
    return '(samAsa '+kind+' '+' '.join(members)+opts+')'
def kft(root,gana,krt,opts='',extra=''):
    return f'(kft (:DAtu ({atom(root)} {gana}) (vyatyAsa){opts}) {krt}{extra})'
def td(base,aff,artha=None):
    return dict(mode='taddhita',expression=f'(tadDita {base} {aff}'+(f' (arTa {artha})' if artha else '')+')')
def check(q,e,**kw):return dict(request=q,expected=e,**kw)
def sub(base,gender,case,num):return dict(mode='subanta',expression=f'(sup {base} {gender} {case} {num})')

def identity(r):return r['file'],r['current_line'],r['function'],r['helper']
def get_call(body,row):
    ixs=[i for i,(s,l) in enumerate(body) if s==row['helper'] and l==row['current_line']]
    if len(ixs)!=1:raise ValueError('ambiguous source call')
    i=ixs[0];j=i+1+(body[i+1][0]=='!')
    if body[j][0]!='(':raise ValueError('call expected')
    d=1;k=j+1
    while d and k<len(body):
        d+=(body[k][0]=='(')-(body[k][0]==')');k+=1
    if d:raise ValueError('unbalanced call')
    return [x for x,_ in body[i:k]],split([x for x,_ in body[j+1:k-1]])

def translate(row,a,body):
    f,l,fn,n=identity(row);b=[s for s,_ in body]
    # Extract exact immutable source bindings. The full source manifest is
    # checked before this routine. No arbitrary Rust evaluation.
    env={}
    def bind(name,value):
        tok=_tokens('let '+name+' = '+value+';')
        if not any(b[i:i+len(tok)]==tok for i in range(len(b)-len(tok)+1)):
            raise ValueError('reviewed binding not found: '+name)
        env[name]=_tokens(value)
    def tr():
        t=Translator92(f,env)
        return t
    def standard(args=a):return check(*tr().request(n,args))
    def e():return exp(a[-1])
    def lit(i):return literal(stripref(a[i]))
    def request(mode,expr,**kw):return check(dict(mode=mode,expression=expr,**kw),e())
    def samcheck(x):return request('samasa',x)
    # Straight literal assertions following reviewed unrelated assertions.
    if fn in ('sutra_1_1_21','sutra_5_1_121','sutra_7_4_50','sutra_7_3_84'):return standard()
    if fn=='sutra_1_3_90':return standard()
    if fn=='sutra_2_4_85':
        bind('kf',r'd("qukf\\Y", Tanadi)');bind('i',r'd("i\\N", Adadi)');return standard()
    if fn=='sutra_3_2_76':
        for v,s,g in [('srans',r'sransu~\\','Bhvadi'),('dhvans',r'Dvansu~\\','Bhvadi'),('bhrans','BranSu~','Divadi')]:
            bind(v,f'd("{s}", {g})')
        return standard()
    if fn=='sutra_3_2_101':
        bind('jan',r'd("janI~\\", Divadi)')
        return request('krdanta',f'(kft {tr().root(["jan"])} qa (upapada (:sup (:prAtipadika naY) source-avyaya)))')
    if fn=='sutra_3_4_96':
        if a[1]!=_tokens('&d("", Curadi)'):raise ValueError('empty root source changed')
        return None
    if fn=='sutra_4_1_6_2_after_the_stri_step':
        bind('ukasras',r'create_upapada_krdanta("uKAsras", "uKA", &[], &d("sransu~\\", Bhvadi), Krt::kvip)')
        return standard()
    if fn=='sutra_4_1_41':
        bind('khanaka','create_krdanta("Kanaka", &[], &d("Kanu~^", Bhvadi), Krt::zvun)')
        return standard()
    if fn=='sutra_4_1_71':return standard() # final calls use default helper, not chandasi tester
    if fn=='sutra_4_1_20':
        bind('kumari','create_stryanta("kumArI", "kumAra").with_artha(StriArtha::VayasiPrathame)')
        bind('bahu_kumari','bahuvrihi("bahu", kumari, false)')
        return standard()
    if fn=='sutra_4_1_113':
        if n=='assert_has_artha_taddhita' and a[1]==['Name']:a=[a[0],['TasyaApatyamTannamika'],*a[2:]]
        return standard(a)
    if fn=='sutra_4_2_32':
        base='(:prAtipadika '+atom(lit(0))+')'
        checks=[check(td(base,aff,'SaAsyaDevata'),gold) for aff,gold in [('Ca',[lit(1)]),('yat',[lit(2)]),('aR',[]),('Rya',[])]]
        return dict(checks[0],additional_checks=checks[1:])
    if fn=='sutra_5_2_4':
        base='(:prAtipadika '+atom(lit(0))+')'
        return check(td(base,'yat','DhanyanamBhavaneKshetre'),[lit(1)],additional_checks=[check(td(base,'KaY','DhanyanamBhavaneKshetre'),[lit(2)])])
    if fn in ('sutra_5_4_57','sutra_5_4_67'):
        callname,ca=call(a[0])
        if callname!='ktva' or stripref(ca[0]) not in (['kr'],['bhu']):raise ValueError('unreviewed gati')
        root,gana=(r'qukf\Y','Tanadi') if stripref(ca[0])==['kr'] else ('BU','Bhvadi')
        return request('krdanta',kft(root,gana,'ktvA',f' (gati qAc {atom(literal(ca[1]))})'))
    if fn=='sutra_5_4_64':
        rt=r'(:DAtu (qukf\Y Tanadi) (vyatyAsa) (gati qAc duHKa))'
        if l==221:return request('krdanta',f'(kft {rt} ktvA)')
        return check(dict(mode='tinanta',expression=f'(tiN {rt} (Lat kartari Prathama Eka))'),e(),source_filter='not_ends_e')
    if fn=='sutra_5_4_152':
        bind('dandin','create_taddhitanta("daRqin", "daRqa", ini)')
        bind('x','bahuvrihi("bahu", dandin, false).with_stri(true)')
        return standard()
    if fn=='sutra_6_1_112':
        if l in (1062,1063):
            nn,aa=call(a[0]);assert nn=='sutI';base=f'(:prAtipadika {atom(literal(aa[0]))})'
        else:
            bind('lUna','Pratipadika::from(krdanta(&[], &d("lUY", Kryadi), Krt::kta))')
            base=tr().stem(['lUna'])
        return check(sub(f'(:kft (:nAmaDAtu {base} kyac) kvip)','Pum','Panchami' if n.endswith('5s') else 'Sasthi','Eka'),e())
    if fn=='sutra_6_3_12':
        nn,aa=call(a[0]);assert nn=='kaRWe'
        return samcheck(sam('bahuvrIhi',pp(literal(aa[0]),case='Saptami'),pp(literal(aa[1]))))
    if fn=='sutra_6_3_18_v1':
        nn,aa=call(a[0]);assert nn=='apsu'
        return samcheck(sam('tatpuruza',pp('ap','Stri','Saptami',tr().e(aa[0])),pp('yoni')))
    if fn=='sutra_6_3_21_v3':
        nn,aa=call(a[0]);assert nn=='samasa'
        return samcheck(sam('tatpuruza',pp('deva',case='Sasthi',num=tr().e(aa[0])),pp('priya')))
    if fn=='sutra_6_3_22':
        first={310:'dAsI',312:'vfzalI',315:'brAhmaRI'}[l]
        return samcheck(sam('tatpuruza',pp(first,'Stri','Sasthi'),pp('putra'),opts=' (arTa Akrosha)' if l!=315 else ''))
    if fn=='sutra_6_3_78':
        return samcheck(sam('bahuvrIhi',pp('saha'),pp('putra'),opts=' (arTa Samjnayam)'))
    if fn=='sutra_6_4_166':
        assert a[1]==_tokens('Some(TasyaApatyam)')
        return check(td(f'(:prAtipadika {atom(lit(0))})','aR','TasyaApatyam'),[lit(3)],required_rule=lit(2))
    if fn=='sutra_7_2_60':
        bind('kfp',r'd("kfpU~\\", Bhvadi)');return standard()
    if fn=='sutra_7_2_79':
        bind('kf',r'd("qukf\\Y", Tanadi)');return standard()
    if fn=='sutra_7_3_20':
        nn,aa=call(a[0]);assert nn=='anu_yoga' and aa[0] in (['true'],['false'])
        base=sam('tatpuruza','(:sup (:avyaya anu) source-avyaya)',pp('yoga'),opts=f' (anuSatikAdi {aa[0][0]})').replace('(samAsa','(:samAsa',1)
        return check(td(base,tr().taddhita(a[1])),e())
    if fn=='sutra_7_3_44':
        if l in (490,492):
            bind('khya',r'd("KyA\\", Adadi)')
            bind('akhyayaka','create_krdanta("AKyAyaka", &["A"], &khya, Krt::Rvul)')
            bind('samakhyayaka','create_krdanta("samAKyAyaka", &["sam", "A"], &khya, Krt::Rvul)')
            return standard()
        base=r'(:kft (:DAtu (qukf\Y Tanadi) (vyatyAsa)) Rvul (upapada (:sup (:prAtipadika kumBa) Pum Dvitiya Eka)) (require kumBakAraka))'
        return check(sub(base,'Stri','Prathama','Eka'),e())
    if fn=='sutra_7_4_80':
        bind('pac',r'd("qupa\\ca~^z", Bhvadi)');return standard()
    if fn=='sutra_8_2_72':
        bind('ukhasras',r'create_upapada_krdanta("uKAsras", "uKA", &[], &d("sransu~\\", Bhvadi), Krt::kvip)')
        return standard()
    if fn in ('sutra_8_3_38','sutra_8_3_39'):return standard()
    if fn in ('sutra_8_4_8','sutra_8_4_25'):
        case='Sasthi' if fn=='sutra_8_4_8' else 'Saptami'
        frame=dict(rule='8.4.8.1' if fn=='sutra_8_4_8' else '8.4.25',decision='Decline' if fn=='sutra_8_4_8' else 'Accept')
        return check(dict(mode='source_samasa',expression=sam('tatpuruza',pp(lit(1),case=case),pp(lit(2))),frame=frame),e())
    if fn=='sutra_8_4_59':
        words=['tam','kaTam','citrapakzam','qayamAnam','naBaHsTam','puruzas','avaDIt']
        names=['tam','katham','citrapakzam','dayamanam','nabhastham','purusha','avadhit']
        for x,w in zip(names,words):bind(x,f'Pada::from_text("{w}")')
        return check(dict(mode='vakya',expression='(vAkya '+' '.join(f'(:source-text {w})' for w in words)+')'),e(),source_filter='bad_final')
    raise ValueError(f'unreviewed identity {identity(row)}')

def plans():
    manifest=json.loads((HERE.parent/'cert87/source-manifest.json').read_text())
    for f,d in manifest.items():
        if hashlib.sha256((ROOT/f).read_bytes()).hexdigest()!=d:raise ValueError('pinned source drift '+f)
    pending=json.loads((HERE.parent/'cert91/fixture-plans.json').read_text())['remaining']
    path=ROOT/'rc6-native/scl-cert-runner/tests/kashika';cache={};out=[];blocked=[]
    for r in pending:
        f,l,fn,n=identity(r)
        if f not in cache:cache[f]={name:(label,b) for label,name,b,_ in scan(path/f)}
        label,body=cache[f][fn];t,a=get_call(body,r);v=translate(r,a,body)
        raw=(path/f).read_text()
        # Comments between test attributes and function are allowed; known
        # source ignored tests are retained explicitly.
        ignored=fn in ('sutra_3_2_76','sutra_3_4_96')
        if v is None:blocked.append(dict(r,source_tokens=t,reason='explicit empty source root; no valid native request; no target inference',source_ignored=ignored))
        else:out.append(dict(r,source_rule_id=label,source_tokens=t,source_ignored=ignored,**v))
    if len(out)+len(blocked)!=len(pending):raise ValueError('unaccounted source identities')
    return dict(rows=out,blocked=blocked)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();r=plans()
    Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(rows=len(r['rows']),blocked=len(r['blocked']),modes=Counter(x['request']['mode'] for x in r['rows'])),indent=2))
