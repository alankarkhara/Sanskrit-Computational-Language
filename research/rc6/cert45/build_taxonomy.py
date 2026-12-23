"""Curated scope assignments, keyed by immutable CERT44 register identifiers.

The map is exhaustive for the frozen register, not all natural language.
New rows require explicit classification; never infer scope from a prefix.
"""
import hashlib,json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SOURCE=ROOT/'research/rc6/cert44/ALANKAR_CONSOLIDATED_REGISTER.json'
DEST=ROOT/'docs/rc6/ALANKAR_TAXONOMY.json'

# Explicit keys: row identifiers from CERT44, not mutable row positions.
GROUPS={
 'clause': {
  'typed_binding': '''SCL-RC3-NATIVE-UNIQUE-REFERENCE SCL-RC3-NATIVE-SAME-REFERENT SCL-RC3-NATIVE-NEEDS-ROLE SCL-RC4-NATIVE-UNIQUE-BINDING SCL-RC4-NATIVE-SAME-VOICE-ROLE-TUPLE RC5-W-REFERENCE SCL-E413-NATIVE SCL-E420-PRODUCTIVE''',
  'morphology_and_attachment_adapter': '''SCL-RC4-NATIVE-CONTROLLED-PANINIAN-PERSON RC5-G-AGREEMENT RC5-G-COMPOUND-CONTEXT RC5-G-GENERATED-NOMINAL RC5-G-MIXED-AGREEMENT RC5-G-SAHA RC5-G-VINA RC5-G-VOCATIVE''',
  'predicate_and_force': '''SCL-RC3-NATIVE-IS-ON SCL-RC3-NATIVE-HELD-BY RC5-W-FORCE AL-EN-001 AL-EN-003''',
  'quantifier_binding': '''AL-EN-002 AL-EN-004''',
  'candidate_retention': '''RC5-W-CANDIDATE-COLLECTION''',
 },
 'sentence': {
  'scope_and_connectives': '''SCL-RC4-NATIVE-SAME-SCOPE SCL-RC4-NATIVE-GUARD-STATUS RC5-W-GUARD SCL-E415-CONNECTIVES AL-SEN-001 AL-SEN-002 AL-SEN-003 AL-SEN-005 AL-SEN-006 AL-SEN-007''',
  'focus_and_prosody': '''SCL-RC4-NATIVE-EXCLUSIVE-FOCUS-ALLOWS SCL-RC4-NATIVE-PROSODY-CONTRAST-SUPPORTED SCL-RC4-NATIVE-PROSODY-IMPLIES-EXCLUSIVE''',
  'time_and_quantification': '''SCL-RC4-NATIVE-FITS-WINDOW RC5-W-PRECISION RC5-W-QUANTIFIED SCL-E414-QUANTIFIED SCL-E436-CALENDAR AL-SEN-004''',
  'clause_composition': '''SCL-E419-SUBORDINATE AL-CL-001''',
 },
 'paragraph': {
  'discourse_reference': '''SCL-RC4-NATIVE-FIRST-PERSON-REFERENCE SCL-RC4-NATIVE-REFERENCE-REVIEW-STATUS SCL-RC4-NATIVE-ANCHORED-REFERENCE-CANDIDATE SCL-E416-DISCOURSE SCL-E418-IMPLICIT AL-PAR-004''',
  'discourse_context': '''SCL-RC4-NATIVE-MAY-LOWER-DISCOURSE SCL-RC4-NATIVE-PROSE-EVENT-WORLD SCL-RC4-NATIVE-ARGUMENT-QUESTION-USAGE SCL-RC4-NATIVE-EXPLANATORY-CLAIM-KIND AL-PAR-001 AL-PAR-002 AL-PAR-003 AL-INT-005''',
  'whole_document_candidate_composition': '''SCL-E410-GRAPH SCL-E411-PARAGRAPH SCL-E417-UNIFIED SCL-E446-LOCAL-HYPOTHESES AL-INT-003''',
 },
 'workflow': {
  'binding_and_state': '''SCL-RC3-NATIVE-DELIVERY-BINDING SCL-RC3-NATIVE-SUPPORTED-EFFECT SCL-RC3-NATIVE-HOLDER-AFTER SCL-RC3-NATIVE-DELIVERY-STATUS SCL-RC4-NATIVE-REQUIRED-STATUS SCL-RC4-NATIVE-ALLOWED-SNAPSHOT SCL-RC4-NATIVE-QUANTITY-MATCHES SCL-RC4-NATIVE-INVERSE-TRANSFER SCL-RC4-NATIVE-INCLUDE-COMPLETED-MEMBER RC5-W-ORDERED-PREFIX RC5-W-SELECTION''',
  'dependency_and_control': '''SCL-RC3-NATIVE-MAY-CONTINUE SCL-RC3-NATIVE-READ-STATUS SCL-RC4-NATIVE-PRECEDES SCL-RC4-NATIVE-RETRY-SLOT-SEPARATED SCL-RC4-NATIVE-FOOTPRINTS-CONFLICT SCL-RC4-NATIVE-GUARD-COMMITTED-OUTCOME SCL-E412-EVENTS SCL-E423-DEPENDENCY SCL-E425-PARALLEL SCL-E426-CONTROL''',
  'operations_and_transactions': '''SCL-RC3-NATIVE-PUBLISH-OUTPUT SCL-E428-OPERATIONS SCL-E429-ATOMIC-WORKFLOW SCL-E434-TRANSACTION''',
  'authority_and_permissions': '''SCL-RC3-NATIVE-APPROVED SCL-RC3-NATIVE-AUTHORIZATION SCL-RC4-NATIVE-CAN-OVERRIDE SCL-RC4-NATIVE-ALLOWED-ACTION SCL-RC4-NATIVE-DOMAINS-OVERLAP SCL-RC4-NATIVE-CLAUSE-ANALYSIS-CONFERS-AUTHORITY SCL-E427-PERMIT SCL-E432-DELEGATION SCL-E445-EXECUTION-GATE SCL-E446-EXECUTION-REFUSAL AL-WF-001''',
 },
 'special': {
  'mathematics': '''RC5-W-CALC-DENY/EVIDENCE/REVIEW RC5-W-CALC-REPLAY RC5-W-CALC-SCHEMA/INPUT/TYPE/DOMAIN SCL-E421-PURE-COMPUTE SCL-E422-EXPRESSION SCL-E424-CACHE''',
  'clarification': '''SCL-RC3-NATIVE-CLARIFICATION-CONFLICT RC5-W-CLARIFICATION-CHAIN RC5-W-CLARIFICATION-SIGNATURE RC5-W-PENDING-CHALLENGE SCL-E436-MINIMAX SCL-E441-SIGNED-DIALOGUE SCL-E445-LARGE-PARTITION SCL-E446-WHOLE-CONFIRMATION AL-CMP-002 AL-INT-004''',
  'transport_and_replay': '''SCL-RC3-NATIVE-REPLAY-MATCHES RC5-C-CANONICAL RC5-C-EXTENDED RC5-C-REPLAY RC5-C-REVIEW-INTEROP RC5-C-WIRE RC5-C-WORKFLOW-WIRE RC5-W-CANDIDATE-SOURCE-REPLAY RC5-W-CANDIDATE-SUBSET-PRESERVE RC5-W-E5 RC5-W-HANDOFF RC5-W-INDEPENDENT-CONTEXT RC5-W-PROTECTED-REVIEW RC5-W-REVIEW-EDITION RC5-W-REVIEW-SCOPE-DISPATCH RC5-W-SIGNED-REVIEW RC5-W-WITNESS-DISCOVER RC5-W-WITNESS-REVALIDATE RC5-W-WITNESS-SCOPE SCL-E440-REVIEW SCL-E446-SOURCE-REPLAY AL-CMP-003 AL-CMP-004 AL-INT-002 AL-CMP-005''',
  'source_and_integration': '''RC5-W-PROPOSAL-ISOLATION SCL-E444-ENGLISH-BRIDGE SCL-E446-LOSSLESS-PROSE SCL-E446-FALLBACK-PARITY SCL-E446-ADVISORY-ISOLATION AL-SRC-001 AL-CMP-001 AL-INT-001''',
  'assurance': '''SCL-E430-AMBIGUITY-ASSURANCE SCL-E431-INDEPENDENT-COMPARATOR SCL-E433-INTAKE SCL-E435-ADAPTER SCL-E439-COMPARATOR SCL-E442-EVALUATION SCL-E446-MATCHED-BASELINE''',
 },
}
# Classical-linked adapter records describe local SCL integration only; the
# underlying Sanskrit rule stays in the separate Paninian inventory.
CLASSICAL_LINKS={'SCL-RC4-NATIVE-CONTROLLED-PANINIAN-PERSON':['1.4.105','1.4.108'],
 'RC5-G-COMPOUND-CONTEXT':['2.1.57','2.2.8','2.2.24','2.2.29','2.2.6'],
 'RC5-G-SAHA':['2.3.19','2.3.18'],'RC5-G-VINA':['2.3.32','2.3.28','2.3.31'],
 'RC5-G-VOCATIVE':['2.3.47','2.3.48','2.3.49']}
