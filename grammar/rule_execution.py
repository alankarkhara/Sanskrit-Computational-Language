"""SCL 0.6 bounded, declarative rule execution laboratory.

This is an auditable *model* of selected grammatical rule interactions, not
an encoding of Pāṇini's general conflict machinery. Pure operations and
exhaustive reachability on a finite reduction graph support independent replay.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Tuple
import hashlib, json

SCHEMA = 'scl.panini.rule-execution/0.6'
PHASES = ('stem', 'sandhi', 'terminal')

class RuleError(ValueError): pass

@dataclass(frozen=True)
class Rule:
    name: str
    phase: str
    lhs: str
    rhs: str
    inherits: Tuple[str, ...] = ()
    guard: Tuple[str, ...] = ()
    overrides: Tuple[str, ...] = ()
    reference: str = ''

@dataclass(frozen=True)
class Node:
    text: str
    phase: str = 'stem'
    context: Tuple[str, ...] = ()

# The transition step replaces *a complete symbolic term*, avoiding
# inadvertent claims about arbitrary substring rewrites or sandhi boundaries.
def _canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':'))

def _digest(x): return hashlib.sha256(_canonical(x).encode()).hexdigest()

class System:
    def __init__(self, rules, phase_order=PHASES):
        self.rules = tuple(rules)
        self.by_name = {r.name:r for r in self.rules}
        if len(self.by_name) != len(self.rules): raise RuleError('duplicate rule identifier')
        if len(set(phase_order)) != len(phase_order): raise RuleError('duplicate phase')
        self.phases = tuple(phase_order)
        for r in self.rules:
            if r.phase not in self.phases or not r.name or not r.lhs or not r.rhs or r.lhs==r.rhs:
                raise RuleError('invalid rule declaration')
            if any(n not in self.by_name for n in r.overrides): raise RuleError('unknown overridden rule')
            if any(n not in self.by_name and n not in self.phases for n in r.inherits):
                raise RuleError('unknown inherited condition')
            if r.name in r.overrides: raise RuleError('self override')
        self._check_cycles(lambda r:r.inherits, 'inheritance')
        self._check_cycles(lambda r:r.overrides, 'exception')

    def _check_cycles(self, relations, kind):
        done=set(); active=set()
        def visit(name):
            if name in active: raise RuleError(kind+' cycle')
            if name in done: return
            active.add(name)
            for n in relations(self.by_name[name]):
                if n in self.by_name: visit(n)
            active.remove(name); done.add(name)
        for n in self.by_name: visit(n)

    def _inherited(self, rule, node):
        # Inheritance is an explicit environment contract: inherited rule names
        # must be present as evidence tokens, NOT automatically inferred.
        return all(x in node.context for x in rule.inherits)

    def candidates(self, node):
        if node.phase not in self.phases: raise RuleError('invalid state phase')
        found=[r for r in self.rules if r.phase==node.phase and r.lhs==node.text
               and set(r.guard).issubset(node.context) and self._inherited(r,node)]
        # Exceptions suppress specific overridden rules when both applicable.
        suppressed={n for r in found for n in r.overrides}
        return tuple(sorted((r for r in found if r.name not in suppressed), key=lambda r:r.name))

    def successors(self,node):
        out=[(r.name,Node(r.rhs,node.phase,node.context)) for r in self.candidates(node)]
        # A phase may advance only when no rule is currently applicable.
        if not out and node.phase!=self.phases[-1]:
            i=self.phases.index(node.phase)
            out.append(('@phase',Node(node.text,self.phases[i+1],node.context)))
        return tuple(out)

    def explore(self, start, max_states=512):
        # BFS, bounded explicitly. Reject cycles instead of asserting termination.
        pending=[start]; seen={start:0}; edges=[]; terminals=set()
        while pending:
            cur=pending.pop(0)
            succ=self.successors(cur)
            if not succ: terminals.add(cur)
            for label,nxt in succ:
                edges.append((cur,label,nxt))
                if nxt not in seen:
                    if len(seen)>=max_states: raise RuleError('exploration bound exceeded')
                    seen[nxt]=len(seen);pending.append(nxt)
        return {'nodes':tuple(seen),'edges':tuple(edges),'normal_forms':tuple(sorted(terminals,key=lambda n:(n.phase,n.text,n.context)))}

    def analyze(self,start, max_states=512):
        g=self.explore(start,max_states)
        # Finite graph cycle check: absence of cycles gives termination FOR
        # THIS START STATE (not for every possible state).
        adj={n:[] for n in g['nodes']}
        for src,_,dst in g['edges']:adj[src].append(dst)
        visited=set(); active=set();cycle=False
        def dfs(n):
            nonlocal cycle
            if n in active: cycle=True;return
            if n in visited:return
            active.add(n)
            for nxt in adj[n]:dfs(nxt)
            active.remove(n);visited.add(n)
        dfs(start)
        # Compare reachable normal form sets of competing immediate branches.
        def reachable_normals(n):
            got=set(); todo=[n]; visited=set()
            while todo:
                a=todo.pop()
                if a in visited: continue
                visited.add(a)
                if not adj[a]:got.add(a)
                else:todo.extend(adj[a])
            return got
        forks=[]
        for n in g['nodes']:
            succ=adj[n]
            for i in range(len(succ)):
                for j in range(i+1,len(succ)):
                    shared=reachable_normals(succ[i]) & reachable_normals(succ[j])
                    forks.append({'source':asdict(n),'left':asdict(succ[i]),'right':asdict(succ[j]),
                                  'joinable':bool(shared)})
        confluent=not cycle and all(x['joinable'] for x in forks)
        return {'terminating_from_start':not cycle,'locally_joinable_from_start':all(x['joinable'] for x in forks),
                'confluent_from_start':confluent,'normal_forms':[asdict(n) for n in g['normal_forms']],
                'forks':forks,'states_explored':len(g['nodes']), 'edges_explored':len(g['edges'])}

    def spec(self):return {'schema':SCHEMA,'phases':list(self.phases),'rules':[asdict(r) for r in self.rules]}

    def certificate(self,start):
        payload={'system':self.spec(),'start':asdict(start),'analysis':self.analyze(start)}
        return {'payload':payload,'sha256':_digest(payload)}


def verify_certificate(cert,max_states=512):
    """Reconstruct from declared rules; never trust certificate's conclusions."""
    try:
        if not isinstance(cert,dict) or set(cert)!={'payload','sha256'}: return False
        payload=cert['payload']; spec=payload['system']
        if spec['schema']!=SCHEMA:return False
        rules=[Rule(**{**r,'inherits':tuple(r['inherits']),'guard':tuple(r['guard']),
                         'overrides':tuple(r['overrides'])}) for r in spec['rules']]
        sys=System(rules,tuple(spec['phases']))
        start=Node(**{**payload['start'],'context':tuple(payload['start']['context'])})
        return _digest(payload)==cert['sha256'] and sys.certificate(start)==cert
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError): return False


def demonstration():
    # Illustrative *symbolic* systems, not authentic sūtra derivations.
    good=System([Rule('r1','stem','A','B'),Rule('r2','stem','A','C'),
                 Rule('r3','stem','B','D'),Rule('r4','stem','C','D')])
    bad=System([Rule('r1','stem','A','B'),Rule('r2','stem','A','C')])
    exceptional=System([Rule('general','stem','A','B'),
                        Rule('special','stem','A','C',guard=('special_context',),overrides=('general',))])
    return {'joinable':good.certificate(Node('A')),
            'divergent':bad.certificate(Node('A')),
            'exception':exceptional.certificate(Node('A',context=('special_context',)))}
