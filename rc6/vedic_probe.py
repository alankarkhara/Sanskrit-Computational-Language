"""Opt-in experimental Vedic derivation probe; never a classical fallback."""
from rc6.g2_backend import Deriver, PIN
from rc6.review import fingerprint
PROFILE="scl.rc6.cert1.vedic-probe/1"
PREFIXES=("pra","parā","apa","sam","anu","ava","nis","nir","dus","dur","vi","ā","ni","adhi","api","ati","su","ud","abhi","prati","pari","upa")
class VedicProbe:
    def __init__(self,deriver=None):
        self.d=deriver or Deriver();self.p=self.d.p
        self.v=self.p.Vyakarana(log_steps=True,is_chandasi=True,use_svaras=True,nlp_mode=False)
    def input(self,q):
        fields={"root_id","lakara","purusha","vacana","prefixes"}
        if not isinstance(q,dict) or set(q)!=fields or not isinstance(q["prefixes"],list) or len(q["prefixes"])>1 or any(x not in PREFIXES for x in q["prefixes"]):raise ValueError("outside experimental Vedic probe domain")
        root=self.d.root(q)
        return self.p.Pada.Tinanta(root,self.p.Prayoga.Kartari,self.d.enum(self.p.Lakara,q["lakara"]),self.d.enum(self.p.Purusha,q["purusha"]),self.d.enum(self.p.Vacana,q["vacana"]))
    def variant(self,r):
        v=dict(surface_slp1=r.text,history=[dict(source=s.source.name,code=s.code,result_slp1=list(s.result),canonical_rule_id=s.code if s.source==self.p.Source.Ashtadhyayi and s.code in self.d.registry else None) for s in r.history])
        return dict(v,id=fingerprint(v))
    def derive(self,q):
        try:raw=self.v.derive(self.input(q))
        except (TypeError,KeyError,ValueError):return dict(profile=PROFILE,status="unsupported",variants=[],authorized=False,executed=False)
        except BaseException as ex:
            if isinstance(ex,(KeyboardInterrupt,SystemExit,GeneratorExit)):raise
            return dict(profile=PROFILE,status="backend_error",error_type=type(ex).__name__,variants=[],authorized=False,executed=False)
        if len(raw)>512:return dict(profile=PROFILE,status="limit_exceeded",variants=[],authorized=False,executed=False)
        return dict(profile=PROFILE,backend_version=PIN,status="derived" if raw else "empty",variants=[self.variant(r) for r in raw],authorized=False,executed=False)
    def verify(self,c):
        if not isinstance(c,dict) or set(c)!={"rule_id","request","surface_slp1","variant_id","step_index","step_result_slp1","previous_result_slp1","profile"} or c["profile"]!=PROFILE or type(c["step_index"]) is not int or c["step_index"]<0:return False
        for v in self.derive(c["request"])["variants"]:
            if (v["surface_slp1"],v["id"])!=(c["surface_slp1"],c["variant_id"]):continue
            i=c["step_index"];steps=v["history"]
            if i<len(steps) and steps[i]["canonical_rule_id"]==c["rule_id"] and steps[i]["result_slp1"]==c["step_result_slp1"] and (steps[i-1]["result_slp1"] if i else None)==c["previous_result_slp1"]:return True
        return False
