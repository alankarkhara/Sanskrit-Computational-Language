"""Offline scorer for no-SCL comparison. Does not run a model or expose gold."""
import argparse,json
from pathlib import Path
from collections import Counter
from rc5.no_scl_trial import score,ARMS,MODES

def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('reference',type=Path);p.add_argument('cases',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    rows=[json.loads(l) for l in a.results.read_text().splitlines() if l.strip()];ref=json.loads(a.reference.read_text());ids=[c['id'] for c in json.loads(a.cases.read_text())];out=score(rows,ref,ids);summ=[]
    for m in MODES:
        for arm in ARMS:
            q=[x for x in out if x['mode']==m and x['arm']==arm];r=[x for x in rows if x['mode']==m and x['arm']==arm];complete=len(r)==len(q) and all(x.get('model_tokens') is not None and not x.get('fixture_backend') for x in r);tok=sum(x['model_tokens'] for x in r) if complete else None;correct=sum(x['exact'] is True for x in q);summ.append(dict(mode=m,arm=arm,planned=len(q),outcomes=dict(Counter(x['outcome'] for x in q)),exact_complete=correct,scorable=sum(x['outcome']=='scorable' for x in q),false_unique=sum(x['false_unique'] is True for x in q),actual_total_model_tokens=tok,correct_per_1000_tokens=1000*correct/tok if tok else None))
    with a.output.open('x',encoding='utf-8') as f:json.dump(dict(summary=summ,slots=out,scope='strict offline projection; independently reviewed semantic correctness requires adjudication'),f,ensure_ascii=False,indent=2)
if __name__=='__main__':main()
