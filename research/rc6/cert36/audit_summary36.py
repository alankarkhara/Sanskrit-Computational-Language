"""Conservatively extract new native IDs from exact historical test comparisons."""
import json,sys
from pathlib import Path
pending=set(json.loads(Path(sys.argv[1]).read_text()))
total=exact=0
found={}
for path in map(Path,sys.argv[2:]):
    if not path.is_file(): continue
    with path.open() as f:
        for line in f:
            r=json.loads(line)
            total+=1
            if not r['exact'] or r['expected']!=r['actual']:continue
            exact+=1
            for w in r['new_witnesses']:
                rid=w['rule_id']
                if rid in pending and rid not in found and w['surface'] in r['expected'] and rid in r['trace_rule_ids']:
                    found[rid]=dict(rule=rid,case=r['test'],passed=True,negative=None,gold=r['expected'],required_term=None,
                        witnesses=[dict(surface=w['surface'],before=w['previous'],after=w['result'])],
                        outputs=r['actual'],suite=path.name,evidence_class='fresh exact historical derivation')
for r in found.values():
    print('CERT36_AUDIT_WITNESS '+json.dumps(r,ensure_ascii=True))
print('CERT36_AUDIT_SUMMARY '+json.dumps(dict(comparisons=total,exact=exact,pending_ids_witnessed=len(found))))
