"""Reproducibly consolidate historical and current Alankar rules.
Run from repository root: python research/rc6/cert44/build_register.py
The original registry is not edited; row identities are preserved as aliases.
"""
import csv,json,hashlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
def read(p):
    with p.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
OLD=ROOT/'docs/rc5/SCL_RULE_REGISTER.csv'
def legacy_id(i):return 'AL-LEG-'+i.replace('/','--')
# Related integration mechanisms (not aliases of a single proved-equivalent
# rule). Each historical INT label retains its own stable lookup and targets.
INT={
 'INT-EN-01':['SCL-E444-ENGLISH-BRIDGE','SCL-E417-UNIFIED'],
 'INT-GRAM-01':['SCL-E420-PRODUCTIVE','RC5-G-GENERATED-NOMINAL'],
 'INT-DISC-01':['SCL-E416-DISCOURSE','SCL-E418-IMPLICIT','RC5-W-REFERENCE'],
 'INT-TEMPLATE-01':['SCL-E444-ENGLISH-BRIDGE','SCL-E416-DISCOURSE'],
 'INT-FORCE-01':['RC5-W-FORCE','SCL-E440-REVIEW'],
 'INT-TIME-01':['RC5-W-PRECISION','SCL-E436-CALENDAR','SCL-E423-DEPENDENCY'],
 'INT-EVID-01':['RC5-W-SIGNED-REVIEW','RC5-W-INDEPENDENT-CONTEXT','SCL-E440-REVIEW'],
 'INT-CALENDAR-01':['SCL-E436-CALENDAR'],
 'INT-CLARIFY-01':['SCL-E436-MINIMAX','SCL-E441-SIGNED-DIALOGUE','SCL-E445-LARGE-PARTITION'],
 'INT-SOURCE-01':['SCL-E441-SIGNED-DIALOGUE','SCL-E444-ENGLISH-BRIDGE'],
 'INT-HANDOFF-01':['SCL-E446-SOURCE-REPLAY','RC5-W-HANDOFF','RC5-C-REPLAY']}
def build():
    legacy=read(OLD);assert len(legacy)==128
    ops=json.loads((ROOT/'core080/operational_rules.json').read_text())['rules']
    rows=[];aliases={};anchors={}
    def alias(key,value):
        if key in aliases and aliases[key]!=value:raise ValueError('alias collision '+key)
        aliases[key]=value
    for r in legacy:
        i=r['identifier'];aid=legacy_id(i)
        srcs=[]
        for a in r['source'].split('; '):
            path=re.sub(r':\d+$','',a);p=ROOT/path
            if not p.is_file():raise ValueError('missing historical source '+path)
            if a!=path and int(a.rsplit(':',1)[1])>len(p.read_text().splitlines()):raise ValueError('missing source line '+a)
            srcs.append(path);anchors[path]=sha(p)
        row=dict(id=aid,classification='inherited_'+r['kind'],legacy_identifier=i,
             existing_identifier=r['existing_identifier'],name=r['name'],
             specification=r['requirement'],implementation=r['source'],test_evidence=r['evidence'],
             scope=r['scope'],dependencies='Original RC3/RC4/RC5 implementation and evidence boundary',
             limitations='Inherited register row; not a newly implemented or independently certified rule.',
             source_hashes={k:anchors[k] for k in sorted(set(srcs))})
        rows.append(row)
        alias(i,[aid]);alias(aid,[aid])
        if r['existing_identifier']:alias(r['existing_identifier'],[aid])
        # Preserve shorthand labels as aliases, not separate independent rules.
        if '/' in i:
            first,*rest=i.split('/');prefix=first.rsplit('-',1)[0]+'-'
            for a in [first]+[prefix+k for k in rest]:alias(a,[aid])
    for o in ops:
        assert o['id'] in aliases
        assert any(r['name']==o['scl_function'] and r['id'] in aliases[o['id']] for r in rows)
    text=(ROOT/'rc5/integration_docs/LANGUAGE_RULES.md').read_text()
    assert set(INT)==set(re.findall(r'^- (INT-[A-Z]+-\d+):',text,re.M))
    for label,targets in INT.items():alias(label,[legacy_id(i) for i in targets])
    for ep in ('cert42','cert43','cert44'):
        path=ROOT/f'research/rc6/{ep}/ALANKAR_RULE_REGISTER.csv'
        for r in read(path):
            aid=r['id'];assert aid not in aliases
            row=dict(id=aid,classification='original_rc6_extension',legacy_identifier='',existing_identifier='',
                 name=aid,specification=r['formal_specification'],implementation=r['implementation'],
                 test_evidence=r['test_evidence'],scope=r['scope'],dependencies=r['dependencies'],
                 limitations=r['limitations'],source_hashes={})
            rows.append(row);alias(aid,[aid])
    assert len({x['id'] for x in rows})==len(rows)
    assert all(a in {r['id'] for r in rows} for ids in aliases.values() for a in ids)
    return dict(schema='scl.rc6.alankar-register/1',legacy_register_sha256=sha(OLD),
                counts=dict(inherited_rows=len(legacy),new_rc6_rows=len(rows)-len(legacy),total_rows=len(rows),alias_keys=len(aliases),integration_labels=len(INT),native_operational_ids=len(ops)),
                source_hashes=anchors,entries=rows,aliases=aliases,
                limitations='Heterogeneous register rows; not a count of distinct linguistic laws or independent normative certifications. INT relationships are cross-references, not equivalence proofs.')
if __name__=='__main__':
    data=build();p=HERE/'ALANKAR_CONSOLIDATED_REGISTER.json'
    p.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')
    print(data['counts'])
