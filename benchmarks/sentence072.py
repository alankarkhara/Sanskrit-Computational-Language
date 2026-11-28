"""SCL 0.7.2: curated sentence and rewriting benchmark.

Independent reference *implementation* uses an explicit hand-authored word-feature
inventory, without calling SCL morphology or sentence parser. Gold labels are
engineering fixtures, NOT externally reviewed Sanskrit grammatical judgments.
"""
from __future__ import annotations
import hashlib, json, statistics, time
from grammar.sentence import parse_sentence, SentenceError
from grammar.rule_execution import Rule, Node, System

# Hand-authored test fixtures independent of MorphologyEngine. Tuples = case, number.
LEX = {
 'rāmaḥ': [('nom','sg')], 'rāmam':[('acc','sg')],
 'rāmau':[('nom','du'),('acc','du')], 'rāmāḥ':[('nom','pl')],
 'rāmeṇa':[('ins','sg')], 'rāmābhyām':[('ins','du'),('dat','du'),('abl','du')],
 'phalam':[('nom','sg'),('acc','sg')], 'phale':[('nom','du'),('acc','du')],
 'phalāni':[('nom','pl'),('acc','pl')], 'devāya':[('dat','sg')],
 'devau':[('nom','du'),('acc','du')], 'devāḥ':[('nom','pl')],
}
VERBS = {
 'paṭhati':('sg',('nom','acc')),'paṭhataḥ':('du',('nom','acc')),
 'paṭhanti':('pl',('nom','acc')),
 'gacchati':('sg',('nom',)),'gacchataḥ':('du',('nom',)),
 'gacchanti':('pl',('nom',)),
 'dadāti':('sg',('nom','acc','dat')),
}
ROLE={'nom':'kartā','acc':'karma','dat':'sampradāna'}

# Each sentence is an independent test fixture selected to exercise dependencies.
SENTENCES = [
 'rāmaḥ phalam paṭhati','phalam rāmaḥ paṭhati','rāmau phale paṭhataḥ',
 'rāmāḥ phalāni paṭhanti','rāmaḥ gacchati','rāmau gacchataḥ',
 'rāmāḥ gacchanti','rāmaḥ devāya phalam dadāti',
 'phalam devāya rāmaḥ dadāti','rāmau phalam paṭhati',
 'phalam rāmam paṭhati','phale rāmau paṭhataḥ',
 'rāmam paṭhati','rāmeṇa phalam paṭhati','rāmau gacchati',
 'rāmaḥ phalam gacchati','rāmāḥ gacchati',
 'rāmaḥ phalam paṭhataḥ','rāmaḥ phalam bhavati',
 'rāmaḥ rāmaḥ paṭhati','phalam phalam paṭhati',
 'devāya rāmaḥ dadāti','rāmaḥ devāya dadāti',
 'rāmeṇa gacchati','rāmābhyām rāmaḥ dadāti',
 'rāmau devau paṭhataḥ','devau rāmau paṭhataḥ',
 'phalāni rāmāḥ paṭhanti',
]

def reference(sentence):
    """Independent finite CSP: return unique normalized role assignments."""
    words=sentence.split()
    if len(words)<2 or words[-1] not in VERBS:return set()
    number, frame=VERBS[words[-1]]
    choices=[]
    for w in words[:-1]:
        opts=[ROLE[c] for c,n in LEX.get(w,()) if c in ROLE and c in frame and (c!='nom' or n==number)]
        if not opts:return set()
        choices.append(sorted(set(opts)))
    from itertools import product
    out=set()
    for assignment in product(*choices):
        if assignment.count('kartā')!=1 or len(set(assignment))!=len(assignment):continue
        out.add(tuple(enumerate(assignment)))
    return out

def scl(sentence):
    try:
        a=parse_sentence(sentence)['payload']['analyses']
        return {tuple(sorted((d['dependent'],d['role']) for d in x['dependencies'])) for x in a}
    except SentenceError:return set()

def lark_baseline(sentence):
    """Actual Lark Earley syntax parsing; independent feature CSP for semantic layer.
    This baseline is *not* a full independent classical Sanskrit grammar.
    """
    from lark import Lark, UnexpectedInput
    # Tokens are already whitespace-separated, and the final word must be a verb.
    p=Lark('start: NOUN+ VERB\nNOUN: /[^ ]+/\nVERB: /[^ ]+/\n%import common.WS\n%ignore WS',parser='earley',lexer='dynamic')
    try:p.parse(sentence)
    except (UnexpectedInput,ValueError):return set()
    return reference(sentence)

def rule_cases():
    """Two paths to same state; incompatible terminals; exception; cycle.
    Abstract rewrite systems, not classical Pāṇinian source-validation.
    """
    return {
      'joinable': (System([Rule('a','stem','A','B'),Rule('b','stem','A','C'),Rule('c','stem','B','D'),Rule('d','stem','C','D')]),Node('A'),'joinable'),
      'divergent':(System([Rule('a','stem','A','B'),Rule('b','stem','A','C')]),Node('A'),'divergent'),
      'exception':(System([Rule('general','stem','A','B'),Rule('special','stem','A','C',guard=('special',),overrides=('general',))]),Node('A',context=('special',)),'single'),
      'cycle':(System([Rule('a','stem','A','B'),Rule('b','stem','B','A')]),Node('A'),'cycle'),
    }

def classify(result):
    if not result['terminating_from_start']:return 'cycle'
    if not result['locally_joinable_from_start']:return 'divergent'
    if result['forks']:return 'joinable'
    return 'single'

def run(rounds=3):
    systems={'SCL dependency analyzer':scl,'Independent finite CSP':reference,'Lark Earley + independent CSP':lark_baseline}
    gold=[reference(s) for s in SENTENCES]
    results={}
    for name,fn in systems.items():
        observed=[fn(s) for s in SENTENCES]
        timings=[]
        for _ in range(3):
            t=time.perf_counter_ns()
            for j in range(rounds):
                for s in SENTENCES:fn(s)
            timings.append((time.perf_counter_ns()-t)/(rounds*len(SENTENCES)))
        results[name]={'exact_matches':sum(a==b for a,b in zip(gold,observed)),
                       'cases':len(SENTENCES),
                       'false_positives':sum(bool(x-g) for x,g in zip(observed,gold)),
                       'false_negatives':sum(bool(g-x) for x,g in zip(observed,gold)),
                       'median_ns_per_sentence':round(statistics.median(timings)),
                       'mismatches':[{'sentence':s,'expected':sorted(g),'actual':sorted(x)} for s,g,x in zip(SENTENCES,gold,observed) if g!=x]}
    interactions={k:{'expected':expected,'actual':classify(sys.analyze(start))} for k,(sys,start,expected) in rule_cases().items()}
    artifact={'schema':'scl.benchmark.sentences/0.7.2','sentence_count':len(SENTENCES),
              'gold_source':'Separate hand-coded finite CSP; not independent Sanskrit-scholar validation',
              'results':results,'rewrite_interactions':interactions,
              'limitations':['Known finite surface inventory; no unrestricted sandhi segmentation',
              'The independent CSP shares a deliberately explicit case-to-role policy, not a classical grammar implementation',
              'Lark is only the syntactic front end; independent CSP handles semantic constraints',
              'Synthetic rewrite interactions are not authentic Pāṇinian critical pairs',
              'Runtime observations depend on local environment and initialization']}
    return artifact
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
