"""Offline actual tokenizer benchmark. Supply a local tokenizer.json and model ID.
No network access, no estimated token counts, no special tokens or chat framing.
"""
import argparse,hashlib,json
from pathlib import Path

def run(tokenizer_path,model,root):
    from tokenizers import Tokenizer
    t=Tokenizer.from_file(str(tokenizer_path))
    count=lambda s:len(t.encode(s,add_special_tokens=False).ids)
    rows=[]
    for case in json.loads((root/'canonical_results.json').read_text())['rows']:
        if case['family']!='clause_permutation':continue
        for rep in case['representations']:
            rows.append({'family':'clause','source':case['source'],'tokens':{k:count(rep[k]) for k in ('native','json','compact_json')}})
    for case in json.loads((root/'transport_results.json').read_text())['rows']:
        if case['family']!='workflow_roundtrip':continue
        rows.append({'family':'workflow','label':case['label'],'tokens':{k:count(v) for k,v in case['representations'].items()}})
    totals={}
    for row in rows:
        d=totals.setdefault(row['family'],{})
        for k,v in row['tokens'].items():d[k]=d.get(k,0)+v
    return {'model_id_supplied_by_operator':model,'tokenizer_sha256':hashlib.sha256(tokenizer_path.read_bytes()).hexdigest(),'classification':'payload only; no prompt, codebook, certificate or API overhead','totals':totals,'rows':rows}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--tokenizer',type=Path,required=True);p.add_argument('--model',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=run(a.tokenizer,a.model,Path(__file__).resolve().parent)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['totals'])
