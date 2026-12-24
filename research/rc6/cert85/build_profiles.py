"""Emit suffix tables from existing CERT82/83 profiles; no corpus observations."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from rc6 import vedic_inflection82 as v

def build():
    profiles={}
    def add(profile,voice,p,n,endings):
        profiles.setdefault(profile,{})[f"{voice}:{p}:{n}"]=[list(x) for x in endings]
    for voice,table in (("active",v.ACTIVE),("middle",v.MIDDLE)):
        for (p,n),options in table.items():
            add("subjunctive",voice,p,n,options)
            extra=list(options)
            if (voice,p,n)==("active",1,3):extra += [("AmA","metrical_lengthening_ma"),("Amasi","extended_primary_ending_hypothesis")]
            if (voice,p,n)==("active",2,3):extra += [("aTA","metrical_hypothesis")]
            add("metrical_subjunctive",voice,p,n,extra)
    for profile,table in (("augmentless_root",v.ROOT_AUGMENTLESS),("root_primary_dual",v.ROOT_PRIMARY_DUAL),("thematic_indicative",v.THEMATIC_INDICATIVE),("thematic_imperative",v.THEMATIC_IMPERATIVE)):
        for (voice,p,n),options in table.items():add(profile,voice,p,n,[(e,profile) for e in options])
    add("root_optative_middle","middle",1,3,[("Imahi","pure_optative_middle")])
    add("si_imperative","active",2,1,[("zi","source_scoped_si_imperative")])
    add("weak_middle_plural","middle",3,3,[("ate",None),("ata",None)])
    add("perfect_active_dual","active",2,2,[("aTus",None)])
    add("perfect_active_dual","active",3,2,[("atus",None)])
    add("metrical_imperative","active",2,3,[("ta",None),("tA",None)])
    return profiles

if __name__=="__main__":
    target=ROOT/"rc6-native/scl-cert-runner/src/historical85-profiles.json"
    content=json.dumps(build(),indent=2,sort_keys=True)+"\n"
    if "--check" in sys.argv:
        if target.read_text()!=content:raise SystemExit("historical profile tables drifted")
    else:target.write_text(content)
