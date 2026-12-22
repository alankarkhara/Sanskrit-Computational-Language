"""CERT3 exact-source fixture adapter. Separate from production G2.
Raw and explicitly supported upstream-filter comparisons are both preserved.
No assumed equivalence of an unconditioned and an artha-constrained request.
"""
from rc6.kashika_cert import Bridge,scan,split,call,literal,array,enum,stripref,SAN,TIN,LA,tokens
from rc6.g2_backend import Deriver
from rc6.review import fingerprint
import re,json,collections,argparse,pathlib
ROOTS={'d':None,'d_kutadi':'Kutadi','d_akusmiya':'Akusmiya','d_adhrshiya':'Adhrshiya','d_ghatadi':'Ghatadi'}
class LiteralDeriver(Deriver):
    """Only explicit literal inputs; no lexical inference or automatic repair."""
    def root(self,r):
        if 'literal_root' not in r:return super().root(r)
        x=r['literal_root']
        if set(x)!={'aupadeshika','gana','antargana'} or not re.fullmatch(r'[a-zA-Z~^\\/]+',x['aupadeshika']) or len(x['aupadeshika'])>80:raise ValueError('invalid explicit root')
        aga=self.enum(self.p.Antargana,x['antargana']) if x['antargana'] else None
        return self.p.Dhatu.mula(x['aupadeshika'],self.enum(self.p.Gana,x['gana']),antargana=aga,
            prefixes=[self.slp(s,'SLP1') for s in r.get('prefixes',[])],sanadi=[self.enum(self.p.Sanadi,s) for s in r.get('sanadi',[])])
    def stem(self,r):
        if 'stem_expr' not in r:return super().stem(r)
        x=r['stem_expr']
        if x['mode']=='krdanta':return self.p.Pratipadika.krdanta(self.root(x),self.enum(self.p.Krt,x['krt']))
        if x['mode']=='taddhita':return self.p.Pratipadika.taddhitanta(self.stem(x),self.enum(self.p.Taddhita,x['taddhita']))
        raise ValueError('unsupported nested stem')
    def input(self,r):
        p=self.p;m=r['mode']
        if m=='tinanta':
            return p.Pada.Tinanta(self.root(r),self.enum(p.Prayoga,r['prayoga']),self.enum(p.Lakara,r['lakara']),self.enum(p.Purusha,r['purusha']),self.enum(p.Vacana,r['vacana']),dhatu_pada=self.enum(p.DhatuPada,r['dhatu_pada']) if 'dhatu_pada'in r else None)
        if m=='subanta':return p.Pada.Subanta(self.stem(r),self.enum(p.Linga,r['linga']),self.enum(p.Vibhakti,r['vibhakti']),self.enum(p.Vacana,r['vacana']))
        if m=='krdanta':return p.Pratipadika.krdanta(self.root(r),self.enum(p.Krt,r['krt']))
        if m=='taddhita':return p.Pratipadika.taddhitanta(self.stem(r),self.enum(p.Taddhita,r['taddhita']))
        raise ValueError('unsupported literal mode')
class LiteralBridge(Bridge):
    def root(self,xs,env,depth=0):
        if depth>10:raise ValueError('recursive root')
        xs=stripref(xs)
        if len(xs)==1 and xs[0] in env:return self.root(env[xs[0]],env,depth+1)
        name,args=call(xs)
        if name in ROOTS and len(args)==2:
            # Source d() constructs a mula without registered antargana, while
            # d_kutadi() etc specify it. Preserve precisely this distinction.
            return {'literal_root':dict(aupadeshika=literal(args[0]),gana=enum(args[1]),antargana=ROOTS[name])}
        if name in SAN and len(args)==1:return dict(self.root(args[0],env,depth+1),sanadi=SAN[name])
        raise ValueError('unsupported root constructor')
    def stem(self,xs,env,depth=0):
        if depth>10:raise ValueError('recursive stem')
        xs=stripref(xs)
        if len(xs)==1 and xs[0] in env:return self.stem(env[xs[0]],env,depth+1)
        if len(xs)==1:return dict(stem=literal(xs),stem_kind='basic')
        name,args=call(xs)
        if name in ('nyap','phit') and len(args)==1:return dict(stem=literal(args[0]),stem_kind='nyap' if name=='nyap' else 'basic')
        if name=='krdanta' and len(args)==3 and args[2][:2]==['Krt','::']:
            return dict(stem_expr=dict(mode='krdanta',prefixes=array(args[0]),**self.root(args[1],env),krt=enum(args[2])))
        if name=='taddhitanta' and len(args)==2 and args[1][:2]==['T','::']:
            return dict(stem_expr=dict(mode='taddhita',**self.stem(args[0],env,depth+1),taddhita=enum(args[1])))
        raise ValueError('unsupported stem expression')
    def request(self,name,args,env):
        if name in ('assert_has_pum','assert_has_stri') and len(args)==2:
            name,args='assert_has_sup_1s',[args[0],['Pum' if name=='assert_has_pum' else 'Stri'],args[1]]
        return super().request(name,args,env)
