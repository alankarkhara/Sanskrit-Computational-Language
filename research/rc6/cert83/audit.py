"""CERT83: immutable historical residuals; no target-guided generation."""
import argparse,json,sys,unicodedata
from pathlib import Path
from dataclasses import asdict
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"cert80"))
from verify_rows import load,source_slp
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"cert81"))
from replay import native_replay
from rc6.vedic_inflection83 import Request,generate_prefixed
A,P,F="लुङ्-stem","लट्-stem","लिट्-stem"
W="Whitney Sanskrit Grammar"
K="Kümmel Vedische Verbliste"
# Key: original row group, lemma, original root field, prefix, person, number.
# Value: source, preselected stem, class, alternate person, number, voice,
# profile, prefix operation. Where classification differs it is a competing
# analysis, never an inferred replacement. Explicit stems are not generated
# from targets. A preformed historical stem is not evidence of its derivation.
R={
 (P,"anuseṣidh","sidh","anu",3,1):[(K+" s.v. sidh intensive; MW s.v. sidh also participle possibility","seziD","athematic",3,1,"active","subjunctive","anu")],
 (P,"man","","",3,3):[(K+" s.v. man, Pr4c; Whitney §550 weak middle plural","manav","athematic",3,3,"middle","weak_middle_plural",None)],
 (P,"āruj","ruj","ā",2,1):[(K+" s.v. ruj Pr2b; RV 10.44.9","ruja","thematic",2,1,"active","subjunctive","A")],
 (P,"titṛd","tṛd","",3,3):[("RV 10.74.4 desiderative stem; Whitney §562; restored edition short-vowel variant","titftsa","thematic",3,3,"active","subjunctive",None),("Same source, short-mode-sign alternative","titfts","athematic",3,3,"active","subjunctive",None)],
 (P,"pruṣ","","",1,1):[(K+" s.v. pruṣ Ao2a; Sāyaṇa RV 10.77.1 interprets plural; competing aorist stem","pruz","athematic",1,1,"active","subjunctive",None)],
 (P,"titṛps","tṛp","",3,1):[("Monier-Williams s.v. tṛp desiderative; Whitney §562","titfpsa","thematic",3,1,"active","subjunctive",None)],
 (P,"ādhṛṣ","dhṛṣ","ā",3,1):[(K+" s.v. dhṛṣ Pf dadharṣat(i); RV 2.41.8 and 8.27.9; competing perfect stem","daDarz","athematic",3,1,"active","subjunctive","A")],
 (P,"saṃgrah","grah","sam",2,1):[("Sāyaṇa RV 3.30.5; Pāṇinian hṛgrahor bhaś chandasi; Kümmel s.v. grabh stem","gfBRA","root_vowel",2,1,"active","subjunctive","sam")],
 (P,"ninits","nind","",3,1):[(K+" s.v. nind D; Whitney §562","ninitsa","thematic",3,1,"active","subjunctive",None)],
 (P,"barhay","bṛṃh","",1,1):[(K+" s.v. bṛh/barh K; Whitney §§543,562","barhaya","thematic",1,1,"active","subjunctive",None)],
 (P,"viṣ","","",2,1):[(K+" s.v. viṣ Pr3a reduplicated present","vivez","athematic",2,1,"active","subjunctive",None)],
 (P,"hvṛ","","",2,1):[(K+" s.v. hvar/hvṛ Ao5b juhuras; competing aorist","juhur","athematic",2,1,"active","subjunctive",None)],
 (P,"abhiyudh","yudh","abhi",2,1):[("Sāyaṇa RV 7.98.4 gloss abhiyudhyeḥ; competing active surface vs middle sense; yudh-ya stem","yuDya","thematic",2,1,"active","subjunctive","aBi")],
 (F,"ran","","",2,3):[("Whitney §549 lengthened secondary plural; Macdonell perfect imperative; Max Müller SBE 32 discussion of RV 1.171.1 (alternative aorist)","rarARa","thematic",2,3,"active","metrical_imperative",None)],
 (F,"unnī","nī","ut",2,2):[("Sāyaṇa RV 1.181.1, dual addressee; Whitney §547 primary dual; competing reduplicated present","ninI","athematic",2,2,"active","root_primary_dual","ud")],
 (A,"śās","","",2,1):[("Sāyaṇa RV 1.131.4, past interpretation; Whitney §§544,562 root śās","SAs","athematic",2,1,"active","subjunctive",None)],
 (A,"yu","","",3,3):[(K+" s.v. ²yu Ao1a RV 5.2.5; Whitney §562","yav","athematic",3,3,"middle","subjunctive",None)],
 (A,"yam","","",3,2):[(W+" §790 unreduplicated apparent perfect yamatus; §547 perfect dual; competing perfect","yam","athematic",3,2,"active","perfect_active_dual",None)],
}
PRONOUN=(P,"vī","","",1,1)
ENCODING=(A,"k\uffb1p","","",3,1)
# Whole lexical tuple + exact source occurrence, not general Unicode mapping.
PROVENANCE={
 PRONOUN:("10.27.9.1","3","Sāyaṇa RV 10.27.9 glosses vayam as we; native asmad nominative plural"),
 ENCODING:("10.157 [983].2.1","10","Macdonell Vedic Grammar §1; Whitney reduplicated aorist; RV 10.157.2 padapāṭha"),
}

