"""Generate source-derived compound and lexical profiles, plus inherited test pairs.
Expected results come from prior developer-written CERT26–31 tests, not independent adjudication.
No fixture result is consulted by runtime rule selection.
"""
import json,sys,collections
from pathlib import Path
from rc6 import panini_compounds27 as c, panini_predicate28 as p, panini_clause28 as cl, panini_lexical28 as lex
root=Path(sys.argv[1]); raw=Path(sys.argv[2])
src=root/'src'; dst=root/'tests/context40'
def write(p,x):p.write_text(json.dumps(x,separators=(',',':'))+'\n')
write(src/'context40-compounds.json',[dict(id=id,frame=fr,requires=f,kind=k,optional=o,block=False) for id,fr,f,k,o in c.R]+[dict(id=id,frame='genitive',requires=f,kind='tatpurusha',optional=False,block=True) for id,f in c.BLOCK])
write(src/'context40-lexical.json',p.LEX)
write(src/'context40-nominalize.json',[dict(id=id,requires=f,effect=e) for id,f,e in p.TABLE])
rows=[]
orig=lex._licenses
lex._licenses=lambda op,f,t:rows.extend(t)
lex.derive()
lex._licenses=orig
write(src/'context40-extra-lexical.json',[dict(id=id,requires=f,effect=e) for id,f,e in rows])
write(src/'context40-linked-affix.json',[dict(id=id,requires=f,effect=e) for id,f,e in cl.CONTEXT])
allowed=set('grade_class grade cluster nasality homorganic optional samprasarana shorten_ec augment elision ti upadha duration aprikta weight affix_index person junction modality pada temporal compound compound_order genitive_target first_of_following context_target substitution_inheritance affix_inheritance literal_or_designation ending_scope ordered_correspondence conflict upasarjana feminine_luk vowel_duration_scope vrddha_eastern accent recitation concord number retention compound_gender collective_number compound_gender28 collective_school anaphoric lineage accent_group lexical_compound lexical_nominal residual_typed30 pratyahara pragrhya edge closest substitution_memory savarna_scope duration_target numeral pronoun kit heading ghi bha gati prefix_order jest nominal_retention participle special_morphology nominalize cert31_closure linked_predicate suffix_roles lexical_exception imperative_endings case_scope'.split())
cases=collections.defaultdict(list); schema=collections.defaultdict(lambda:collections.defaultdict(set))
def branches(a):
 v=a['value']; ids=[x['rule_id'] for x in a['trace']]
 if isinstance(v,list) and v and isinstance(v[0],dict) and 'rule_id' in v[0]:return sorted(v,key=lambda x:x['rule_id'])
 return sorted([dict(rule_id=r,license=v) for r in ids],key=lambda x:x['rule_id'])
def types(v):return {type(None):'null',bool:'bool',int:'integer',str:'string',list:'array'}[type(v)]
def fields(d,f):
 for k,v in f.items():schema[d][k].add(types(v))
for path in sorted(raw.glob('*.json')):
 for x in json.loads(path.read_text()):
  r,n=x['report'],x.get('negative')
  d=r['operation']
  if path.stem=='28' and d=='compound_gender':d='compound_gender28'
  if path.stem=='pada' and d=='collective_number':d='collective_school'
  if d=='cert31_closure' and r['premises'].get('operation')=='tadraja_designation':continue
  if d not in allowed or d=='residual_typed30' and r['premises'].get('operation')=='doubling':continue
  if n is None:n=dict(r,premises={},trace=[],value=None)
  f=r['premises']; bad=n['premises']; fields(d,f);fields(d,bad)
  pos=branches(r);neg=branches(n)
  for v in pos:
   id=v['rule_id']
   if any(z['rule_id']==id for z in neg):continue
   key=(d,json.dumps(f,sort_keys=True),id)
   if any(z['id']==id and z['facts']==f for z in cases[d]):continue
   cases[d].append(dict(index=len(cases[d]),id=id,facts=f,negative=bad,expected=v['license'],expected_positive=pos,expected_negative=neg))
# Direct affix-scope fixtures: expected branch from actual earlier 3.1.105
# yat licensing, independently specified scope outputs for the same base.
f=dict(root='jF',prefix='naY',relation='enduring_association',base_kind='dhatu')
bad=dict(f,base_kind='pratipadika')
pos=[dict(rule_id=r,license=v) for r,v in [
('3.1.1',dict(affixes=['yat'],designation='pratyaya')),
('3.1.2',dict(sequence_options=[['jF','yat']],position='after_base')),
('3.1.91',dict(base='jF',scope='dhatu',affixes=['yat'])),
('3.1.93',dict(affixes=['yat'],designation='krt',tin=False)),
('3.1.95',dict(affixes=['yat'],designation='krtya'))]]
fields('affix_scope',f);fields('affix_scope',bad)
for x in pos:cases['affix_scope'].append(dict(index=len(cases['affix_scope']),id=x['rule_id'],facts=f,negative=bad,expected=x['license'],expected_positive=pos,expected_negative=[]))
# Explicit schema includes branch fields and source-declared optional fields
for _,_,f,_,_ in c.R:
 for k,v in f.items():schema['compound'][k].update(types(t) for t in (v if isinstance(v,tuple) else [v]))
for _,f in c.BLOCK:
 for k,v in f.items():schema['compound'][k].update(types(t) for t in (v if isinstance(v,tuple) else [v]))
for d,table in [('nominalize',p.TABLE),('lexical_exception',rows),('linked_predicate',cl.CONTEXT)]:
 for _,f,_ in table:
  for k,v in f.items():schema[d][k].update(types(t) for t in (v if isinstance(v,tuple) else [v]))
for _,f,_ in p.TABLE:
 for k,v in f.items():schema['nominalize'][k].update(types(t) for t in (v if isinstance(v,tuple) else [v]))
# Null-only fields are not necessarily null-only in the API.
extra={'suffix_roles':{'root':'string'},'case_scope':{'present_sense':'bool','locative_participle':'bool'},'pada':{'base_pada':'string','benefit':'string','transitive':'bool','conscious':'bool'},'compound_order':{'locative':'integer','adjective':'integer','nistha':'integer','upasarjana':'integer','exception':'string','ghi':'string'},'number':{'pair':'array'},'recitation':{},'temporal':{'expects_clause':'bool'},'accent':{'preceding':'string','following':'string'},'lineage':{'region':'string','compound':'string','school':'string','base_affix':'string','base_class':'string'},'compound_gender':{'register':'string','sense':'string'},'compound_gender28':{'first_gender':'string'},'special_morphology':{'root':'string','stem':'string','ending':'string','case':'integer','compound':'string'}}
for d,s in extra.items():
 for k,v in s.items():schema[d][k].add(v)
write(src/'context40-schema.json',{d:{k:sorted(v) for k,v in s.items()} for d,s in schema.items()})
for p in dst.glob('*.json'):p.unlink()
for d,rows in cases.items():
 if d=='compound':
  for j in range(0,len(rows),20):write(dst/(d+'-'+str(j//20).zfill(2)+'.json'),rows[j:j+20])
 else:write(dst/(d+'.json'),rows)
covered={x['id'] for rows in cases.values() for x in rows};missing=set(json.loads(Path('cert39/evidence/native-remaining.json').read_text()))
print('pairs',sum(map(len,cases.values())),'domains',len(cases),'new candidate IDs',len(covered&missing),'remaining',len(missing-covered))
print('remaining by chapter',collections.Counter(x.split('.')[0] for x in missing-covered))
