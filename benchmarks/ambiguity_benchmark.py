"""Benchmark 0.7.0: SCL vs two explicit Python baselines.

These are algorithms, NOT benchmarks of the languages Python/Rust/Haskell themselves.
The conventional parser intentionally uses first-match disambiguation; the typed
constraint baseline independently enumerates valid morphological states.
"""
from __future__ import annotations
import json, statistics, time, unicodedata
from pathlib import Path
from morphology.engine import MorphologyEngine
from grammar.ambiguity069 import resolve_nominal

GOLD = [
  ('rāmaḥ',{},'UNIQUE'),('rāmam',{},'UNIQUE'),('rāmeṇa',{},'UNIQUE'),
  ('rāmābhyām',{},'AMBIGUOUS'),('rāmābhyām',{'vibhakti':'tṛtīyā'},'UNIQUE'),
  ('rāmābhyām',{'vibhakti':'caturthī'},'UNIQUE'),('rāmābhyām',{'vibhakti':'pañcamī'},'UNIQUE'),
  ('rāmābhyām',{'vibhakti':'prathamā'},'NO_ANALYSIS'),
  ('phalam',{},'AMBIGUOUS'),('phalam',{'vibhakti':'dvitīyā'},'UNIQUE'),
  ('phalam',{'vibhakti':'prathamā'},'UNIQUE'),
  ('phalāni',{},'AMBIGUOUS'),
  ('rāmau',{},'AMBIGUOUS'),('rāmau',{'vacana':'dvivacana'},'AMBIGUOUS'),
  ('sītāyām',{},'UNIQUE'),('latābhyām',{},'AMBIGUOUS'),
  ('abcdefgh',{},'NO_ANALYSIS'),('rāmābhyām',{'vacana':'bahuvacana'},'NO_ANALYSIS')
]

def shape(a):
    return {k:getattr(a,k) for k in ('lemma','vibhakti','vacana','liṅga')}

# Explicit conventional parser baseline: a common but deliberately weaker
# choice of returning the first grammar match (no ambiguity diagnostics).
class FirstMatchParser:
    def __init__(self): self.engine=MorphologyEngine()
    def decide(self, surface, constraints):
        for a in self.engine.analyze(surface):
            if all(getattr(a,k)==v for k,v in constraints.items()): return 'UNIQUE'
        return 'NO_ANALYSIS'

# Typed-constraint baseline: comparable semantics to the SCL gate, implemented
# separately, illustrating these properties are not uniquely Sanskrit-based.
class TypedConstraintParser:
    def __init__(self): self.engine=MorphologyEngine()
    def decide(self, surface, constraints):
        analyses=[shape(a) for a in self.engine.analyze(surface)]
        selected=[a for a in analyses if all(a[k]==v for k,v in constraints.items())]
        return 'NO_ANALYSIS' if not selected else 'UNIQUE' if len(selected)==1 else 'AMBIGUOUS'

class SCLGate:
    def decide(self,surface,constraints):
        return resolve_nominal(surface,constraints,require_unique=False)['status']

def run(rounds=100):
    systems={'SCL evidence gate':SCLGate(),'First-match parser':FirstMatchParser(),
             'Typed constraint parser':TypedConstraintParser()}
    data={}
    for name,system in systems.items():
        predictions=[]
        for surface,constraints,gold in GOLD:
            predictions.append(system.decide(surface,constraints))
        right=sum(p==r[2] for p,r in zip(predictions,GOLD))
        false_accept=sum(p=='UNIQUE' and r[2]!='UNIQUE' for p,r in zip(predictions,GOLD))
        missed_ambiguities=sum(r[2]=='AMBIGUOUS' and p!='AMBIGUOUS' for p,r in zip(predictions,GOLD))
        elapsed=[]
        for j in range(5):
            t=time.perf_counter_ns()
            for _ in range(rounds):
                for surface,constraints,_ in GOLD:system.decide(surface,constraints)
            elapsed.append((time.perf_counter_ns()-t)/(rounds*len(GOLD)))
        data[name]={'correct':right,'total':len(GOLD),'false_unique_acceptances':false_accept,
                    'missed_ambiguities':missed_ambiguities,
                    'median_ns_per_case':round(statistics.median(elapsed)),
                    'predictions':predictions}
    return {'protocol':'Controlled 18-case nominal morphology benchmark; shared morphological lexicon; warmed Python process; 5 batches; median ns/case; illustrative first-match baseline',
            'cases':[{'surface':s,'constraints':c,'gold':g} for s,c,g in GOLD], 'results':data,
            'limitations':['Golden labels are internally constructed, not externally expert reviewed',
              'Both reference baselines are Python implementations, not evaluations of programming-language ecosystems',
              'Shared morphology lexicon means accuracy measures disambiguation policy, not lexicon quality',
              'Microbenchmarks depend on hardware, runtime and Python implementation; do not generalize speed claims',
              'SCL and typed baseline follow the same exhaustive analysis policy by design']}

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--rounds',type=int,default=100)
    a=ap.parse_args()
    print(json.dumps(run(a.rounds),ensure_ascii=False,indent=2))