SECONDARY={
 'SCL-RC4-NATIVE-FIRST-PERSON-REFERENCE':['clause'],
 'SCL-RC4-NATIVE-REFERENCE-REVIEW-STATUS':['clause','special'],
 'SCL-RC4-NATIVE-CLAUSE-ANALYSIS-CONFERS-AUTHORITY':['clause'],
 'SCL-E414-QUANTIFIED':['clause','workflow'],
 'RC5-W-QUANTIFIED':['workflow'],
 'SCL-E417-UNIFIED':['clause','sentence','workflow'],
 'SCL-E419-SUBORDINATE':['paragraph'],
 'SCL-E444-ENGLISH-BRIDGE':['clause','sentence','paragraph'],
 'AL-CL-001':['clause'],
 'AL-INT-005':['workflow'],
 'AL-INT-003':['sentence','special'],
 'AL-WF-001':['special'],
 'AL-CMP-001':['clause','sentence','paragraph'],
 'AL-CMP-002':['sentence','paragraph'],
 'RC5-W-HANDOFF':['workflow'],
 'SCL-E440-REVIEW':['sentence','workflow'],
 'SCL-E421-PURE-COMPUTE':['workflow'],
 'SCL-E424-CACHE':['workflow'],
 }
def build():
    old=json.loads(SOURCE.read_text())
    by_key={r['legacy_identifier'] or r['id']:r for r in old['entries']}
    rows=[];seen=set()
    for layer,subgroups in GROUPS.items():
        for sub,keys in subgroups.items():
            for key in keys.split():
                if key in seen or key not in by_key:raise ValueError('duplicate or unknown key '+key)
                seen.add(key);r=by_key[key]
                kind=('assurance_policy' if sub=='assurance' else
                      'classical_linked_SCL_adapter' if key in CLASSICAL_LINKS else
                      'SCL_extension')
                # Scope-prefixed taxonomy name is an additive alias, not a code rename.
                tid='AL-'+layer.upper()+'-'+key.removeprefix('AL-').replace('/','--')
                rows.append(dict(taxonomy_id=tid,register_id=r['id'],family=layer,
                    subfamily=sub,secondary_families=SECONDARY.get(key,[]),
                    kind=kind,paninian_links=CLASSICAL_LINKS.get(key,[])))
    if seen!=set(by_key):raise ValueError('unclassified rows: '+str(sorted(set(by_key)-seen)))
    ids=[x['taxonomy_id'] for x in rows]
    if len(set(ids))!=len(ids):raise ValueError('taxonomy ID collision')
    return dict(schema='scl.rc6.alankar-taxonomy/1',register='research/rc6/cert44/ALANKAR_CONSOLIDATED_REGISTER.json',
        register_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        author='Alankar Sukhdev Singh Khara',
        primary_families=list(GROUPS),
        counts=dict(collections.Counter(x['family'] for x in rows)),
        kind_counts=dict(collections.Counter(x['kind'] for x in rows)),
        entries=rows,
        limitations='Administrative primary-scope classification; overlap is retained by secondary labels and prior source evidence. No normative or linguistic coverage claim.')
if __name__=='__main__':
    d=build();DEST.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');print(d['counts'],d['kind_counts'])
