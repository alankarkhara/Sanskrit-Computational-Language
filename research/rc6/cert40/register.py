"""One row per targeted rule and domain; use fresh audited native witness records."""
import csv,json,collections
from pathlib import Path
x=Path(__file__).resolve().parent
e=json.loads((x/'evidence/native-witnesses.json').read_text())
summary=json.loads((x/'evidence/ledger-summary.json').read_text())
new=set(summary['new_rule_ids']);groups=collections.defaultdict(lambda:collections.defaultdict(list))
for w in e:groups[w['domain']][w['rule']].append(w['index'])
with (x/'evidence/cert40-rule-register.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['rule_id','domain','source_locator','implementation','fixture_indices','new_native_evidence','scope','independent_normative_certification'])
 for d,rs in sorted(groups.items()):
  for r,indices in sorted(rs.items(),key=lambda x:tuple(map(int,x[0].split('.')))):
   w.writerow([r,d,f'https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/{r[0]}/{r}.htm','rc6-native/scl-cert-runner/src/context40.rs',','.join(map(str,indices)),r in new,'bounded typed premises; paired positive and negative; nonexhaustive',False])
