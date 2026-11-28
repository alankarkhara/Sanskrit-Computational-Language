"""Finite morphology adversarial benchmark; labels are internally specified, NOT independently reviewed.
Lark Earley is an actual parser library; generated grammar enumerates the same finite morphology
inventory, so this tests parsing/ambiguity handling, NOT general grammar superiority.
"""
import json, statistics, time
from functools import lru_cache
from morphology.engine import MorphologyEngine, CASES, NUMBERS
from grammar.ambiguity069 import resolve_nominal
from lark import Lark

ENGINE=MorphologyEngine()
@lru_cache(None)
def parser():
    # Ambiguous grammar with independent alternatives retained in an Earley forest.
    all_forms=sorted({a.surface for v in ENGINE._index.values() for a in v},key=lambda s:(-len(s),s))
    # terminal alternation captures surface tokens; analysis count comes from grammar rule alternatives
    lines=['start: '+ ' | '.join('form_'+str(i) for i in range(len(all_forms)))]
    for i,f in enumerate(all_forms):lines.append('form_'+str(i)+': '+json.dumps(f,ensure_ascii=False))
    return Lark('\n'.join(lines),parser='earley',ambiguity='explicit')

class LarkEarleyBaseline:
    def __init__(self):self.p=parser()
    def decide(self,s,c):
        try:self.p.parse(s)
        except Exception:return 'NO_ANALYSIS'
        analyses=[a for a in ENGINE.analyze(s) if all(getattr(a,k)==v for k,v in c.items())]
        return 'NO_ANALYSIS' if not analyses else 'UNIQUE' if len(analyses)==1 else 'AMBIGUOUS'
class CachedTypedBaseline:
    def decide(self,s,c):
        x=[a for a in ENGINE.analyze(s) if all(getattr(a,k)==v for k,v in c.items())]
        return 'NO_ANALYSIS' if not x else 'UNIQUE' if len(x)==1 else 'AMBIGUOUS'
class SCLBaseline:
    def decide(self,s,c):return resolve_nominal(s,c,require_unique=False)['status']

def corpus():
    items=[]
    # all generated forms, all potentially homographic cases, plus invalid vowel edits
    for surface in sorted(ENGINE._index):
        a=ENGINE.analyze(surface)
        items.append((surface,{},'UNIQUE' if len(a)==1 else 'AMBIGUOUS'))
        for case in ('prathamā','dvitīyā','tṛtīyā'):
            n=sum(z.vibhakti==case for z in a)
            items.append((surface,{'vibhakti':case},'NO_ANALYSIS' if n==0 else 'UNIQUE' if n==1 else 'AMBIGUOUS'))
    for bad in ['rāmena','rāmēṇa','rāmābhyam','rāmābhyaṃ','phalan','latayam','not-sanskrit','']:
        if not ENGINE.analyze(bad):items.append((bad,{},'NO_ANALYSIS'))
    return items

def run(rounds=5):
    cases=corpus(); systems={'SCL evidence gate':SCLBaseline(),'Typed-constraint Python':CachedTypedBaseline(),'Lark Earley + morphology':LarkEarleyBaseline()}
    results={}
    for name,model in systems.items():
        predicted=[model.decide(s,c) for s,c,_ in cases]
        times=[]
        for _ in range(5):
            t=time.perf_counter_ns()
            for j in range(rounds):
                for s,c,_ in cases:model.decide(s,c)
            times.append((time.perf_counter_ns()-t)/(rounds*len(cases)))
        results[name]={'correct':sum(p==g for p,(_,_,g) in zip(predicted,cases)),'total':len(cases),'false_unique':sum(p=='UNIQUE' and g!='UNIQUE' for p,(_,_,g) in zip(predicted,cases)),'median_ns_per_case':round(statistics.median(times))}
    return {'case_count':len(cases),'gold_source':'mechanically generated from the same finite inflection lexicon; NOT independent Sanskrit expert review','results':results,'limitations':['Shared finite lexicon, not an independent grammar accuracy evaluation','Lark baseline parses token forms; morphological feature assignments still use the shared finite morphology engine','Synthetic cases do not reflect natural Sanskrit frequency','Environment-specific Python timings; not a cross-language benchmark']}
if __name__=='__main__':print(json.dumps(run(),indent=2,ensure_ascii=False))
