"""Opt-in pinned Vidyut derivation adapter. Not a clause parser."""
from importlib.metadata import version,PackageNotFoundError
import re
from rc6.g1_registry import DATA,source_manifest,root_inventory,build
from rc6.review import fingerprint
PIN="0.4.0"
MAX_VARIANTS=512
MAX_REQUESTS=4096
class BackendUnavailable(RuntimeError):pass
class Deriver:
    def __init__(self):
        try:
            if version("vidyut")!=PIN:raise BackendUnavailable("install exact vidyut=="+PIN)
            from vidyut import prakriya,lipi
        except (PackageNotFoundError,ImportError) as ex:raise BackendUnavailable("optional vidyut=="+PIN+" required") from ex
        self.p=prakriya;self.lipi=lipi;self.meta=source_manifest()
        self.roots={e.code:e for e in prakriya.Data(str(DATA)).load_dhatu_entries()}
        if set(self.roots)!={r["code"] for r in root_inventory() if r["status"]=="root_entry"}:
            raise BackendUnavailable("backend root ingestion mismatch")
        self.registry={r["canonical_id"]:r for r in build()}
        self.v=prakriya.Vyakarana(log_steps=True,is_chandasi=False,use_svaras=False,nlp_mode=False)
    def iast(self,s):return self.lipi.transliterate(s,self.lipi.Scheme.Slp1,self.lipi.Scheme.Iast)
    def slp(self,s,encoding):
        if not isinstance(s,str) or not 1<=len(s)<=80 or encoding not in ("IAST","SLP1","Devanagari"):raise ValueError("invalid word input")
        scheme={"IAST":self.lipi.Scheme.Iast,"SLP1":self.lipi.Scheme.Slp1,"Devanagari":self.lipi.Scheme.Devanagari}[encoding]
        out=self.lipi.transliterate(s,scheme,self.lipi.Scheme.Slp1)
        if not re.fullmatch(r"[aAiIuUfFxXeEoOkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshMH]+",out):raise ValueError("not a simple Sanskrit stem/prefix")
        return out
    @staticmethod
    def enum(t,key):
        if not isinstance(key,str):raise ValueError("enum key must be explicit")
        for x in t.choices():
            if key==x.name:return x
        raise ValueError("unknown "+t.__name__+" value")
    def root(self,r):
        e=self.roots.get(r["root_id"])
        if not e:raise ValueError("unknown root code (placeholder is not a root)")
        dhatu=e.dhatu
        prefixes=r.get("prefixes",[])
        if not isinstance(prefixes,list) or len(prefixes)>4:raise ValueError("invalid prefix list")
        if prefixes:dhatu=dhatu.with_prefixes([self.slp(x,r.get("encoding","IAST")) for x in prefixes])
        sanadi=r.get("sanadi",[])
        if not isinstance(sanadi,list) or len(sanadi)>3:raise ValueError("invalid sanadi list")
        if sanadi:dhatu=dhatu.with_sanadi([self.enum(self.p.Sanadi,x) for x in sanadi])
        return dhatu
    def stem(self,r):
        if r["stem_kind"] not in ("basic","nyap"):raise ValueError("explicit basic/nyap stem class required")
        stem=self.slp(r["stem"],r.get("encoding","IAST"))
        return self.p.Pratipadika.basic(stem) if r["stem_kind"]=="basic" else self.p.Pratipadika.nyap(stem)
    def input(self,r):
        if not isinstance(r,dict):raise ValueError("request must be object")
        p=self.p;m=r.get("mode");common={"mode","encoding"}
        req={"tinanta":{"root_id","lakara","prayoga","purusha","vacana"},"subanta":{"stem","stem_kind","linga","vibhakti","vacana"},
             "krdanta":{"root_id","krt"},"taddhita":{"stem","stem_kind","taddhita"},
             "krdanta_subanta":{"root_id","krt","linga","vibhakti","vacana"},
             "taddhita_subanta":{"stem","stem_kind","taddhita","linga","vibhakti","vacana"}}
        if m not in req or not req[m]<=set(r) or set(r)-req[m]-common-({"prefixes","sanadi"} if m in ("tinanta","krdanta","krdanta_subanta") else set())-({"dhatu_pada"} if m=="tinanta" else set()):raise ValueError("closed request fields")
        if m=="tinanta":
            if r["lakara"]=="Let":raise ValueError("Vedic leṭ outside classical profile")
            dp=self.enum(p.DhatuPada,r["dhatu_pada"]) if "dhatu_pada" in r else None
            return p.Pada.Tinanta(self.root(r),self.enum(p.Prayoga,r["prayoga"]),self.enum(p.Lakara,r["lakara"]),self.enum(p.Purusha,r["purusha"]),self.enum(p.Vacana,r["vacana"]),dhatu_pada=dp)
        if m=="subanta":return p.Pada.Subanta(self.stem(r),self.enum(p.Linga,r["linga"]),self.enum(p.Vibhakti,r["vibhakti"]),self.enum(p.Vacana,r["vacana"]))
        if m in ("krdanta","krdanta_subanta"):base=p.Pratipadika.krdanta(self.root(r),self.enum(p.Krt,r["krt"]))
        else:base=p.Pratipadika.taddhitanta(self.stem(r),self.enum(p.Taddhita,r["taddhita"]))
        if m.endswith("_subanta"):return p.Pada.Subanta(base,self.enum(p.Linga,r["linga"]),self.enum(p.Vibhakti,r["vibhakti"]),self.enum(p.Vacana,r["vacana"]))
        return base
    def derive(self,request):
        base=dict(schema="scl.rc6.g2.derivation/1",request=request,backend="vidyut",backend_version=PIN,data_commit=self.meta["commit"],authorized=False,executed=False,variants=[])
        try:raw=self.v.derive(self.input(request))
        except (ValueError,TypeError,KeyError):return dict(base,status="unsupported_request")
        except BaseException as ex:
            if isinstance(ex,(KeyboardInterrupt,SystemExit,GeneratorExit)):raise
            return dict(base,status="backend_error",error_type=type(ex).__name__)
        if len(raw)>MAX_VARIANTS:return dict(base,status="limit_exceeded")
        # Preserve every distinct derivational history, even identical surface strings.
        variants=[]
        for q in raw:
            steps=[dict(source=s.source.name,code=s.code,result_slp1=list(s.result),canonical_rule_id=s.code if s.source==self.p.Source.Ashtadhyayi and s.code in self.registry else None) for s in q.history]
            data=dict(surface_slp1=q.text,surface_iast=self.iast(q.text),history=steps)
            variants.append(dict(data,id=fingerprint(data)))
        return dict(base,status="derived" if variants else "no_derivation_returned",variants=variants)
    def inverse_finite(self,surface,requests,encoding="IAST"):
        """Inverse only over caller-declared finite request universe, full traces."""
        if not isinstance(requests,list) or len(requests)>MAX_REQUESTS:return dict(status="limit_exceeded",analyses=[])
        needle=self.slp(surface,encoding);out=[]
        for req in requests:
            report=self.derive(req)
            if report["status"] not in ("derived","no_derivation_returned"):
                return dict(status="incomplete_request_universe",analyses=[],blocked_request=req,reason=report["status"])
            for v in report["variants"]:
                if v["surface_slp1"]==needle:
                    out.append(dict(request=req,variant=v))
                    if len(out)>MAX_VARIANTS:return dict(status="limit_exceeded",analyses=[])
        return dict(status="ambiguous" if len(out)>1 else "single" if out else "no_match",analyses=out,universe_size=len(requests),authorized=False,executed=False)