def partial_filter(mode,variants):
    # Rust helper has three predicates, two are defined solely by surface form.
    # The third uses rule_choices(), absent from Python 0.4.0: don't emulate it.
    out=[]
    for v in variants:
        t=v['surface_slp1']
        if mode in ('tinanta','subanta') and t.endswith(('d','q','g','b')):continue
        if mode in ('tinanta','subanta','krdanta') and 'cS' in t:continue
        out.append(v)
    return out
def classify(expected,actual,backend):
    if backend not in ('derived','no_derivation_returned'):return backend
    if actual==expected:return 'exact'
    if set(expected)<=set(actual):return 'extra_only'
    return 'different'
def run(source,d):
    rows=[];witness={};b=LiteralBridge(d)
    for path in sorted(source.glob('kashika_*.rs')):
      for label,fn,body,ignored in scan(path):
        # Expand one exact-reviewed local forwarding helper, including its
        # scope-specific BaseKrt glob. No arbitrary Rust interpretation.
        local_tfc=False
        if path.name=='kashika_7_2.rs' and fn=='sutra_7_2_10':
            definition=[x for x,_ in tokens('fn assert_has_tfc(p: &[&str], dhatu: &Dhatu, expected: &[&str]) { assert_has_krdanta(p, dhatu, Krt::tfc, expected); } use Krt::*;')]
            if [x for x,_ in body[:len(definition)]]==definition:
                local_tfc=True;body=body[len(definition):]
        xs=[t for t,_ in body]
        try:stmts=split(xs,';')
        except ValueError:continue
        env={};safe=not ignored;offset=0
        for s in stmts:
            line=body[offset][1];offset+=len(s)+1
            if s[:1]==['let']:
                if len(s)>3 and re.fullmatch(r'\w+',s[1]) and s[2]=='=' and s[1] not in env:env[s[1]]=s[3:]
                else:safe=False
                continue
            try:name,args=call(s)
            except ValueError:safe=False;continue
            if not name.startswith('assert_'):safe=False;continue
            row=dict(file=path.name,line=line,function=fn,source_rule_id=label,helper=name)
            try:
                if not safe:raise ValueError('ignored or nonliteral preceding control flow')
                # Local helper definitions are only verified for chapter 4.1.
                if name in ('assert_has_pum','assert_has_stri') and path.name!='kashika_4_1.rs':raise ValueError('unverified local helper')
                mapped_name,mapped_args=name,args
                if local_tfc and name=='assert_has_tfc' and len(args)==3:
                    mapped_name,mapped_args='assert_has_krdanta',[args[0],args[1],['Krt','::','tfc'],args[2]]
                elif local_tfc and name=='assert_has_krdanta' and len(args)==4 and len(args[2])==1:
                    mapped_args=[args[0],args[1],['Krt','::',args[2][0]],args[3]]
                r,expected=b.request(mapped_name,mapped_args,env);row.update(request=r,expected=expected)
            except (ValueError,KeyError,TypeError) as exc:
                rows.append(dict(row,status='not_translated',reason=str(exc)));continue
            report=d.derive(r);raw=report['variants'];filtered=partial_filter(r['mode'],raw)
            actual=sorted({v['surface_slp1'] for v in raw});fa=sorted({v['surface_slp1'] for v in filtered})
            rawstatus=classify(expected,actual,report['status']);status=classify(expected,fa,report['status']);ids=set()
            # Include only matching sets under explicitly identified profile.
            if status=='exact' or rawstatus=='exact':
                selected=raw if rawstatus=='exact' else filtered
                for variant in selected:
                    for i,step in enumerate(variant['history']):
                        rid=step['canonical_rule_id']
                        if rid:
                            ids.add(rid)
                            if rid not in witness:witness[rid]=dict(rule_id=rid,request=r,expected=expected,profile='raw' if rawstatus=='exact' else 'surface_filtered',variant_id=variant['id'],surface_slp1=variant['surface_slp1'],step_index=i,step=step,previous_step=variant['history'][i-1] if i else None,fixture={k:row[k] for k in ('file','line','function','source_rule_id')})
            rows.append(dict(row,status=rawstatus,partial_filter_status=status,actual=actual,partial_filter_actual=fa,excluded=sorted(set(actual)-set(fa)),missing=sorted(set(expected)-set(actual)),extra=sorted(set(actual)-set(expected)),backend_status=report['status'],observed_rule_ids=sorted(ids)))
    return rows,witness
def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);a=p.parse_args();d=LiteralDeriver()
    rows,ws=run(a.source,d)
    for name,o in [('fixture-results',rows),('fixture-witnesses',ws)]: (a.out/(name+'.json')).write_text(json.dumps(o,indent=2)+'\n')
    print('raw',collections.Counter(x['status'] for x in rows))
    print('partial filter',collections.Counter(x.get('partial_filter_status',x['status']) for x in rows))
    print('trace IDs',len(ws))
    for rid,w in ws.items():
        rep=d.derive(w['request']);vv=rep['variants'] if w['profile']=='raw' else partial_filter(w['request']['mode'],rep['variants'])
        assert sorted({v['surface_slp1'] for v in vv})==w['expected']
        v=next(v for v in vv if v['id']==w['variant_id']);i=w['step_index']
        assert v['history'][i]==w['step'] and v['history'][i]['canonical_rule_id']==rid
        assert (v['history'][i-1] if i else None)==w['previous_step']
    print('Replay verified:',len(ws))
if __name__=='__main__':main()
