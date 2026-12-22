"""Pinned textual/lexical inventory, independent from claims of coded rules."""
from pathlib import Path
import csv,hashlib,json
from rc6.c5_catalog import build as c5
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"docs/rc6/g1-source"
UPSTREAM_COMMIT="13beec79245b566eb5c10b2eca572945c4f3de92"
# Sanskrit Library labels 8.3.199 immediately after 8.3.118; same SLP1
# text as Vidyut 8.3.119 and other traditional numbering. Preserve both.
EXPECTED_FILES={
 "sutrapatha.tsv":"c343720a6b8b9bd2a1ce0b0a89ca405a07b8aaa5",
 "dhatupatha.tsv":"ac74fcdde33e69f393859a38f571bccfb77234a5",
 "dhatupatha-ganasutras.tsv":"facc90546f68c827d36e72be66a0b37233a987e2",
 "unadipatha.tsv":"92056144bc685d60663f82f70c950d8e4f775894",
 "linganushasanam.tsv":"45b6f447573167cb57a6f6aedb323b7ef3485207",
 "phit-sutras.tsv":"aa3b1b021950c68daeb9c617265392f42823c326",
 "README.md":"ca28a9614da87811b05f9baab009b5db7e8c05bb"}
ALIASES={"8.3.199":"8.3.119"}
ALIAS_EVIDENCE={"legacy_text":"nivyaBiByo'qvyavAye vA Candasi",
    "legacy_url":"https://sanskritlibrary.org/grammatical/data/A.8.3.199.html",
    "comparison_url":"https://brijs.github.io/ashtadhyayi-explorer/sutra/8.3.119/",
    "status":"text-matched numbering discrepancy; retain legacy ID"}
def source_manifest(directory=DATA):
    p=Path(directory);meta=json.loads((p/"provenance.json").read_text())
    if meta["commit"]!=UPSTREAM_COMMIT:raise ValueError("unpinned upstream data")
    if {k:v["git_blob_sha"] for k,v in meta["files"].items()}!=EXPECTED_FILES:raise ValueError("source manifest differs from pinned blobs")
    for n,a in meta["files"].items():
        if Path(n).name!=n:raise ValueError("invalid source path")
        b=(p/n).read_bytes()
        digest=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
        if digest!=a["git_blob_sha"]:raise ValueError("source blob mismatch: "+n)
    return meta
def read_tsv(name,directory=DATA):
    with (Path(directory)/name).open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f,delimiter="\t"))
    if not rows or len({r["code"] for r in rows})!=len(rows):raise ValueError("duplicate/empty "+name)
    return rows
def canonical_id(legacy_id):return ALIASES.get(legacy_id,legacy_id)
def build():
    source_manifest()
    text={x["code"]:x["text"] for x in read_tsv("sutrapatha.tsv")}
    old=c5()
    prior={canonical_id(r["sutra_id"]):r for r in old}
    if len(prior)!=len(old) or set(text)!=set(prior) or any(not t for t in text.values()):
        raise ValueError("edition crosswalk is not one-to-one")
    if text["8.3.119"]!=ALIAS_EVIDENCE["legacy_text"]:raise ValueError("numbering witness mismatch")
    explicit={r["id"]:r for r in json.loads((ROOT/"grammar/sutra_registry.json").read_text())["rules"]}
    rows=[]
    for key in sorted(text,key=lambda s:tuple(map(int,s.split(".")))):
        r=prior[key];m=explicit.get(key,{})
        rows.append(dict(canonical_id=key,legacy_sanskrit_library_id=r["sutra_id"],text_slp1=text[key],
            source_commit=UPSTREAM_COMMIT,source_path="vidyut-prakriya/data/sutrapatha.tsv",
            numbering_status="text_matched_discrepancy" if key!=r["sutra_id"] else "same_id",
            native_classification=r["audit_classification"],kind=m.get("kind","unreviewed"),
            dependency_ids=m.get("dependencies",None),dependency_scope=m.get("scope",None),
            dependency_status="local_declared_not_exhaustive" if m else "unreviewed",
            scholarly_status="pending",external_execution_status="not_yet_observed",full_rule_certification=False))
    return rows
def root_inventory():
    source_manifest()
    rows=read_tsv("dhatupatha.tsv");out=[]
    for r in rows:
        gana,seq=r["code"].split(".")
        is_root=r["dhatu"]!="-"
        if is_root and not r["artha"]:raise ValueError("missing root gloss")
        out.append(dict(code=r["code"],gana_code=gana,aupadeshika_slp1=r["dhatu"],artha_slp1=r["artha"],
                        status="root_entry" if is_root else "nonroot_placeholder"))
    return out
def summary(rows,roots):
    import collections
    return dict(textual_ids=len(rows),legacy_exact_id_matches=sum(r["canonical_id"]==r["legacy_sanskrit_library_id"] for r in rows),
        numbering_discrepancies=[dict(canonical=r["canonical_id"],legacy=r["legacy_sanskrit_library_id"],evidence=ALIAS_EVIDENCE) for r in rows if r["numbering_status"]!="same_id"],
        locally_declared_dependency_rows=sum(r["dependency_status"]!="unreviewed" for r in rows),
        dependency_review_pending=sum(r["dependency_status"]=="unreviewed" for r in rows),
        root_catalog_rows=len(roots),root_entries=sum(x["status"]=="root_entry" for x in roots),
        nonroot_placeholders=sum(x["status"]!="root_entry" for x in roots),
        roots_by_gana=dict(collections.Counter(x["gana_code"] for x in roots if x["status"]=="root_entry")),
        ancillary_rows={n:len(read_tsv(n)) for n in ("dhatupatha-ganasutras.tsv","unadipatha.tsv","linganushasanam.tsv","phit-sutras.tsv")},
        native_source_linked=sum(r["native_classification"]!="indexed_only" for r in rows),
        full_rule_certification=0)
if __name__=="__main__":
    import sys
    rows=build();roots=root_inventory()
    if len(sys.argv)>1:
        p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
        for n,x in [("G1-RULE-TEXT-REGISTER.json",rows),("G1-ROOT-REGISTER.json",roots)]:
            (p/n).write_text(json.dumps(x,ensure_ascii=False,indent=2))
    print(json.dumps(summary(rows,roots),indent=2))
