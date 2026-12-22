"""Reproduce CERT37 compiled profile and expected fixtures from CERT26.
Run from the project root, e.g. python -m research.rc6.cert37.generate_profile.
This exports the prior bounded specifications, not new linguistic gold."""
import json
from pathlib import Path
from rc6.panini_relations import RULES
from rc6.test_cert26 import K,P,V

def export(runner):
    rules=[dict(id=r.rid,domain=r.domain,requires=dict(r.requires),results=r.results,
                overrides=r.overrides,source=r.source) for r in RULES]
    (runner/'src/relations37.json').write_text(json.dumps(rules,indent=2)+'\n')
    cases=[]
    for domain,prefix,rows in [('karaka','1.4.',K),('particle','1.4.',P),('case','2.3.',V)]:
        for n,f,expected in rows:
            negative=dict(f)
            if domain=='karaka':negative['event_relation']=False
            elif domain=='particle':negative['verb_prefix']=True
            else:negative['relation']='outside_profile'
            cases.append(dict(id=prefix+str(n),domain=domain,facts=f,
                              expected=expected.split('|'),negative=negative))
    (runner/'tests/relations37-fixtures.json').write_text(json.dumps(cases,indent=2)+'\n')
if __name__=='__main__':
    export(Path('rc6-native/scl-cert-runner'))
