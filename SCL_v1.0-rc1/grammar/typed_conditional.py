"""SCL 0.6.2: finite-domain typed conditional first-order rewriting.

Finite-domain critical-pair checking is exhaustive ONLY for declared ground
assignments. It does not establish universal conditional confluence.
"""
from dataclasses import dataclass
from itertools import product
from collections import deque
import hashlib, json
from .structured_rules import Term, Var, match, replace, walk, at, unify, subst

class GrammarError(ValueError): pass

@dataclass(frozen=True)
class Signature:
    arguments: tuple
    result: str

@dataclass(frozen=True)
class Condition:
    variable: str
    allowed: frozenset
    # 'allowed' is a finite set of ground constants from a declared grammatical domain.

@dataclass(frozen=True)
class ConditionalRule:
    id: str
    lhs: object
    rhs: object
    conditions: tuple = ()
    source: str = ''
    phase: str = 'morphology'
    requires: tuple = ()
    overrides: tuple = ()

class TypedSystem:
    def __init__(self, signatures, variables, domains, rules):
        self.signatures=dict(signatures)
        self.variables=dict(variables)
        self.domains={k:tuple(v) for k,v in domains.items()}
        self.rules=tuple(rules)
        ids=[r.id for r in self.rules]
        if len(set(ids))!=len(ids):raise GrammarError('duplicate rule ids')
        if any(not x for x in self.domains.values()):raise GrammarError('empty domain')
        self.by_id={r.id:r for r in self.rules}
        for r in self.rules:
            if set(r.requires)-set(ids) or set(r.overrides)-set(ids):raise GrammarError('unknown rule reference')
            if r.id in r.requires or r.id in r.overrides:raise GrammarError('self dependency/override')
            if self.sort(r.lhs)!=self.sort(r.rhs):raise GrammarError('type preservation failed: '+r.id)
            lhsvars=self.vars_in(r.lhs);rhsvars=self.vars_in(r.rhs)
            if rhsvars-lhsvars:raise GrammarError('unbound RHS variable: '+r.id)
            for c in r.conditions:
                if c.variable not in lhsvars:raise GrammarError('unbound condition variable')
                s=self.variables[c.variable]
                if s not in self.domains or not c.allowed or not set(c.allowed)<=set(self.domains[s]):
                    raise GrammarError('condition outside declared domain')
            if r.phase not in ('lexical','morphology','phonology'):
                raise GrammarError('unknown phase')
        # Dependencies mean obligations must be present in the rule environment.
        # Cyclic dependencies are rejected.
        def visit(k,stack,done):
            if k in stack:raise GrammarError('cyclic dependency')
            if k in done:return
            for p in self.by_id[k].requires:visit(p,stack|{k},done)
            done.add(k)
        done=set()
        for k in ids:visit(k,set(),done)

    def vars_in(self,t):
        if isinstance(t,Var):return {t.name}
        return set().union(*(self.vars_in(a) for a in t.args)) if t.args else set()

    def sort(self,t):
        if isinstance(t,Var):
            if t.name not in self.variables:raise GrammarError('undeclared variable '+t.name)
            return self.variables[t.name]
        if not isinstance(t,Term) or t.symbol not in self.signatures:
            raise GrammarError('unknown term constructor')
        sig=self.signatures[t.symbol]
        if len(t.args)!=len(sig.arguments):raise GrammarError('arity mismatch')
        for a,expected in zip(t.args,sig.arguments):
            if self.sort(a)!=expected:raise GrammarError('argument sort mismatch')
        return sig.result

    def ground_values(self,sort):
        if sort not in self.domains:raise GrammarError('unbounded domain '+sort)
        for name in self.domains[sort]:
            v=Term(name)
            if self.sort(v)!=sort:raise GrammarError('domain item has wrong sort')
            yield v

    def instantiate(self,t,assignment):
        if isinstance(t,Var):return assignment[t.name]
        return Term(t.symbol,tuple(self.instantiate(a,assignment) for a in t.args))

    def satisfies(self,r,assignment):
        return all(assignment.get(c.variable) is not None and
                   isinstance(assignment[c.variable],Term) and
                   assignment[c.variable].symbol in c.allowed and
                   not assignment[c.variable].args for c in r.conditions)

    def enabled(self,r,active,phase):
        order={'lexical':0,'morphology':1,'phonology':2}
        return r.id in active and set(r.requires)<=active and order[r.phase]<=order[phase]

    def steps(self,t,active=None,phase='phonology'):
        active=set(active) if active is not None else set(self.by_id)
        found=[]
        for path,node in walk(t):
            contenders=[]
            for r in self.rules:
                if not self.enabled(r,active,phase):continue
                e=match(r.lhs,node)
                if e is not None and self.satisfies(r,e):contenders.append((r,e))
            suppressed={b for a,_ in contenders for b in a.overrides}
            for r,e in contenders:
                if r.id in suppressed:continue
                nxt=replace(t,path,subst(r.rhs,e))
                if self.sort(nxt)!=self.sort(t):raise GrammarError('runtime type violation')
                found.append((r.id,path,nxt))
        return found

    def reachable(self,start,active=None,phase='phonology',bound=256):
        self.sort(start)
        seen={start};queue=deque([start]);terminals=set();edges=[]
        while queue:
            x=queue.popleft(); moves=self.steps(x,active,phase)
            if not moves:terminals.add(x)
            for rid,p,y in moves:
                edges.append((x,rid,p,y))
                if y not in seen:
                    if len(seen)>=bound:return {'status':'unknown-bound','states':seen,'terminals':terminals,'edges':edges}
                    seen.add(y);queue.append(y)
        return {'status':'exhausted','states':seen,'terminals':terminals,'edges':edges}

    def conditional_pairs(self,max_assignments=4096,phase='phonology'):
        """Enumerates ground instances of overlap unifiers in finite domains.

        Residual metavariables are enumerated; condition satisfaction is tested
        on the *ground* substitution. This is not a universal CP algorithm.
        """
        report=[];count=0
        for ai,a in enumerate(self.rules):
            for bi,b in enumerate(self.rules):
                if not self.enabled(a,set(self.by_id),phase) or not self.enabled(b,set(self.by_id),phase):continue
                # Standardize names apart while preserving declared variable sorts.
                rename_a={n:'A'+str(ai)+'_'+n for n in self.vars_in(a.lhs)|self.vars_in(a.rhs)}
                rename_b={n:'B'+str(bi)+'_'+n for n in self.vars_in(b.lhs)|self.vars_in(b.rhs)}
                def renamed(t,names):
                    return Var(names[t.name]) if isinstance(t,Var) else Term(t.symbol,tuple(renamed(x,names) for x in t.args))
                la,ra=renamed(a.lhs,rename_a),renamed(a.rhs,rename_a)
                lb,rb=renamed(b.lhs,rename_b),renamed(b.rhs,rename_b)
                vtypes={**{v:self.variables[k] for k,v in rename_a.items()},
                        **{v:self.variables[k] for k,v in rename_b.items()}}
                for path,node in walk(la):
                    if isinstance(node,Var):continue
                    sigma=unify(node,lb)
                    if sigma is None:continue
                    vars_left=set()
                    def collect(t):
                        if isinstance(t,Var):vars_left.add(t.name)
                        else:
                            for x in t.args:collect(x)
                    source=subst(la,sigma)
                    collect(source)
                    for cond in (*a.conditions,*b.conditions):
                        original=rename_a[cond.variable] if cond in a.conditions else rename_b[cond.variable]
                        collect(subst(Var(original),sigma))
                    names=sorted(vars_left)
                    vals=[tuple(self.ground_values(vtypes[n])) for n in names]
                    for tuple_values in product(*vals):
                        count+=1
                        if count>max_assignments:return {'status':'unknown-assignment-bound','pairs':report}
                        extra=dict(zip(names,tuple_values))
                        ground={k:subst(v,{**sigma,**extra}) for k,v in sigma.items()}
                        mapping={**ground,**extra}
                        def assignment_for(rule,ren):
                            return {k:subst(Var(v),mapping) for k,v in ren.items()}
                        if not self.satisfies(a,assignment_for(a,rename_a)) or not self.satisfies(b,assignment_for(b,rename_b)):
                            continue
                        src=subst(la,mapping)
                        left=subst(ra,mapping)
                        right=subst(replace(la,path,rb),mapping)
                        if left==right:continue
                        contenders=self.steps(src,phase=phase)
                        ids={rid for rid,p,_ in contenders if p==() or p==path}
                        # Overrides may suppress one side. Such pairs aren't realizable competition.
                        if a.id not in ids or b.id not in ids:continue
                        L=self.reachable(left,phase=phase)
                        R=self.reachable(right,phase=phase)
                        if L['status']!='exhausted' or R['status']!='exhausted':status='unknown-bound'
                        elif L['states'] & R['states']:status='joinable'
                        elif L['terminals'] and R['terminals']:status='divergent'
                        else:status='unknown-cycle'
                        report.append({'rules':(a.id,b.id),'position':path,'start':src,
                                       'left':left,'right':right,'status':status})
        return {'status':'exhaustive-declared-ground-domains','pairs':report}

# A miniature typed Sanskrit-grammar example: conditioned on nominal case.
def demo_system(conflict=False):
    S=Signature
    sig={'prathamā':S((),'Case'),'dvitīyā':S((),'Case'),
         'nominal':S(('Case',),'Phrase'),'agent':S((),'Phrase'),
         'object':S((),'Phrase'),'unknown':S((),'Phrase')}
    x=Var('x')
    rules=[ConditionalRule('agent',Term('nominal',(x,)),Term('agent'),
                 (Condition('x',frozenset({'prathamā'})),),source='SCL-local case licensing'),
           ConditionalRule('object',Term('nominal',(x,)),Term('object'),
                 (Condition('x',frozenset({'dvitīyā'})),),source='SCL-local case licensing')]
    if conflict:
        rules.append(ConditionalRule('conflict',Term('nominal',(x,)),Term('unknown'),
                 (Condition('x',frozenset({'prathamā'})),),source='synthetic counterexample'))
    return TypedSystem(sig,{'x':'Case'},{'Case':('prathamā','dvitīyā')},rules)
