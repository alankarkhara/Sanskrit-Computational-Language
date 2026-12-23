"""Export bounded historical specification profiles and test reports.
Uses the actual prior CERT29/30 diagnostic premises, not a rule selector.
Inputs and outputs are not independently adjudicated philological gold."""
import json,sys,collections
from pathlib import Path
from rc6 import panini_recitation29 as r,panini_phonology29 as p,panini_morph30 as m,panini_affix30 as a
from rc6.test_cert29 import Cert29
from rc6.test_cert30 import Cert30
profiles={'duplication':r.DUP,'clausal_accent':r.ACC,'pluta':r.PLUTA,'pada82':p.PHON2,'pada83':p.PHON3,'pada84':p.PHON4,
'compound':m.C3,'anga':m.C4,'sound':m.C1,'accent6':m.ACC}
cases=collections.defaultdict(list)
def expected(report):
 return dict(value=report['value'] or [],pending=sorted(set(report.get('pending',[]))),blocked=sorted(set(report.get('blocked',[]))))
def collect(fn,rid,f,change,expect=None):
 d={r.duplicate:'duplication',r.accent:'clausal_accent',r.pluta:'pluta',p.derive:f.get('domain'),m.morph:f.get('domain'),m.sound_change:'sound',m.accent:'accent6',a.derive:'affix'}.get(fn)
 if d is None:return
 bad=dict(f,**change);pos,neg=expected(fn(**f)),expected(fn(**bad))
 assert rid in {b['rule_id'] for b in pos['value']},(rid,f,pos)
 assert rid not in {b['rule_id'] for b in neg['value']},(rid,bad,neg)
 cases[d].append(dict(index=len(cases[d]),id=rid,facts=f,negative=bad,expected=pos,expected_negative=neg))
def export(root):
 x=Cert29();x.check=collect
 for n in ('test_dup','test_accent','test_pluta','test_phonology','test_concrete_and_precedence'):getattr(x,n)()
 y=Cert30();y.check=collect
 for n in ('test_morph','test_sound','test_accent','test_scopes','test_interaction'):getattr(y,n)()
 f=dict(construction='feminine',stem='rAtri',register='Vedic',following_affix_not_jas=True,subordinate=False,base_kind='pratipadika',gender='Stri')
 for rid in ('4.1.1','4.1.3','4.1.14'):collect(a.derive,rid,f,dict(base_kind=None))
 f=dict(construction='taddhita',stem='SarAva',relation='leftover_in_vessel',base_case='7',base_kind='pratipadika',connected=True,first_semantic_term=True,default_scope_verified=True)
 for rid in ('4.1.76','4.1.82','4.1.83'):collect(a.derive,rid,f,dict(base_kind=None))
 for domain,rows in profiles.items():
  out=[dict(id=rid,requires=c,action=e,source='https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/'+rid[0]+'/'+rid+'.htm') for rid,c,e in rows]
  (root/'src/phonology39'/f'{domain}.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
 for domain,rows in cases.items():
  for i in range(0,len(rows),25):
   (root/'tests/phonology39'/f'{domain}-{i//25:02}.json').write_text(json.dumps(rows[i:i+25],separators=(',',':'))+'\n')
 # Separately hand-specified bounded historical designation, no caller rule selector.
 f=dict(base='paYcAla',affix='aY',sense='descent',historical_lexical_class='janapada_ksatriya')
 x=dict(index=0,id='4.1.174',facts=f,negative=dict(f,affix='iY'),
   expected=dict(value=[dict(rule_id='4.1.174',license=dict(designation='tadraja',affix='aY',surface_stem='pAYcAla',historical_only=True))],pending=[],blocked=[]),
   expected_negative=dict(value=[],pending=[],blocked=[]))
 (root/'tests/phonology39'/'tadraja-00.json').write_text(json.dumps([x])+'\n')
if __name__=='__main__':export(Path(sys.argv[1]))
