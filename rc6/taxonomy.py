"""Read-only Alankar taxonomy and original rule provenance.

Taxonomy scope is not grammar coverage, normative certification, or a dispatch
table. Historical aliases resolve to original evidence, never execute a rule.
"""
import hashlib,json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FAMILIES=('clause','sentence','paragraph','workflow','special')
TAXONOMY=ROOT/'docs/rc6/ALANKAR_TAXONOMY.json'
REGISTER=ROOT/'research/rc6/cert44/ALANKAR_CONSOLIDATED_REGISTER.json'

def _load():
    """Read the pinned originals; refuse missing/duplicate/mismatched records."""
    scope=json.loads(TAXONOMY.read_text(encoding='utf8'))
    raw=REGISTER.read_bytes()
    if scope.get('schema')!='scl.rc6.alankar-taxonomy/1' or tuple(scope.get('primary_families',[]))!=FAMILIES:
        raise ValueError('taxonomy schema mismatch')
    if scope.get('register_sha256')!=hashlib.sha256(raw).hexdigest():
        raise ValueError('consolidated register changed; reclassify explicitly')
    old=json.loads(raw)
    original={r['id']:r for r in old['entries']}
    rows={r['register_id']:r for r in scope['entries']}
    if len(original)!=len(old['entries']) or len(rows)!=len(scope['entries']) or set(rows)!=set(original):
        raise ValueError('incomplete or duplicate taxonomy')
    if len({r['taxonomy_id'] for r in rows.values()})!=len(rows):
        raise ValueError('duplicate taxonomy identifier')
    if any(r['family'] not in FAMILIES or any(f not in FAMILIES or f==r['family'] for f in r['secondary_families']) for r in rows.values()):
        raise ValueError('invalid family')
    if dict(Counter(r['family'] for r in rows.values()))!=scope['counts'] or dict(Counter(r['kind'] for r in rows.values()))!=scope['kind_counts']:
        raise ValueError('taxonomy counts inconsistent')
    aliases={k:tuple(v) for k,v in old['aliases'].items()}
    for r in rows.values():
        k=r['taxonomy_id'];v=(r['register_id'],)
        if k in aliases and aliases[k]!=v:raise ValueError('taxonomy alias collision')
        aliases[k]=v
    if any(not v or len(set(v))!=len(v) or any(i not in rows for i in v) for v in aliases.values()):
        raise ValueError('unresolved alias')
    return scope,original,rows,aliases

def _entry(i,original,rows):
    return dict(original[i],**rows[i])

def list_alankar_rules(family=None,*,include_secondary=False,kind=None):
    """Return original evidence and one primary family per row.

    Optional cross-scope results are lookup views, not additional rule counts.
    Returned dictionaries are detached from disk; no semantics are executed.
    """
    if family is not None and family not in FAMILIES:raise ValueError('unknown Alankar family')
    scope,original,rows,_=_load()
    if kind is not None and kind not in scope['kind_counts']:raise ValueError('unknown record kind')
    return [_entry(i,original,rows) for i,r in rows.items()
            if (family is None or r['family']==family or include_secondary and family in r['secondary_families'])
            and (kind is None or kind==r['kind'])]

def resolve_alankar_rule(identifier):
    """Return every matching record, including historical multi-target labels.

    Unknown identifiers (including raw sutra IDs) return an empty list, not
    a guessed alias. Classical rules have their separate Pāṇinian inventory.
    """
    if not isinstance(identifier,str):raise ValueError('identifier must be text')
    _,original,rows,aliases=_load()
    return [_entry(i,original,rows) for i in aliases.get(identifier,())]

def taxonomy_summary():
    """Report inventory counts, not a claim of independent grammatical laws."""
    s,_,_,a=_load()
    return dict(families=s['counts'],kinds=s['kind_counts'],total=len(s['entries']),
                lookup_keys=len(a),scope='registered rows only',
                normative_certified=False)
