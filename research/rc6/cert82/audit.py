"""Frozen-row diagnostic. Candidate selection uses metadata, never target spelling."""
import argparse, json, sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"cert80"))
from verify_rows import load,source_slp
from rc6.vedic_inflection82 import Request,generate,segment_native,generate_nonfinite
A,P,F="लुङ्-stem","लट्-stem","लिट्-stem"
# Lexical routes: explicit preformed stems, source citation, alternate cell.
# These are not claims of root-to-stem derivation. All rows in the exact
# lemma/cell scope are processed as alternatives independent of outcome.
W="Whitney Sanskrit Grammar"
K="Kümmel Vedische Verbliste"
ROUTES={
 (A,"dhā",2,1): [(W+" §836","DA","root_vowel",2,2,"middle","root_primary_dual")],
 (A,"gā",1,1): [(W+" §836","gA","root_vowel",1,1,"active","subjunctive")],
 (A,"indh",3,1): [(W+" §836 (explicit uncertainty)","iD","athematic",3,1,"middle","subjunctive")],
 (A,"kṛ",3,1): [(W+" §906","kAriz","athematic",3,1,"active","subjunctive")],
 (A,"yudh",3,1): [(W+" §906","yoDiz","athematic",3,1,"active","subjunctive")],
 (A,"bhū",2,2): [(W+" §§830,547; competing primary dual","BU","athematic",3,2,"active","root_primary_dual")],
 (A,"bhū",3,2): [(W+" §§830,547; competing primary dual","BU","athematic",2,2,"active","root_primary_dual")],
 (A,"prā",2,1): [(W+" §§830,544; competing augmentless root","prA","root_vowel",2,1,"active","augmentless_root")],
 (A,"trā",2,2): [(W+" §547; CERT81 historical trās stem","trAs","athematic",2,2,"middle","root_primary_dual")],
 (A,"krudh",1,3): [("Macdonell Vedic Grammar §515; Whitney §548","cukruDa","thematic",1,3,"active","metrical_subjunctive")],
 (A,"hu",2,1): [(W+" §624","ho","athematic",2,1,"active","si_imperative")],
 (P,"śru",2,1): [(W+" §624","Sro","athematic",2,1,"active","si_imperative")],
 (F,"jū",3,1): [("Monier-Williams s.v. jū; Whitney §562","jUjuv","athematic",3,1,"active","subjunctive")],
 (F,"gur",3,1): [(K+" s.v. jṛ, perfect stem; Whitney §562","jugur","athematic",3,1,"active","subjunctive")],
 (F,"mā",3,1): [("Macdonell Vedic Grammar for Students p.174 (aorist analysis)","mImay","athematic",3,1,"active","subjunctive")],
 (F,"pyā",2,2): [(W+" §676; §547 (competing reduplicated present)","pIpaya","thematic",3,2,"active","thematic_indicative")],
 (F,"pyā",2,3): [(W+" §676; imperative","pIpaya","thematic",2,3,"active","thematic_imperative")],
 (P,"pruṣ",3,1): [("RV 3.13.4; dhī lexical annotation; Whitney §562","pruzRav","athematic",3,1,"active","subjunctive")],
 (P,"tṛp",2,1): [("Sāyaṇa on RV 3.42.2 (optional Vedic ṇatva); Whitney §562","tfpRav","athematic",2,1,"active","subjunctive")],
 (P,"rā",3,1): [(W+" chapter IX: secondary a-stem rara, indicative alternative","rara","thematic",3,1,"middle","thematic_indicative")],
 (P,"kṛ",2,3): [(W+" §§547c,561: strengthened dual kṛṇvāite","kfRv","athematic",3,2,"middle","subjunctive")],
 (P,"jū",2,1): [("Monier-Williams s.v. jū/ju: junās","junA","root_vowel",2,1,"active","subjunctive")],
 (P,"yu",2,1): [("Monier-Williams/Apte s.v. yu; Vedic yuvāse","yuva","thematic",2,1,"middle","subjunctive")],
 (P,"yu",3,1): [("Apte s.v. yu: Vedic yuyavat; competing preformed reduplicated stem","yuyav","athematic",3,1,"active","subjunctive")],
 (P,"yu",3,3): [("Apte s.v. yu: Vedic reduplicated yuyav; Whitney §562","yuyav","athematic",3,3,"active","subjunctive")],
 (P,"śvi",1,3): [("Vedic-English Dictionary s.v. svi; Whitney §562; preformed stem hypothesis","SUSava","thematic",1,3,"active","subjunctive")],
 (P,"ṛdh",3,1): [("Whitney Roots s.v. ṛdh; infixed present stem","fRaD","athematic",3,1,"active","subjunctive")],
 (A,"ṛdh",2,2): [("Whitney Roots s.v. ṛdh; root aorist middle dual","fD","athematic",2,2,"middle","root_primary_dual")],
 (A,"mṛj",1,1): [(K+" s.v. mṛj; Goto 2013 p.118 (UZH AV 19.2.4 discussion)","mfkz","athematic",1,1,"active","subjunctive")],
 (P,"mṛ",1,1): [(K+" s.v. mṛ, root-aorist mar stem; competing aorist","mar","athematic",1,1,"middle","subjunctive")],
 (F,"van",2,1): [("UZH Atharvaveda edition 1.55.4; perfect parallel","vAvan","athematic",2,1,"active","subjunctive")],
 (A,"naś",3,1): [(K+" s.v. nakṣ; competing independent present lexeme","nakz","athematic",3,1,"active","subjunctive")],
 (A,"dā",3,1): [(K+" s.v. dās; competing independent present lexeme","dAs","athematic",3,1,"active","subjunctive")],
 (P,"kṛ",2,1): [(K+" s.v. kṛ; kir stem","kira","thematic",2,1,"active","subjunctive")],
 (P,"bhī",3,1): [(K+" s.v. bhī; thematic bhaya stem","Baya","thematic",3,1,"middle","subjunctive")],
 (P,"bhṛ",3,1): [(K+" s.v. bhṛ; passive bhriya stem","Briya","thematic",3,1,"middle","subjunctive")],
 (P,"tṛ",3,1): [(K+" s.v. tṛ; present tira stem","tira","thematic",3,1,v,"subjunctive") for v in ("active","middle")],
 (P,"mṛdh",3,1): [(K+" s.v. mṛdh; competing aorist","mfDa","thematic",3,1,"active","subjunctive")],
 (A,"ṛch",1,3): [("Sāyaṇa RV 8.21.16: √ṛ luṅ aṅ guṇa; competing √ṛ analysis","ar","athematic",1,3,"active","subjunctive")],
 (A,"sā",1,3): [(W+" §837b; competing optative or augmentless indicative","s","athematic",1,3,"middle","root_optative_middle"),(W+" §837b, competing augmentless root","sI","athematic",1,3,"middle","augmentless_root")],
 (P,"johav",3,3): [(K+" s.v. hu~hvā; intensive johuv stem","johuv","athematic",3,3,"middle","subjunctive")],
 (P,"pramī",1,3): [("Whitney §731; RV 8.48.9 and 10.2.4, pra-mina stem","pramina","thematic",1,3,"active","subjunctive")],
 (P,"svar",3,1): [("Monier-Williams s.v. svar (svarati); Whitney §562","svara","thematic",3,1,"active","subjunctive")],
 (P,"juṣ",3,1): [("RV 4.43.1, competing weak thematic juṣ stem","juza","thematic",3,1,"middle","subjunctive")],
 (P,"chaday",2,3): [("RV 1.165.12 padapāṭha chadaya, competing non-nasal stem","Cadaya","thematic",2,3,"active","subjunctive")],
 (P,"añj",3,2): [(W+" §§683,562; weak nasal stem hypothesis","aYj","athematic",3,2,"active","subjunctive")],
}
NONFINITE = {
 (A,"dṛś",2,1): (K+" s.v. dṛś: infinitive","dfkz","infinitive_ase"),
 (A,"sambhuj",1,1): (K+" s.v. bhuj; infinitive bhujam with sam prefix; preformed prefix hypothesis","saMBuj","infinitive_am"),
 (A,"sac",3,1): (W+" §897: active participle","sakz","active_participle_at"),
}
# Controlled hypotheses about alternative cells, from distinct personal
# endings in §§546–550, 562. No reannotation; native stem segmentation is
# derived only from native outputs, not source spellings or target surfaces.
CELLS={
 (P,"vad",3,2):[(2,2,"active")], (P,"smṛ",2,3):[(2,2,"active")],
 (P,"vid",2,3):[(2,2,"active")], (P,"mṛḍ",2,3):[(3,2,"active")],
 (P,"tan",3,2):[(1,2,"middle")], (P,"van",1,3):[(1,2,"active"),(1,3,"middle")],
 (P,"kṛ",2,3):[(3,2,"middle")], (A,"kṛ",3,1):[(2,1,"middle")],
 (P,"kram",1,3):[(1,3,"active")], (F,"mand",3,1):[(3,1,"active")],
 (P,"jṛ",3,1):[(3,1,"middle")], (A,"aś",3,1):[(3,1,"active")],
 (P,"pṛṇ",2,2):[(2,2,"middle")], (P,"nīḍay",2,1):[(2,1,"middle")],
 (A,"muc",3,1):[(3,1,"middle")],
 (P,"car",2,3):[(2,3,"active")], (P,"gamay",1,3):[(1,3,"active")],
}
def scope(group,row):
    f=row.split("\t")
    if len(f)!=10: raise ValueError("corpus schema")
    return (group,f[4],int(f[7]),int(f[8])),f[5:7]

