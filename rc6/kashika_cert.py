"""Conservative literal bridge for pinned upstream Kashika Rust test fixtures.
No Rust execution, no conversion of constrained semantic requests to unconstrained.
Exact raw SCL output sets are intentionally stricter than upstream filtered sets.
"""
import re,json,hashlib,collections,argparse,pathlib
from rc6.g2_backend import Deriver
TOKEN=re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/|[A-Za-z_]\w*|::|[^\s]')
def tokens(s):
    return [(m.group(),s.count('\n',0,m.start())+1) for m in TOKEN.finditer(s) if not m.group().startswith(('//','/*'))]
def split(xs,sep=','):
    out=[]; start=0; stack=[]
    for i,x in enumerate(xs):
        if x in ('(','[','{'):stack.append(x)
        elif x in (')',']','}'):
            if not stack or '([{'.index(stack.pop())!=')]}'.index(x):raise ValueError('unbalanced')
        elif x==sep and not stack:
            out.append(xs[start:i]);start=i+1
    if stack:raise ValueError('unbalanced')
    if xs[start:]:out.append(xs[start:])
    return out
def stripref(xs):
    while xs and xs[0]=='&':xs=xs[1:]
    return xs
def call(xs):
    xs=stripref(xs)
    if len(xs)<3 or xs[1]!='(' or xs[-1]!=')':raise ValueError('not simple call')
    return xs[0],split(xs[2:-1])
def literal(xs):
    if len(xs)!=1 or not xs[0].startswith('"'):raise ValueError('nonliteral string')
    return json.loads(xs[0])
def array(xs):
    xs=stripref(xs)
    if len(xs)<2 or xs[0]!='[' or xs[-1]!=']':raise ValueError('nonliteral array')
    return [literal(x) for x in split(xs[1:-1])]
def enum(xs):
    if len(xs)==1:return xs[0]
    if len(xs)==3 and xs[1]=='::':return xs[2]
    raise ValueError('nonliteral enum')
