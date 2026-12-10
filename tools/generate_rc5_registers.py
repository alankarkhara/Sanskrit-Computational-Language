from pathlib import Path
import re, json, csv, hashlib, collections, shutil, ast, sys, zipfile
ROOT=Path(__file__).resolve().parents[1]; import os,argparse; parser=argparse.ArgumentParser(description='Regenerate RC5 source inventory and direct grammar probes'); parser.add_argument('--evidence',required=True,type=Path); args=parser.parse_args(); E=args.evidence.resolve(); os.chdir(ROOT); sys.path.insert(0,str(ROOT))
D=Path('docs/rc5'); D.mkdir(parents=True,exist_ok=True)
E.mkdir(parents=True,exist_ok=True)
def write(p,t): Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(t.strip()+'\n',encoding='utf-8')
def table(p,rows):
 with Path(p).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def loc(p,pattern):
 for i,l in enumerate(Path(p).read_text().splitlines(),1):
  if re.search(pattern,l):return f'{p}:{i}'
 raise ValueError((p,pattern))
def refkey(s):return tuple(map(int,s.split('.')))
# Reproduce earlier literal identifier inventory with exact documented inclusion.
refs=collections.defaultdict(list);rx=re.compile(r'(?<![\d.])[1-8]\.[1-4]\.\d{1,3}(?![\d.])')
for dd in ('grammar','morphology','core080','language','rc5'):
 for p in sorted(Path(dd).rglob('*')):
  if not p.is_file() or p.suffix not in {'.py','.scl','.json'} or p.name.startswith('test_'):continue
  if p.suffix=='.json' and (dd not in ('grammar','morphology') or p.name.endswith('results.json')):continue
  for i,l in enumerate(p.read_text(encoding='utf-8').splitlines(),1):
   for r in set(rx.findall(l)):refs[r].append(f'{p}:{i}')
assert len(refs)==119,len(refs)
# Actual derivation trace inventory, not a count of reference fields.
from grammar import verbal_059, foundations, sandhi_rc4, consonant_boundary_rc4, coverage065, nominal_productive_rc4
trace=collections.defaultdict(list); evidence=[]
for root in sorted(verbal_059.ROOTS):
 for person,num in sorted(verbal_059.CELLS):
  c=verbal_059.derive(root,person,num); assert verbal_059.verify(c)
  label=f'{root}/{person}/{num}'
  for s in c['payload']['steps']:
   if s['rule']!='LINEARIZE':trace[s['rule']].append(label)
  evidence.append({'case':label,'result':c['payload']['result'],'steps':[s['rule'] for s in c['payload']['steps']]})
m=foundations.it_marker('tip','affix'); assert m['residual']=='ti'
for step in m['steps']: trace[step['sutra']].append('it_marker(tip,affix)')
for left,right,expected in [('dadhi','atra','dadhyatra'),('dadhi','indraḥ','dadhīndraḥ'),('rāma','iti','rāmeti'),('rāma','eva','rāmaiva')]:
 d=sandhi_rc4.derive(left,right);assert d['output']==expected,(d,expected)
 # source uses rule field, inspect in output
 key=d.get('rule',d.get('sutra'))
 if isinstance(key,dict):key=key.get('id')
 assert key in refs,(d.keys(),d)
 trace[key].append(f'{left}+{right}={expected}')
for fn,l,r,w in [(consonant_boundary_rc4.derive_voicing,'tat','atra','tadatra'),(consonant_boundary_rc4.derive_palatalization,'tat','ca','tacca')]:
 d=fn(l,r);assert d['output']==w;trace[d['rule']].append(f'{l}+{r}={w}')
recognizers={r['id']:r for r in coverage065.coverage()};rec_checks=[]
for id,r in recognizers.items():
 a=coverage065.recognize(id,{r['input_field']:r['positive_value']});b=coverage065.recognize(id,{r['input_field']:'__not_an_admitted_value__'});assert a['applicable'] and not b['applicable'];rec_checks.append(id)
