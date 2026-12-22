"""Source-linked rule taxonomy and explicit dependency graph (CERT1).

The referenced dataset is a curated annotation, not independently certified
truth. Never replace G1 sutra text or treat heading interval as rule order.
"""
import hashlib,json,re
from collections import Counter,defaultdict
from pathlib import Path
from rc6.g1_registry import build
from rc6.review import fingerprint
from vidyut import lipi

SCHEMA="scl.rc6.paninian-source-audit/1"
EXPECTED={
 "ashtadhyayi-metadata.jsonl":"4384f0ec2e9721e862dd4397846ffb363d4f666cfe716153c08977b578446db1",
 "literary-attestations.jsonl":"2046bb8ae986822a86e3b44b84f1bf09cb07e7aee50bf58dd8c13ce09856ca7e",
}
SOURCE_TYPE={"V":"vidhi","S":"samjna","AD":"adhikara","AT":"atidesha","P":"paribhasha"}
def order(r):return tuple(map(int,r.split(".")))
def read_pinned(directory,name):
    raw=(Path(directory)/name).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED[name]:raise ValueError("source extract digest mismatch: "+name)
    return [json.loads(l) for l in raw.decode("utf-8").splitlines()]
def norm_slp(s):return re.sub(r"\s+","",s)
def slp(s):return lipi.transliterate(s,lipi.Scheme.Devanagari,lipi.Scheme.Slp1)

