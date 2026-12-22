"""Translate literal tester-method accent fixtures absent from the old inventory.

Only reviewed get_tester()/OnceLock patterns enabling svaras are accepted.
No assumption that an unaccented surface proves an accent rule.
"""
import argparse,json,re
from pathlib import Path
from rc6.kashika_cert import scan,split,call,tokens
from rc6.bridge_translate33 import Translator,key

DIRECT=[v for v,_ in tokens('S.get_or_init(|| Tester::with_svara_rules())')]
def translate(source,previous):
    known={key(r) for r in previous};out=[]
    for filename in ('kashika_1_1.rs','kashika_3_1.rs','kashika_6_1.rs','kashika_6_2.rs'):
        path=Path(source)/filename
        for label,fn,body,ignored in scan(path):
            if ignored:continue
            try:stmts=split([x for x,_ in body],';')
            except ValueError:continue
            env={};testers=set();safe=True;offset=0
            for s in stmts:
                line=body[offset][1];offset+=len(s)+1
                if s[:1]==['let']:
                    if len(s)<4 or not re.fullmatch(r'\w+',s[1]) or s[2]!='=' or s[1] in env:safe=False;continue
                    env[s[1]]=s[3:]
                    if s[3:]==DIRECT or filename in ('kashika_6_1.rs','kashika_6_2.rs') and s[3:]==['get_tester','(',')']:
                        testers.add(s[1])
                    continue
                if len(s)<5 or s[0] not in testers or s[1]!='.':
                    safe=False;continue
                try:n,a=call(s[2:])
                except ValueError:safe=False;continue
                if not safe or not n.startswith('assert_has_'):continue
                row=dict(file=filename,line=line,function=fn,source_rule_id=label,helper=n)
                if key(row) in known:continue
                try:q,e=Translator(filename,env).request(n,a)
                except (ValueError,KeyError,TypeError):continue
                q['svaras']=True;out.append(dict(row,request=q,expected=e,status='translated_cert33_accent',source_ignored=False))
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('prior');p.add_argument('out');a=p.parse_args()
    rows=translate(a.source,json.load(open(a.prior)));Path(a.out).write_text(json.dumps(rows,indent=2)+'\n');print(len(rows))
if __name__=='__main__':main()