def meta(group,row):
    f=row.split("\t")
    if len(f)!=10:raise ValueError("corpus schema")
    return (group,f[4],f[5],f[6],int(f[7]),int(f[8])),f[:2]

def requests(group,row,binary):
    key,loc=meta(group,row);out=[]
    for source,stem,kind,p,n,v,profile,prefix in R.get(key,[]):
        q=Request(stem,kind,p,n,v,profile)
        out.append({"lane":"historical_stem_hypothesis","source":source,"request":asdict(q),
                    "prefix":prefix,"report":generate_prefixed(q,prefix)})
    if key in PROVENANCE:
        verse,token,source=PROVENANCE[key]
        if loc!=[verse,token]:return out
        if key==PRONOUN:
            q={"mode":"subanta","expression":"(sup (:prAtipadika asmad) puM 1 bahu)","chandasi":True}
            response=native_replay(binary,q)
            out.append({"lane":"competing_native_nominal","source":source,"request":q,
                        "alternative_category":"pronoun_first_person_nominative_plural",
                        "report":response})
        if key==ENCODING:
            q=Request("cIkxpa","thematic",3,1,"active")
            out.append({"lane":"encoding_counterfactual","source":source,"request":asdict(q),
                        "report":generate_prefixed(q),"external_attested_spelling":"cīkḷpāti",
                        "malformed_codepoint":"U+FFB1","authorization":"unapproved_source_correction"})
    return out

def forms(r):
    report=r["report"]
    if r["lane"]=="competing_native_nominal":report=report["report"]
    return {v["surface_slp1"] for v in report["variants"]}

def run(raw,alt,proxy,prev,binary):
    original={(g,row) for (g,row),r in raw.items() if r["status"]=="exact"}
    previous=original|{k for k,r in alt.items() if r["exact_candidates"]}|{k for k,r in proxy.items() if r["surface_match"]}|{k for k,r in prev.items() if r["matching_lanes"]}
    for group,row in sorted(set(raw)-previous):
        candidates=requests(group,row,binary)
        target=source_slp(row.split("\t")[3])
        raw_matches=sorted({c["lane"] for c in candidates if target in forms(c)})
        encoding=None
        for c in candidates:
            if c["lane"]=="encoding_counterfactual":
                # Independent text attestation, not a general repair or
                # normalization of the original corpus. Check after generation.
                canonical=c["external_attested_spelling"]
                corrupted=row.split("\t")[3]
                if (corrupted.count("\uffb1")==1 and corrupted.replace("\uffb1","ḷ")==canonical
                    and source_slp(canonical) in forms(c)):
                    encoding={"original":corrupted,"external_spelling":canonical,"source_slp1":source_slp(canonical),
                              "raw_exact":False,"source_correction_authorized":False}
        yield {"group":group,"source_row":row,"requests":candidates,"matching_lanes":raw_matches,
               "encoding_counterfactual":encoding,"independently_adjudicated":False,"production_authorized":False}

def summarize(raw,alt,proxy,prev,records,binary):
    expected=list(run(raw,alt,proxy,prev,binary))
    if records!=expected:raise ValueError("replay mismatch or scope tampering")
    matched=[r for r in records if r["matching_lanes"]]
    enc=[r for r in records if r["encoding_counterfactual"] and not r["matching_lanes"]]
    return {"total":len(raw),"strict_exact":sum(r["status"]=="exact" for r in raw.values()),
            "prior_diagnostic":len(raw)-len(records),"residual_rows":len(records),
            "attempted":sum(bool(r["requests"]) for r in records),"new_exact_diagnostic":len(matched),
            "new_encoding_counterfactual":len(enc),"combined_raw_diagnostic":len(raw)-len(records)+len(matched),
            "accounted_including_encoding_counterfactual":len(raw)-len(records)+len(matched)+len(enc),
            "remaining_raw_diagnostic":len(records)-len(matched),
            "remaining_without_explanation":len(records)-len(matched)-len(enc),
            "independent_approvals":0,"release_authorized":False,
            "matches":[{"row":r["source_row"],"lanes":r["matching_lanes"],"encoding":r["encoding_counterfactual"]} for r in records]}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("raw","alt","proxy","previous","binary","output"):p.add_argument(name)
    a=p.parse_args()
    data=list(map(load,(a.raw,a.alt,a.proxy,a.previous)))
    records=list(run(*data,a.binary))
    Path(a.output).write_text("".join(json.dumps(r,ensure_ascii=False,sort_keys=True)+"\n" for r in records))
    print(json.dumps(summarize(*data,records,a.binary),ensure_ascii=False,indent=2))