def audit(directory,prior_ledger):
    src=read_pinned(directory,"ashtadhyayi-metadata.jsonl")
    att=read_pinned(directory,"literary-attestations.jsonl")
    g1={r["canonical_id"]:r for r in build()}
    rows={r["id"]:r for r in src};source_ids={r["source_id"]:r["id"] for r in src}
    prior={r["rule_id"]:r for r in prior_ledger}
    if len(src)!=len(rows) or len(src)!=len(source_ids) or set(rows)!=set(g1) or len(prior_ledger)!=len(prior) or set(prior)!=set(g1):raise ValueError("source edition mismatch")
    attest={r["id"]:r for r in att}
    if len(att)!=len(attest):raise ValueError("duplicate attestation id")
    heading_ends={};types={};issues=[];type_counts=Counter();type_annotated=Counter();raw_counts=Counter()
    for rid,r in rows.items():
        tags=[]
        for t in r["type"].split("##"):
            f=t.split("$")
            if not f or f[0] not in SOURCE_TYPE:raise ValueError("unknown source rule category")
            tag=dict(code=f[0],kind=SOURCE_TYPE[f[0]],descriptor=f[1] if len(f)>1 else "",raw=t)
            type_counts[tag["kind"]]+=1
            if len(f)!=3:issues.append(dict(rule=rid,kind="type_field_arity",raw=t))
            if f[0]=="AD":
                end=source_ids.get(f[2]) if len(f)==3 else None
                if end is None or order(end)<order(rid):raise ValueError("invalid declared heading end")
                heading_ends[rid]=end;tag["declared_end_inclusive"]=end
            tags.append(tag)
        types[rid]=tags
        for k in {t["kind"] for t in tags}:type_annotated[k]+=1
    graph={};self_markers=[];missing=[];scope_conflicts=[];compiled=[];closure={};edge_set=set()
    for rid in sorted(rows,key=order):
        r=rows[rid];deps=set();edges=[]
        for field in ("anuvritti","adhikara"):
            for token in filter(None,r[field].split("##")):
                f=token.split("$")
                if field=="anuvritti":
                    if len(f)!=2:raise ValueError("invalid anuvritti field")
                    target=source_ids.get(f[1])
                else:
                    if len(f)!=4:raise ValueError("invalid adhikara field")
                    target=".".join(f[1:])
                raw_counts[field]+=1
                e=dict(kind=field,source_rule=target,term=f[0],raw=token)
                if target not in rows:
                    missing.append(dict(rule=rid,**e));edges.append(dict(e,status="unresolved_target"));continue
                if rid==target:
                    if field!="adhikara":raise ValueError("unexpected anuvritti self-link")
                    self_markers.append(dict(rule=rid,**e));edges.append(dict(e,status="heading_self_marker"));continue
                if order(target)>=order(rid):raise ValueError("non-backward source dependency")
                deps.add(target);edge_set.add((rid,target,field));status="resolved_reference"
                if field=="adhikara":
                    end=heading_ends.get(target)
                    if end is None:
                        status="heading_type_unannotated";scope_conflicts.append(dict(rule=rid,heading=target,declared_end=None,kind=status))
                    elif order(rid)>order(end):
                        status="outside_declared_heading_interval";scope_conflicts.append(dict(rule=rid,heading=target,declared_end=end,kind=status))
                edges.append(dict(e,status=status))
        graph[rid]=sorted(deps,key=order)
        trans=set(deps)
        for d in deps:trans.update(closure[d])
        closure[rid]=trans
        text_match=norm_slp(slp(r["text_devanagari"]))==norm_slp(g1[rid]["text_slp1"])
        if not text_match:issues.append(dict(rule=rid,kind="source_text_variant",source_slp1=slp(r["text_devanagari"]),g1_slp1=g1[rid]["text_slp1"]))
        x=attest.get(rid)
        # A literary reference is not a replayable derivation or
        # independently validated example of applicability.
        compiled.append(dict(rule_id=rid,source_id=r["source_id"],text_match=text_match,
            source_text_devanagari=r["text_devanagari"],source_text_slp1=slp(r["text_devanagari"]),g1_text_slp1=g1[rid]["text_slp1"],
            taxonomy=types[rid],dependency_edges=edges,dependency_ids=graph[rid],transitive_dependency_count=len(trans),
            declared_heading_end=heading_ends.get(rid),source_padaccheda_present=bool(r["padaccheda"]),
            source_expanded_reading_present=bool(r["expanded"]),literary_attestation_count=x["count"] if x else 0,
            published_trace_status=prior[rid]["trace_status"],native_direct=prior[rid]["native_direct"],bounded_contract_status=prior[rid]["bounded_contract_status"],
            normative_dependency_review="pending",full_certified=False))
    if missing:raise ValueError("unresolved dependency target")
    # Audit source links outside edition; never silently reassign.
    example_orphans=[x for x in att if x["id"] not in rows]
    for x in att:
        if x["count"]!=len(x["examples"]):raise ValueError("attestation count mismatch")
    issue_rows={x["rule"] for x in issues}|{x["rule"] for x in scope_conflicts}
    # A local flag propagates through source links as a review priority, not
    # a claim that each dependent rule is linguistically wrong.
    affected={rid for rid in rows if rid in issue_rows or closure[rid]&issue_rows}
    for r in compiled:
        rid=r["rule_id"];r["source_metadata_review_status"]="local_issue" if rid in issue_rows else "dependency_issue" if rid in affected else "no_detected_structural_conflict"
        r["source_graph_digest"]=fingerprint([r["rule_id"],r["taxonomy"],r["dependency_edges"],r["source_text_slp1"]])
    scope_groups=defaultdict(list)
    for x in scope_conflicts:scope_groups[(x["heading"],x["kind"],x["declared_end"])].append(x["rule"])
    group_rows=[dict(heading=k[0],kind=k[1],declared_end=k[2],affected_rule_ids=v,edge_count=len(v)) for k,v in scope_groups.items()]
    summary=dict(schema=SCHEMA,edition_count=len(rows),exact_id_alignment=len(rows),text_equal=sum(x["text_match"] for x in compiled),
        text_variants=sum(x["kind"]=="source_text_variant" for x in issues),taxonomy_rows=len(types),taxonomy_assignments=dict(type_counts),taxonomy_distinct_rows=dict(type_annotated),
        padaccheda_rows=sum(x["source_padaccheda_present"] for x in compiled),expanded_rows=sum(x["source_expanded_reading_present"] for x in compiled),
        source_dependency_annotations=dict(raw_counts),source_rule_to_rule_typed_edges=len(edge_set),unique_dependency_pairs=sum(map(len,graph.values())),
        self_heading_markers=len(self_markers),unresolved_reference_targets=len(missing),strict_backward_nonself_graph=True,
        rules_with_nonself_dependencies=sum(bool(x) for x in graph.values()),rules_without_explicit_dependencies=sum(not x for x in graph.values()),
        declared_heading_ranges=len(heading_ends),scope_conflict_edges=len(scope_conflicts),scope_conflict_groups=len(group_rows),
        locally_flagged_metadata_rules=len(issue_rows),transitively_affected_review_priority=len(affected),
        attestation_source_rule_ids=len(att),attestation_source_examples=sum(x["count"] for x in att),aligned_attestation_rule_ids=sum(x["id"] in rows for x in att),
        aligned_attestation_examples=sum(x["count"] for x in att if x["id"] in rows),out_of_edition_example_rule_ids=[x["id"] for x in example_orphans],
        examples_with_missing_word_work_or_url=sum(not e.get("word") or not e.get("text") or not e.get("url") for x in att for e in x["examples"]),
        trace_replay_count=sum(x["trace_status"]=="verified_replay" for x in prior_ledger),native_direct_count=sum(x["native_direct"] for x in prior_ledger),
        native_or_trace_count=sum(x["native_direct"] or x["trace_status"]=="verified_replay" for x in prior_ledger),full_certified=0,release_gate="HOLD")
    return compiled,summary,issues,scope_conflicts,group_rows,example_orphans
