"""Index unfinished native obligations without treating source text as evidence."""
import argparse,json,re
from collections import Counter,defaultdict
from pathlib import Path
RULE=re.compile(r'"([1-8]\.[1-4]\.\d+)"')
def index(source, gaps, fixtures, taxonomy):
    """Join exact source locations and fixture IDs to remaining ledger rows.

    Lexical source scanning is deliberately conservative, not a Rust parser.
    Candidate sites still require live native traces and normative review.
    """
    root=Path(source); ids=set(gaps); hits=defaultdict(list); tests=defaultdict(list)
    for f in sorted(root.rglob('*.rs')):
        rel=f.relative_to(root).as_posix()
        for n,line in enumerate(f.read_text().splitlines(),1):
            for rid in sorted(set(RULE.findall(line)) & ids):
                kind='comment' if line.lstrip().startswith(('//','/*','*')) else 'metadata' if rel.startswith('args/') or Path(rel).name in ('ganapatha.rs','vyakarana_lisp_artha.rs','vyakarana_lisp_vocab.rs') else 'candidate_code'
                hits[rid].append(dict(path=rel,line=n,kind=kind))
    for r in fixtures:
        if r.get('source_rule_id') in ids:
            tests[r['source_rule_id']].append(dict(file=r['file'],line=r['line'],status=r['status'],helper=r['helper']))
    byid={r['rule_id']:r for r in taxonomy}
    rows=[]
    for rid in gaps:
        refs=hits[rid];fs=tests[rid]
        category='candidate_native_source' if any(r['kind']=='candidate_code' for r in refs) else 'fixture_available_no_code_literal' if fs else 'no_literal_or_indexed_fixture'
        rows.append(dict(rule_id=rid,source_taxonomy=byid[rid]['source_taxonomy'],category=category,native_source_locations=refs,fixture_locations=fs,independent_normative_certified=False))
    return rows
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for a in ('rust_src','gaps','fixtures','taxonomy','output'):p.add_argument(a)
    a=p.parse_args()
    rows=index(a.rust_src,json.load(open(a.gaps)),json.load(open(a.fixtures)),json.load(open(a.taxonomy))['rows'])
    report=dict(total=len(rows),categories=dict(Counter(r['category'] for r in rows)),rows=rows)
    Path(a.output).write_text(json.dumps(report,indent=2)+'\n')
    print(report['categories'])
if __name__=='__main__':main()