SAN={'san':['san'],'yan':['yaN'],'nic':['Ric'],'yan_luk':['yaNluk'],'san_nic':['san','Ric'],'nic_san':['Ric','san'],'yan_nic':['yaN','Ric']}
TIN={}
for names,pada in [('tip tas jhi sip thas tha mip vas mas','Parasmaipada'),('ta aataam jha thaas aathaam dhvam iw vahi mahin','Atmanepada')]:
    for i,name in enumerate(names.split()):
        TIN[name]={'prayoga':'Kartari','dhatu_pada':pada,'purusha':['Prathama','Madhyama','Uttama'][i//3],'vacana':['Eka','Dvi','Bahu'][i%3]}
        if pada=='Atmanepada':TIN[name+'_k']=dict(TIN[name],prayoga='Karmani')
LA=dict(zip('lat lit lut lrt lot lan ashirlin vidhilin lun lrn'.split(),'Lat Lit Lut Lrt Lot Lan AshirLin VidhiLin Lun Lrn'.split()))
class Bridge:
    def __init__(self,d):
        self.d=d;self.roots=collections.defaultdict(list)
        for code,e in d.roots.items():self.roots[(e.dhatu.aupadeshika,e.dhatu.gana.name)].append((code,e.dhatu.antargana))
    def root(self,xs,env,depth=0):
        if depth>10:raise ValueError('recursive root')
        xs=stripref(xs)
        if len(xs)==1 and xs[0] in env:return self.root(env[xs[0]],env,depth+1)
        name,args=call(xs)
        if name=='d' and len(args)==2:
            roots=self.roots[literal(args[0]),enum(args[1])]
            if len(roots)!=1 or roots[0][1] is not None:raise ValueError('root missing, nonunique or antargana mismatch')
            return {'root_id':roots[0][0]}
        if name in SAN and len(args)==1:return dict(self.root(args[0],env,depth+1),sanadi=SAN[name])
        raise ValueError('unsupported root constructor')
    def stem(self,xs,env,depth=0):
        if depth>10:raise ValueError('recursive stem')
        xs=stripref(xs)
        if len(xs)==1 and xs[0] in env:return self.stem(env[xs[0]],env,depth+1)
        if len(xs)==1:return dict(stem=literal(xs),stem_kind='basic')
        name,args=call(xs)
        if name=='nyap' and len(args)==1:return dict(stem=literal(args[0]),stem_kind='nyap')
        raise ValueError('unsupported stem expression')
    def request(self,name,args,env):
        n=name.removeprefix('assert_has_'); r={'encoding':'SLP1'}
        if name==n:raise ValueError('not supported assertion')
        if n in TIN or n in LA:
            expected=4 if n in TIN else 3
            if len(args)!=expected:raise ValueError('arity')
            r.update(mode='tinanta',prefixes=array(args[0]),**self.root(args[1],env))
            if n in TIN:r.update(TIN[n],lakara=enum(args[2]))
            else:r.update(prayoga='Kartari',purusha='Prathama',vacana='Eka',lakara=LA[n])
        elif n=='krdanta' and len(args)==4:
            if args[2][:2]!=['Krt','::']:raise ValueError('not BaseKrt')
            r.update(mode='krdanta',prefixes=array(args[0]),**self.root(args[1],env),krt=enum(args[2]))
        elif n=='taddhita' and len(args)==3:
            if args[1][:2]!=['T','::']:raise ValueError('not Taddhita alias')
            r.update(mode='taddhita',**self.stem(args[0],env),taddhita=enum(args[1]))
        elif re.fullmatch('sup_[1-7s][sdp]',n) and len(args)==3:
            r.update(mode='subanta',**self.stem(args[0],env),linga=enum(args[1]),vibhakti=dict(zip('1234567s','Prathama Dvitiya Trtiya Caturthi Panchami Sasthi Saptami Sambodhana'.split()))[n[-2]],vacana=dict(zip('sdp',['Eka','Dvi','Bahu']))[n[-1]])
        else:raise ValueError('unsupported helper or arity')
        return r,sorted(set(x.replace(' ','') for x in array(args[-1])))
def scan(path):
    ts=tokens(path.read_text()); xs=[x for x,_ in ts];i=0
    while i<len(xs)-5:
        if xs[i:i+1]==['fn'] and re.fullmatch(r'sutra_\d+_\d+_\d+(?:_\w+)?',xs[i+1]) and xs[i+2:i+5]==['(',')','{']:
            name=xs[i+1];j=i+5;depth=1
            while j<len(xs) and depth:
                depth+=(xs[j]=='{')-(xs[j]=='}');j+=1
            if depth:raise ValueError('unclosed function')
            # Require #[test] without nontrivial attributes.
            prior=xs[max(0,i-30):i]; last=max((k for k,v in enumerate(prior) if v=='}'),default=-1)
            attrs=prior[last+1:]
            label='.'.join(name.split('_')[1:4])
            yield label,name,ts[i+5:j-1],('ignore' in attrs or 'cfg' in attrs or 'should_panic' in attrs or not any(prior[k:k+4]==['#','[','test',']'] for k in range(len(prior))))
            i=j
        else:i+=1
def run(source,d):
    b=Bridge(d);rows=[];witness={};counts=collections.Counter()
    for path in sorted(source.glob('kashika_*.rs')):
        for label,fn,body,ignored in scan(path):
            xs=[t for t,_ in body]
            try:stmts=split(xs,';')
            except ValueError:counts['unparsed_functions']+=1;continue
            env={};safe=not ignored; offset=0
            for s in stmts:
                line=body[offset][1];offset+=len(s)+1
                if s[:1]==['let']:
                    # Only immutable fresh bindings. Reject dependent rebinding.
                    if len(s)>3 and re.fullmatch(r'\w+',s[1]) and s[2]=='=' and s[1] not in env:
                        env[s[1]]=s[3:]
                    else:safe=False
                    continue
                try:name,args=call(s)
                except ValueError:safe=False;continue
                if not name.startswith('assert_'):
                    safe=False;continue
                row=dict(file=path.name,line=line,function=fn,source_rule_id=label,helper=name)
                try:
                    if not safe:raise ValueError('ignored or nonliteral preceding control flow')
                    r,expected=b.request(name,args,env)
                    row.update(request=r,expected=expected)
                except (ValueError,KeyError,TypeError) as exc:
                    rows.append(dict(row,status='not_translated',reason=str(exc)));continue
                report=d.derive(r);actual=sorted({v['surface_slp1'] for v in report['variants']})
                status='exact' if actual==expected and report['status'] in ('derived','no_derivation_returned') else 'extra_only' if set(expected)<=set(actual) and report['status']=='derived' else 'different' if report['status'] in ('derived','no_derivation_returned') else report['status']
                ids=set()
                if status=='exact':
                    for variant in report['variants']:
                        for i,step in enumerate(variant['history']):
                            rid=step['canonical_rule_id']
                            if rid:
                                ids.add(rid)
                                if rid not in witness:witness[rid]=dict(rule_id=rid,request=r,variant_id=variant['id'],surface_slp1=variant['surface_slp1'],step_index=i,step=step,previous_step=variant['history'][i-1] if i else None,fixture={k:row[k] for k in ('file','line','function','source_rule_id')})
                rows.append(dict(row,status=status,backend_status=report['status'],actual=actual,missing=sorted(set(expected)-set(actual)),extra=sorted(set(actual)-set(expected)),observed_rule_ids=sorted(ids)))
    return rows,witness,counts
def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);args=p.parse_args()
    rows,witness,counts=run(args.source,Deriver())
    def save(name,value): (args.out/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
    save('fixture-results.json',rows);save('fixture-trace-witnesses.json',witness)
    summary=dict(status_counts=collections.Counter(x['status'] for x in rows),exact_label_ids=sorted({x['source_rule_id'] for x in rows if x['status']=='exact'}),exact_trace_ids=sorted(witness),not_translated_helpers=collections.Counter(x['helper'] for x in rows if x['status']=='not_translated'),parser_counts=counts)
    save('fixture-summary.json',summary);print('statuses',summary['status_counts'],'exact labels',len(summary['exact_label_ids']),'traces',len(witness))
if __name__=='__main__':main()
