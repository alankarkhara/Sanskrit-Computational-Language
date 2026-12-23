"""Opt-in native G3 morphology backend; G2 validation/transliteration retained.
No silent fallback and no weakening of unsupported native requests.
"""
import re
from rc6.g2_backend import Deriver
from rc6.native_backend import NativeBackend, REV

def atom(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9_^~\\/'-]+",x):
        raise ValueError('nonliteral native atom')
    return x

class NativeClauseDeriver:
    def __init__(self,binary):
        self.compat=Deriver()
        self.native=NativeBackend(binary)
        self.meta=self.compat.meta
        self.profile_id='native-cert39:'+REV
    def slp(self,s,encoding):return self.compat.slp(s,encoding)
    def iast(self,s):return self.compat.iast(s)
    def root(self,r):
        d=self.compat.root(r)
        opts=' (vyatyAsa)'
        if d.antargana: opts+=' (antargana '+atom(str(d.antargana))+')'
        if d.prefixes:opts+=' (upasarga '+' '.join(map(atom,d.prefixes))+')'
        if d.sanadi:opts+=' (sanAdi '+' '.join(atom(str(x)) for x in d.sanadi)+')'
        return '(:DAtu ('+atom(d.aupadeshika)+' '+atom(str(d.gana))+')'+opts+')'
    def analyze_typed_relation(self,domain,facts):
        """Native, explicit-premise operation; never returns an invented surface."""
        a=self.native.derive(dict(mode='typed_relation',frame=dict(domain=domain,facts=dict(facts))))
        variants=a['variants']
        if len(variants)!=1 or 'analysis' not in variants[0]:
            return dict(domain=domain,status=a['status'],values=[],missing=[],trace=[],
                        backend='native',authorized=False,executed=False,reason=a.get('reason'))
        v=variants[0]
        return dict(v['analysis'],trace=v['history'],backend='native',
                    evidence_kind=v['evidence_kind'],authorized=False,executed=False)
    def analyze_typed_license(self,domain,facts):
        """Native scoped licensing. No silent fallback or surface inference."""
        a=self.native.derive(dict(mode='typed_license',frame=dict(domain=domain,facts=dict(facts))))
        variants=a['variants']
        if len(variants)!=1 or 'analysis' not in variants[0]:
            return dict(domain=domain,status=a['status'],value=[],pending=[],missing=[],
                        blocking_pending=[],blocked=[],trace=[],exhaustive=False,
                        backend='native',authorized=False,executed=False,reason=a.get('reason'))
        v=variants[0]
        return dict(v['analysis'],trace=[dict(h,rule_id=h['code']) for h in v['history']],
                    backend='native',evidence_kind=v['evidence_kind'],authorized=False,executed=False)
    def analyze_typed_phonology(self,domain,facts):
        """Native bounded phonology/recitation; never a free-prose inference."""
        a=self.native.derive(dict(mode='typed_phonology',frame=dict(domain=domain,facts=dict(facts))))
        variants=a['variants']
        if len(variants)!=1 or 'analysis' not in variants[0]:
            return dict(domain=domain,status=a['status'],value=[],pending=[],missing=[],
                        blocking_pending=[],blocked=[],trace=[],exhaustive=False,
                        backend='native',authorized=False,executed=False,reason=a.get('reason'))
        v=variants[0]
        return dict(v['analysis'],trace=[dict(h,rule_id=h['code']) for h in v['history']],
                    backend='native',evidence_kind=v['evidence_kind'],authorized=False,executed=False)
    def analyze_typed_context(self,domain,facts):
        """Native designation, compound and modality analysis on explicit premises."""
        a=self.native.derive(dict(mode='typed_context',frame=dict(domain=domain,facts=dict(facts))))
        variants=a['variants']
        if len(variants)!=1 or 'analysis' not in variants[0]:
            return dict(domain=domain,status=a['status'],value=[],missing=[],trace=[],
                        exhaustive=False,backend='native',authorized=False,executed=False,
                        reason=a.get('reason'))
        v=variants[0]
        return dict(v['analysis'],trace=[dict(h,rule_id=h['code']) for h in v['history']],
                    backend='native',evidence_kind=v['evidence_kind'],authorized=False,executed=False)
    def role_to_cases(self,facts,case_context):
        roles=self.analyze_typed_relation('karaka',facts)
        branches=[dict(role=role,case=self.analyze_typed_relation('case',
                  dict(case_context,relation='verbal_role',role=role))) for role in roles['values']]
        return dict(roles=roles,branches=branches,authorized=False,executed=False)
    def derive(self,r):
        try:
            self.compat.input(r) # validate closed fields, inventory and enums
            m=r['mode']
            if m=='tinanta':
                voice={'Kartari':'kartari','Karmani':'karmaRi','Bhave':'BAve'}[r['prayoga']]
                expr=f'(tiN {self.root(r)} ({r["lakara"]} {voice} {r["purusha"]} {r["vacana"]}))'
                req=dict(mode=m,expression=expr)
                if 'dhatu_pada' in r:req['dhatu_pada']=r['dhatu_pada']
            elif m=='krdanta':
                req=dict(mode='krdanta',expression=f'(kft {self.root(r)} {atom(r["krt"])})')
            elif m=='taddhita':
                kind='nyAp' if r['stem_kind']=='nyap' else 'prAtipadika'
                stem=f'(:{kind} {atom(self.slp(r["stem"],r.get("encoding","IAST")))})'
                req=dict(mode=m,expression=f'(tadDita {stem} {atom(r["taddhita"])})')
            elif m in ('subanta','krdanta_subanta'):
                if m=='subanta':
                    kind='nyAp' if r['stem_kind']=='nyap' else 'prAtipadika'
                    stem=f'(:{kind} {atom(self.slp(r["stem"],r.get("encoding","IAST")))})'
                else:stem=f'(:kft {self.root(r)} {atom(r["krt"])})'
                req=dict(mode='subanta',expression=f'(sup {stem} {r["linga"]} {r["vibhakti"]} {r["vacana"]})')
            else:raise ValueError('unsupported native clause mode')
        except (KeyError,TypeError,ValueError):
            return dict(status='unsupported_request',variants=[],request=r,authorized=False,executed=False)
        a=self.native.derive(req)
        return dict(a,typed_request=r,backend='native',variants=[dict(v,surface_iast=self.iast(v['surface_slp1'])) for v in a['variants']])