# Classify without promoting witness-only profiles to general implementations.
# 1.3.8 is explicitly combined in the śap marker-removal step; the two ṇatva ids share a single bounded transformation.
combined={'1.3.8':('Joint initial ś/final p deletion in the śap → a branch; no independent general initial-marker operation.','grammar/verbal_059.py:90','tests/test_verbal_058.py'), '8.4.1':('Joint suffix-internal ṇatva profile; same-token trigger and transparent-segment checks.','grammar/nominal_productive_rc4.py:90','tests/test_nominal_productive_rc4.py'), '8.4.2':('Joint suffix-internal ṇatva profile; intervening-segment constraint, not independent full rule.','grammar/nominal_productive_rc4.py:90','tests/test_nominal_productive_rc4.py'), '8.4.37':('Citation-final nasal protection in the local suffix profile; combined with 8.4.1/2.','grammar/nominal_productive_rc4.py:101','tests/test_nominal_productive_rc4.py')}
constraint={'1.4.105':('Bounded person agreement for overt/implicit addressee','grammar/person_rule_rc4.py','tests/test_second_person_rc4.py'), '1.4.108':('Bounded non-first/non-second person agreement','grammar/person_rule_rc4.py','tests/test_second_person_rc4.py'), '1.4.107':('Declared first-person stem/subject agreement profile; not general derivation','grammar/voice_person_rc4.py','tests/test_voice_person_rc4.py'), '2.3.19':('Explicit accompaniment case licensing in controlled frames','rc5/clause.py','rc5/test_rc5.py'), '2.3.32':('Explicit exclusion particle case licensing in controlled frames','rc5/advanced.py','rc5/test_next.py'), '2.1.57':('Typed qualification compound relation over declared members','grammar/compound_rc4.py','tests/test_compound_nonfinite_rc4.py'), '2.2.8':('Typed genitive compound relation over declared members','grammar/compound_rc4.py','tests/test_compound_nonfinite_rc4.py'), '2.2.24':('Typed external-referent compound relation over declared members','grammar/compound_rc4.py','tests/test_compound_nonfinite_rc4.py')}
context={'1.3.4':'Exception mentioned in restricted it-marker guard; general exception not implemented.','1.3.10':'Ordered correspondence dependency in original registry.','1.4.106':'Explicitly excluded special person construction.','2.3.1':'Case/voice context witness.','3.4.77':'Inherited substitution scope, not separate operation.','3.4.113':'Contextual verbal reference.','4.1.2':'Explicitly context only: local suffix tables, no sup derivation.','6.1.72':'Continuous phonetic context; not independent transformation.','6.1.84':'Inherited condition of 6.1.97.','6.4.1':'Inherited scope of 7.3.101.','7.3.95':'Inherited condition of 7.3.101.'}
role_defs={'1.4.24','1.4.32','1.4.42','1.4.45','1.4.49','1.4.54'}
# For all other references, record bounded source-linked review rather than claim independent execution.
testmap={'grammar/causal_roles_rc4.py':'tests/test_causal_roles_rc4.py','grammar/source_destination_rc4.py':'tests/test_source_destination_rc4.py','grammar/event_role_contrasts_rc4.py':'tests/test_event_role_contrasts_rc4.py','grammar/origin_background_rc4.py':'tests/test_origin_background_rc4.py','grammar/coord_negation_rc4.py':'tests/test_coordination_scope_rc4.py','grammar/voice_person_rc4.py':'tests/test_voice_person_rc4.py','grammar/participial_relations_rc4.py':'tests/test_participial_relations_rc4.py','grammar/infinitival_relations_rc4.py':'tests/test_infinitival_relations_rc4.py','grammar/prior_clause_rc4.py':'tests/test_prior_clause_rc4.py','grammar/krt_genitive_rc4.py':'tests/test_event_role_contrasts_rc4.py','grammar/clause_tam_rc4.py':'tests/test_clause_tam_rc4.py','rc5/clause.py':'rc5/test_rc5.py','rc5/e210_morphology.py':'rc5/test_e210_e211.py'}
rows=[]
for id,positions in sorted(refs.items(),key=lambda kv:refkey(kv[0])):
 files=[x.rsplit(':',1)[0] for x in positions]; anchor=positions[0]; tests=''; exercised='not individually exercised in this audit'; scope='Source-linked finite review or interpretation witness; not counted as independent executable sūtra.'
 if id in trace:
  cat='bounded_direct_operation';scope='Directly emitted derivation step / boundary operation, not full traditional coverage.';exercised=f'{len(trace[id])} traced occurrences';anchor=next((x for x in positions if 'verbal_059.py' in x and int(x.split(':')[-1])>=67),anchor)
  if id in ('6.1.77','6.1.101','6.1.87','6.1.88'):anchor=next(x for x in positions if 'sandhi_rc4.py' in x);tests='tests/test_sandhi_rc4.py'
  elif id in ('8.2.39','8.4.40'):tests='tests/test_compound_nonfinite_rc4.py';anchor=next(x for x in positions if 'consonant_boundary_rc4.py' in x)
  elif id=='1.3.3':tests='tests/test_foundations_054.py';anchor=loc('grammar/foundations.py',r"'sutra':'1\.3\.3'")
  else:tests='tests/test_verbal_058.py'
 elif id in recognizers:
  cat='structured_premise_recognizer';scope=recognizers[id]['note'];exercised='positive and negative premise checks';tests='tests/test_coverage065.py'
 elif id in combined:cat='joint_bounded_operation_attribution';scope,anchor,tests=combined[id]
 elif id in constraint:cat='bounded_grammatical_constraint_profile';scope,anchor,tests=constraint[id]
 elif id in role_defs:cat='definition_and_local_frame_witness';scope='Classical kāraka definition used in a local SCL case/role frame, not full sūtra execution.';tests='tests/test_clause_roles_rc4.py'
 elif id in context:cat='context_dependency_or_exclusion';scope=context[id]
 else:
  cat='bounded_review_witness';tests='; '.join(sorted({testmap[x] for x in files if x in testmap and Path(testmap[x]).exists()}))
 if tests and not all(Path(x).exists() for x in tests.split('; ')):tests=''
 rows.append(dict(sutra_id=id,classification=cat,bounded_scope=scope,primary_source=anchor,all_source_locations='; '.join(positions),associated_test_module=tests,fresh_direct_probe=exercised,scholarly_validation='pending'))