def candidate_requests(group,row,native_outputs):
    key, qualifiers=scope(group,row)
    result=[]
    # Exact root/prefix tuple. gamay's causative source explicitly names gam.
    eligible=qualifiers==["",""] or (key==(P,"gamay",1,3) and qualifiers==["gam",""])
    if key==(A,"sambhuj",1,1) and qualifiers==["bhuj","sam"]:eligible=True
    if (key,qualifiers) in (((P,"johav",3,3),["hvā",""]),((P,"pramī",1,3),["mī","pra"]),((P,"chaday",2,3),["chand",""])):eligible=True
    if not eligible:return result
    for source,stem,kind,person,number,voice,profile in ROUTES.get(key,[]):
        q=Request(stem,kind,person,number,voice,profile)
        result.append({"lane":"source_stem","source":source,"request":asdict(q),
                       "native_donor":None,"report":generate(q)})
    if key in NONFINITE:
        source,stem,construction=NONFINITE[key]
        result.append({"lane":"source_nonfinite","source":source,"request":{"stem":stem,"construction":construction},
                       "native_donor":None,"report":generate_nonfinite(stem,construction)})
    for person,number,voice in CELLS.get(key,[]):
        for donor in sorted(set(native_outputs)):
            for stem,kind,original_voice in segment_native(donor,key[2],key[3]):
                profile="metrical_subjunctive" if key in ((P,"car",2,3),(P,"gamay",1,3)) else "subjunctive"
                q=Request(stem,kind,person,number,voice,profile)
                result.append({"lane":"native_segment_hypothesis","source":W+" §§546–550,562; lexical segmentation hypothetical",
                    "request":asdict(q),"native_donor":{"surface":donor,"original_voice":original_voice},
                    "report":generate(q)})
    return result

