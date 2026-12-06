"""Reproducible small published-annotation excerpt audit (not the full treebank)."""
import json
from pathlib import Path
from benchmarks.treebank075 import evaluate,load_conllu

def audit(path):
    sentences=list(load_conllu(path))
    result=evaluate(path)
    counts={"sentences":len(sentences),"syntactic_words":sum(len(x['tokens']) for x in sentences),"gold_labeled_edges":sum(sum(1 for h,l in x['gold'] if h is not None and l!='_') for x in sentences),"multiword_tokens_excluded":sum(1 for s in Path(path).read_text().splitlines() if s and not s.startswith('#') and '-' in s.split('\t',1)[0])}
    result['counts']=counts
    result['evaluation_class']='small externally published excerpt; no trained parser; no UD-to-karaka mapping'
    result['source']='https://github.com/UniversalDependencies/UD_Sanskrit-UFAL/blob/master/sa_ufal-ud-test.conllu'
    result['observed_accuracy']=None
    result['conditional_precision']=None
    result['conditional_recall']=None
    return result

if __name__=='__main__':
    p=Path(__file__).resolve().parent.parent/'external'/'ufal_published_excerpt_076.conllu'
    print(json.dumps(audit(p),ensure_ascii=False,indent=2))
