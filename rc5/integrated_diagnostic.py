"""Unscored diagnostic replay of new English cases; no model or author answers."""
import argparse,csv,json
from pathlib import Path
from collections import Counter
from rc5 import integrated as g
from rc5.no_scl_trial import scl_dialogue,public_context,project_rows,candidates_for,CP,SP,SENDER

def main():
    p=argparse.ArgumentParser();p.add_argument('cases');p.add_argument('output');a=p.parse_args()
    cases=json.loads(Path(a.cases).read_text());out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    rows=[];raw=[]
    for case in cases:
        row=dict(id=case['id'],source=case['packet']['source'],replay_verified=False)
        try:
            packet=case['packet'];session=case['id']+'-diagnostic';head=g.digest(public_context(packet));s=scl_dialogue(packet,session,lambda field,text:(False,None),2)
            wire=g.handoff(packet,session,head,s['amendments'],g.digest(s['amendments']),s['confirmations'],g.digest(s['confirmations']),CP,SENDER)
            rec=g.receive(wire,packet['context'],session,head,g.digest(s['amendments']),g.digest(s['confirmations']),CP,SP,g.digest(packet['source']))
            actual=project_rows(candidates_for(rec['review'],rec['dialogue']));row.update(status=s['projection']['status'],review_status=s['review']['status'],candidates=len(actual),questions=len(s['questions']),wire_bytes=len(wire.encode()),replay_verified=actual==s['projection']['candidates']);raw.append(dict(id=case['id'],review=s,wire=wire,received=rec))
        except Exception as exc:row.update(status='error',error=f'{type(exc).__name__}: {exc}')
        rows.append(row)
    fields=sorted({k for r in rows for k in r});
    with (out/'diagnostic.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    (out/'diagnostic_raw.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2));summary=dict(cases=len(rows),status_counts=dict(Counter(r['status'] for r in rows)),replay_verified=sum(r['replay_verified'] for r in rows),new_model_calls=0,model_tokens=None,scope='Unscored authored diagnostic; replay is not interpretation accuracy; no JSON baseline run.')
    (out/'diagnostic_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary))
if __name__=='__main__':main()