def residual(raw,alt,proxy):
    initial={k for k,r in raw.items() if r["status"]=="exact"}
    prior={k for k,r in alt.items() if r["exact_candidates"]}
    p={k for k,r in proxy.items() if r["surface_match"]}
    return set(raw)-initial-prior-p

def run(raw,alt,proxy):
    for key in sorted(residual(raw,alt,proxy)):
        requests=candidate_requests(*key,raw[key]["new_route_outputs"])
        tgt=source_slp(key[1].split("\t")[3])
        # Match only after generation, preserve all paths and failures.
        lanes=sorted({q["lane"] for q in requests if any(v["surface_slp1"]==tgt for v in q["report"]["variants"])})
        yield {"group":key[0],"source_row":key[1],"requests":requests,"matching_lanes":lanes,
               "independently_adjudicated":False,"production_authorized":False}

def summarize(raw,alt,proxy,records):
    actual={(r["group"],r["source_row"]):r for r in records}
    expected={(r["group"],r["source_row"]):r for r in run(raw,alt,proxy)}
    if actual!=expected or len(actual)!=len(records): raise ValueError("replay mismatch or scope tampering")
    matches=[r for r in records if r["matching_lanes"]]
    source=[r for r in matches if any(l.startswith("source_") for l in r["matching_lanes"])]
    return {"total":len(raw),"prior_combined":len(raw)-len(records),"strict_exact":sum(r["status"]=="exact" for r in raw.values()),
            "residual_rows":len(records),"attempted":sum(bool(r["requests"]) for r in records),
            "generated_paths":sum(len(r["requests"]) for r in records),
            "additional_source_stem_or_nonfinite":len(source),
            "additional_native_segmentation_only":len(matches)-len(source),
            "additional_diagnostic":len(matches),"combined_diagnostic":len(raw)-len(records)+len(matches),
            "remaining":len(records)-len(matches),
            "by_lane":dict(Counter(l for r in matches for l in r["matching_lanes"])),
            "matches":[{"group":r["group"],"source_row":r["source_row"],"lanes":r["matching_lanes"]} for r in matches],
            "independent_approvals":0,"release_authorized":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for field in ("raw","alt","proxy","output"): p.add_argument(field)
    args=p.parse_args()
    raw,alt,proxy=map(load,(args.raw,args.alt,args.proxy))
    records=list(run(raw,alt,proxy))
    Path(args.output).write_text("".join(json.dumps(r,ensure_ascii=False,sort_keys=True)+"\n" for r in records))
    print(json.dumps(summarize(raw,alt,proxy,records),ensure_ascii=False,indent=2))
