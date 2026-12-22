"""Export prior bounded CERT28–30 profiles and compatibility test expectations.
Run with the restored cumulative RC6 Python project on PYTHONPATH.
The prior Python operations are developer-designed specification oracles,
not independent philological gold. No rule is passed to the Rust selector."""
import json
from pathlib import Path
from rc6 import panini_taddhita29 as t,panini_affix30 as a,panini_clause28 as c,panini_predicate28 as p
profiles=[
 ('nominal',t.derive,[r for r in t.TABLE if 'inherit' not in r[2]],{
 '4.1.29':['4.1.28'],'4.1.53':['4.1.52'],'4.1.56':['4.1.54','4.1.55'],'4.1.57':['4.1.54','4.1.55'],'4.1.58':['4.1.54','4.1.55'],
 '4.1.109':['4.1.108'],'4.1.178':['4.1.176','4.1.177'],'4.1.91':['4.1.90'],'4.2.113':['4.2.112'],'4.3.151':['4.3.150'],'4.3.130':['4.3.126'],'4.3.7':['4.3.6']}),
 ('affix',a.derive,a.ROWS,{'3.1.64':['3.1.62','3.1.63'],'3.1.65':['3.1.62','3.1.63'],'3.2.152':['3.2.149','3.2.150','3.2.151'],'3.2.153':['3.2.149','3.2.150','3.2.151'],'4.1.35':['4.1.34'],'4.1.153':['4.1.152']}),
 ('nonfinite',c.contextual_affixes,c.CONTEXT,{}),
 ('predicate',p.nominalize,p.TABLE,{})]
def prior(report):
 return dict(value=report['value'] or [],pending=sorted(set(report.get('pending',[]))),blocked=sorted(set(report.get('blocked',[]))))
def export(runner):
 for domain,fn,rows,override in profiles:
  profile=[];fixtures=[]
  for n,(rid,conditions,effect) in enumerate(rows):
   profile.append(dict(id=rid,requires=conditions,effect=effect,overrides=override.get(rid,[]),source='https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/'+rid[0]+'/'+rid+'.htm'))
   f={k:v[0] if isinstance(v,tuple) else v for k,v in conditions.items()}
   key=next((k for k in reversed(f) if k!='construction'),'construction') if domain=='nominal' else list(f)[-1]
   bad=dict(f);bad[key]=None
   pos,neg=prior(fn(**f)),prior(fn(**bad))
   assert rid in {b['rule_id'] for b in pos['value']},(rid,f,pos)
   assert rid not in {b['rule_id'] for b in neg['value']},(rid,bad,neg)
   fixtures.append(dict(index=n,id=rid,facts=f,negative=bad,expected=pos,expected_negative=neg))
  (runner/'src/licensing38'/f'{domain}.json').write_text(json.dumps(profile,separators=(',',':'),ensure_ascii=True)+'\n')
  for i in range(0,len(fixtures),60):
   (runner/'tests/licensing38'/f'{domain}-{i//60:02}.json').write_text(json.dumps(fixtures[i:i+60],separators=(',',':'),ensure_ascii=True)+'\n')
if __name__=='__main__':
 import sys
 export(Path(sys.argv[1]))
