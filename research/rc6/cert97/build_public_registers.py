"""Generate versioned public indexes from the preserved evidence and runtime."""
import argparse, csv, io, json, sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from rc6 import runtime as rc6
from rc5 import runtime as rc5
D=ROOT/'docs/rc6'
R=ROOT/'research/rc6'
def load(p): return json.loads(p.read_text())
def csvtext(fields, rows):
    out=io.StringIO(newline='')
    w=csv.DictWriter(out,fields,lineterminator='\n');w.writeheader();w.writerows(rows)
    return out.getvalue()
def build():
    ids=load(D/'sanskrit-library-ids.json')['ids']
    assert len(ids)==len(set(ids))==3983
    ledger=list(csv.DictReader((R/'cert33/cert33-rule-ledger.csv').open()))
    first={r['rule_id']:(33,'cert33/cert33-rule-ledger.csv') for r in ledger if r['cert33_combined_native_evidence']=='True'}
    assert len(first)==2670
    for n in range(34,41):
        if n==34:
            file='cert34/native-witnesses.json';new={r['rule'] for r in load(R/file)}-first.keys()
            expected=4
        else:
            file=f'cert{n}/ledger-summary.json';data=load(R/file);new=set(data['new_rule_ids']);expected=data['native_gain']
        assert len(new)==expected and not (new&first.keys())
        first.update({i:(n,file) for i in new})
    assert set(ids)-first.keys()=={'8.3.199'} and first.keys()-set(ids)=={'8.3.119'}
    ids=sorted(first,key=lambda i:tuple(map(int,i.split('.'))))
    p=[dict(rule_id=i,chapter=i.split('.')[0],pada=i.split('.')[1],evidence_checkpoint=f'CERT{first[i][0]}',evidence_path='research/rc6/'+first[i][1],initial_native_evidence='true',independent_normative_certification='false') for i in ids]
    a=rc6.list_alankar_rules()
    assert len(a)==172 and len({x['taxonomy_id'] for x in a})==172
    assert Counter(x['family'] for x in a)=={'clause':24,'sentence':31,'paragraph':21,'workflow':36,'special':60}
    groups=[('RC5 compatibility',22),('Document review',5),('Rule taxonomy',3),('Construction review',4),('Bilingual construction review',5),('Composed review',5),('Source variants',2),('Sandhi profiles',2),('Historical review',4),('Unified English gateway',2),('Contextual workflow CW1',3),('Contextual workflow CW2',3)]
    names=rc6.__all__; assert len(names)==len(set(names))==60
    api=[]; offset=0
    for group,count in groups:
        for name in names[offset:offset+count]:
            obj=getattr(rc6,name); inherited=name in rc5.__all__
            assert not inherited or obj is getattr(rc5,name)
            api.append(dict(name=name,group=group,module=obj.__module__,rc5_identity_preserved=inherited))
        offset+=count
    assert offset==60
    return {'RC6_PANINIAN_REGISTER.csv':csvtext(list(p[0]),p),
            'RC6_ALANKAR_REGISTER.json':json.dumps(a,ensure_ascii=False,indent=2)+'\n',
            'RC6_PUBLIC_API.json':json.dumps(api,indent=2)+'\n'}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    for name,data in build().items():
        p=D/name
        if args.check: assert p.read_text()==data,name
        else: p.write_text(data)
    print('Verified 3983 Pāṇinian IDs, 172 Alankar entries, 60 public interfaces (22 identical RC5 objects).')