table(D/'PANINIAN_RULE_REGISTER.csv',rows)
# Full native declaration register: original RC3 rule names retained as aliases.
rc3_alias={}
for line in Path('SCL_OPERATIONAL_RULES.md').read_text().splitlines():
 m=re.match(r'\| (SCL-[A-Z-]+) \| `([^`]+)` \| (.*?) \| (.*?) \|',line)
 if m:rc3_alias[m[2]]=(m[1],m[3],m[4])
assert len(rc3_alias)==15
srows=[]
for lib in ('rc3','rc4'):
 p=Path('language')/(lib+'_rules.scl');lines=p.read_text().splitlines()
 for i,l in enumerate(lines,1):
  m=re.match(r'\s*\(kārya\s+(\S+)',l)
  if not m:continue
  n=m[1]; alias,desc,test=rc3_alias.get(n,('', 'Native typed declaration; normative definition at source anchor.','core080_cli.py; inherited regression suite'))
  srows.append(dict(identifier=f'SCL-{lib.upper()}-NATIVE-{n.upper().replace("_","-")}',kind='native_function',existing_identifier=alias,name=n,requirement=desc,source=f'{p}:{i}',evidence=test,scope='Finite native function; not necessarily distinct independent language rule.'))
assert len(srows)==45
# Catalogue identifiers retained exactly as printed; grouped and overlapping aliases not expanded into a false rule count.
pol=collections.defaultdict(list);prx=re.compile(r'\bRC5-[GWC]-[A-Z0-9]+(?:-[A-Z0-9.]+)*(?:/[A-Z]+)*')
for p in sorted(Path('rc5').glob('*RULE_CATALOG.md')):
 for i,l in enumerate(p.read_text().splitlines(),1):
  for id in set(prx.findall(l)):pol[id].append((f'{p}:{i}',l.strip()))
for id,ls in sorted(pol.items()):
 srows.append(dict(identifier=id,kind='historical_named_policy',existing_identifier=id,name=id,requirement=' | '.join(dict.fromkeys(l for _,l in ls)),source='; '.join(p for p,_ in ls),evidence='See linked catalogue, profile protocol and regression suite',scope='Historical catalogue entry; may group several constraints or overlap native functions.'))
# Assign stable documentation IDs to source-backed later policy groups, rather than count every helper as a language rule.
# Each definition is grounded in an implemented profile and a named existing module test or documented protocol.
profiles=[
('E410','GRAPH','e410_graph.py','Joint graph constraints and complete candidate preservation','test_e410_graph.py'),
('E411','PARAGRAPH','e411_paragraph.py','Whole controlled paragraph parsing and graph review','test_e411_paragraph.py'),
('E412','EVENTS','e412_events.py','Explicit event labels and dependencies; finite graph limits','test_e412_events.py'),
('E413','NATIVE','e413_native.py','Native clause event role extraction and validation','test_e413_native.py'),
('E414','QUANTIFIED','e414_quantified.py','Finite registered groups and quantified participant semantics','test_e414_quantified.py'),
('E415','CONNECTIVES','e415_connectives.py','Conditional connectives, Boolean relationships and temporal dependencies','test_e415_connectives.py'),
('E416','DISCOURSE','e416_discourse.py','Discourse antecedent and identity/version constraints','test_e416_discourse.py'),
('E417','UNIFIED','e417_unified.py','Combine grammatical candidate sets and workflow constraints without guessing','test_e417_unified.py'),
('E418','IMPLICIT','e418_implicit.py','Candidate inheritance for omitted participants','test_e418_implicit.py'),
('E419','SUBORDINATE','e419_subordinate.py','Bounded subordinate purpose and prior-action relationships','test_e419_subordinate.py'),
('E420','PRODUCTIVE','e420_productive.py','Declared productive lexical classes and supported argument frames','test_e420_productive.py'),
('E421','PURE-COMPUTE','e421_compute.py','Bind exact computation to unique review-ready event and independent permit','test_e421_compute.py'),
('E422','EXPRESSION','e422_expression.py','Typed bounded prefix expression evaluation','test_e422_expression.py'),
('E423','DEPENDENCY','e423_workflow.py','Result-dependent computation and workflow ordering','test_e423_workflow.py'),
('E424','CACHE','e424_cache.py','Bound cached results to admissible computation premises','test_e424_cache.py'),
('E425','PARALLEL','e425_parallel.py','Bounded computational graph parallel execution','test_e425_parallel.py'),
('E426','CONTROL','e426_control.py','Conditional computation and verified branch results','test_e426_control.py'),
('E427','PERMIT','e427_authority.py','Single-use authority for local mathematical execution','test_e427_authority.py'),
('E428','OPERATIONS','e428_operations.py','Local simulated agent operations with independent permissions','test_e428_operations.py'),
('E429','ATOMIC-WORKFLOW','e429_workflow.py','Atomic simulated multi-agent workflow and replay','test_e429_workflow.py'),
('E430','AMBIGUITY-ASSURANCE','e430_ambiguity.py','Bounded candidate-set comparison fixture; assurance only, not grammar','test_e430_ambiguity.py'),
('E431','INDEPENDENT-COMPARATOR','e431_source_control.py','Independent restricted source parser; historical assurance control, not raw baseline','test_e430_ambiguity.py'),
('E432','DELEGATION','e432_delegation.py','Bounded delegation, expiry, revocation and usage controls','test_e432_delegation.py'),
('E433','INTAKE','e433_certification_intake.py','Dataset manifest and experiment intake; assurance only','test_e433_certification_intake.py'),
('E434','TRANSACTION','e434_integrated.py','Direct/delegated operations, transactional grants and historical replay','test_e434_integrated.py'),
('E435','ADAPTER','e435_adapters.py','Historical matched adapter interface; assurance only','test_e435_e436.py'),
('E436','CALENDAR','e436_semantics.py','Date-only or timestamp review with explicit zone and trusted clock','test_e435_e436.py'),
('E436','MINIMAX','e436_semantics.py','Exact finite minimax clarification with candidate budget','test_e435_e436.py'),
('E439','COMPARATOR','e439_comparator.py','Expanded independent controlled-source comparator; historical assurance only','test_e439_e443.py'),
('E440','REVIEW','e440_review.py','Temporal semantics and protected productive event review','test_e439_e443.py'),
('E441','SIGNED-DIALOGUE','e441_dialogue.py','Signed ordered candidate confirmation with conservative premise binding','test_e439_e443.py'),
('E442','EVALUATION','e442_runner.py','Historical evaluation fixture interface; assurance only','test_e439_e443.py'),
('E444','ENGLISH-BRIDGE','integrated.py','Bounded English/native semantic gateway and explicit source amendments','test_integrated.py'),
('E445','LARGE-PARTITION','e445_clarification.py','Exact up to 16; balanced partition to 256; hold if indistinguishable or over budget','test_e445_gateway.py'),
('E445','EXECUTION-GATE','e445_gateway.py','Prepare and independently authorize controlled English/native execution; no review-to-authority escalation','test_e445_gateway.py'),
('E446','LOSSLESS-PROSE','e446_hybrid.py','Accept valid Unicode original source; retain all source text','test_e446_hybrid.py'),
('E446','LOCAL-HYPOTHESES','e446_hybrid.py','Linked supported sentence islands, never global scope guarantees','test_e446_hybrid.py'),
('E446','FALLBACK-PARITY','e446_hybrid.py','No rules: same source/public context and empty annotations','test_e446_hybrid.py'),
('E446','ADVISORY-ISOLATION','e446_hybrid.py','Ordinary model output advisory only; errors recorded as unavailable','test_e446_hybrid.py'),
('E446','SOURCE-REPLAY','e446_hybrid.py','Signed source, session, head and context-bound report reconstruction','test_e446_hybrid.py'),
('E446','EXECUTION-REFUSAL','e446_hybrid.py','Hybrid and ordinary routes cannot enter execution gateway','test_e446_hybrid.py'),
('E446','WHOLE-CONFIRMATION','e446_hybrid.py','Signed clarification only for full communication; mixed needs whole-context clarification','test_e446_hybrid.py'),
('E446','MATCHED-BASELINE','e446_trial.py','Same source and facts; no SCL calls in baseline branch; account actual model tokens; assurance only','test_e446_hybrid.py'),
]
for stage,n,src,desc,test in profiles:
 p=Path('rc5')/src;t=Path('rc5')/test;assert p.exists() and t.exists(),(p,t)
 kind='assurance_policy_group' if 'assurance only' in desc else 'architectural_policy_group'
 srows.append(dict(identifier=f'SCL-{stage}-{n}',kind=kind,existing_identifier='',name=n,requirement=desc,source=str(p),evidence=str(t),scope='New stable documentation ID; implementation already present, not a new executable rule or independent proof.'))
assert len({x['identifier'] for x in srows})==len(srows)
table(D/'SCL_RULE_REGISTER.csv',srows)
counts=dict(paninian_reference_count=len(rows),paninian_classes=dict(collections.Counter(r['classification'] for r in rows)),native_function_count=45,native_registered_rc3_rule_count=len(rc3_alias),historical_named_policy_count=len(pol),documented_later_policy_groups=len(profiles),scl_register_rows=len(srows),scl_classes=dict(collections.Counter(r['kind'] for r in srows)),verbal_derivations=len(evidence),recognizer_positive_negative_checks=len(rec_checks)*2,architecture_subsystems=12)
write(D/'RULE_COUNTS.json',json.dumps(counts,indent=2,ensure_ascii=False));write(E/'direct_grammar_audit.json',json.dumps(dict(counts=counts,verbal=evidence,trace_occurrences=trace,recognizer_ids=rec_checks),indent=2,ensure_ascii=False))
print(json.dumps(counts,indent=2))
