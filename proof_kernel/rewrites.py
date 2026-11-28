"""Finite first-order TRS critical pairs, strictly-size-decreasing certification.
Certification is sufficient, not necessary: linear LHS and strict skeleton decrease
with non-increasing variable occurrences on RHS prove termination for all substitutions.
Confluence uses the standard critical-pair criterion + Newman's lemma.
"""
from dataclasses import dataclass
from collections import Counter, deque

@dataclass(frozen=True)
class Var:
    name: str
@dataclass(frozen=True)
class Fun:
    sym: str
    args: tuple = ()
@dataclass(frozen=True)
class Rule:
    name: str
    lhs: object
    rhs: object


def vars_(t):
    if isinstance(t, Var): return [t.name]
    return [v for a in t.args for v in vars_(a)]
def skeleton(t):
    return 0 if isinstance(t, Var) else 1+sum(skeleton(a) for a in t.args)
def validate(rules):
    arities={}
    for r in rules:
        if not isinstance(r.lhs,Fun): raise ValueError('LHS must have function root')
        if not set(vars_(r.rhs)) <= set(vars_(r.lhs)): raise ValueError('fresh RHS variable')
        if len(vars_(r.lhs)) != len(set(vars_(r.lhs))): raise ValueError('nonlinear LHS not in certified subset')
        if not all(Counter(vars_(r.rhs))[v] <= Counter(vars_(r.lhs))[v] for v in set(vars_(r.rhs))):
            raise ValueError('RHS duplicates a variable')
        if skeleton(r.lhs) <= skeleton(r.rhs): raise ValueError('not strictly skeleton-decreasing')
        for term in (r.lhs,r.rhs):
            def walk(t):
                if isinstance(t,Var):return
                if t.sym in arities and arities[t.sym] != len(t.args): raise ValueError('arity conflict')
                arities[t.sym]=len(t.args)
                for a in t.args:walk(a)
            walk(term)
    return arities

def sub(t,s):
    if isinstance(t,Var): return sub(s[t.name],s) if t.name in s else t
    return Fun(t.sym,tuple(sub(a,s) for a in t.args))
def occurs(name,t,s):
    t=sub(t,s)
    return name in vars_(t)
def unify(a,b):
    eq=[(a,b)]; s={}
    while eq:
        a,b=eq.pop();a=sub(a,s);b=sub(b,s)
        if a==b:continue
        if isinstance(a,Var):
            if occurs(a.name,b,s):return None
            s[a.name]=b
        elif isinstance(b,Var):
            if occurs(b.name,a,s):return None
            s[b.name]=a
        elif a.sym!=b.sym or len(a.args)!=len(b.args):return None
        else:eq.extend(zip(a.args,b.args))
    return {k:sub(v,s) for k,v in s.items()}

def positions(t,p=()):
    if isinstance(t,Var):return []
    out=[p]
    for i,a in enumerate(t.args):out.extend(positions(a,p+(i,)))
    return out
def at(t,p):
    for i in p:t=t.args[i]
    return t
def replace(t,p,v):
    if not p:return v
    i=p[0]; xs=list(t.args);xs[i]=replace(xs[i],p[1:],v)
    return Fun(t.sym,tuple(xs))
def match(pattern,term,env=None):
    env={} if env is None else dict(env)
    if isinstance(pattern,Var):
        if pattern.name in env:return env if env[pattern.name]==term else None
        env[pattern.name]=term;return env
    if isinstance(term,Var) or pattern.sym!=term.sym or len(pattern.args)!=len(term.args):return None
    for a,b in zip(pattern.args,term.args):
        env=match(a,b,env)
        if env is None:return None
    return env

def successors(t,rules):
    out=set()
    for p in positions(t):
        for r in rules:
            m=match(r.lhs,at(t,p))
            if m is not None:out.add(replace(t,p,sub(r.rhs,m)))
    return sorted(out,key=repr)

def fresh(t,prefix):
    if isinstance(t,Var):return Var(prefix+t.name)
    return Fun(t.sym,tuple(fresh(a,prefix) for a in t.args))
def critical_pairs(rules):
    pairs=[]
    for i,r in enumerate(rules):
        a,b=fresh(r.lhs,f'A{i}_'),fresh(r.rhs,f'A{i}_')
        for j,q in enumerate(rules):
            c,d=fresh(q.lhs,f'B{j}_'),fresh(q.rhs,f'B{j}_')
            for pos in positions(c):
                if i==j and pos==():continue  # trivial root self overlap
                m=unify(a,at(c,pos))
                if m is None:continue
                left=sub(d,m)
                right=sub(replace(c,pos,b),m)
                pairs.append({'rules':[r.name,q.name],'position':list(pos),'left':left,'right':right})
    return pairs

def reachable(start,rules,max_states=100000):
    paths={start:[start]};q=deque([start])
    while q:
        t=q.popleft()
        for u in successors(t,rules):
            if u not in paths:
                if len(paths)>=max_states:raise RuntimeError('certificate resources exceeded')
                paths[u]=paths[t]+[u];q.append(u)
    return paths

def check_path(path,rules):
    return all(b in successors(a,rules) for a,b in zip(path,path[1:]))
def certify(rules,max_states=100000):
    arities=validate(rules)
    pairs=critical_pairs(rules)
    records=[]
    for cp in pairs:
        left,right=cp['left'],cp['right']
        p=reachable(left,rules,max_states)
        q=reachable(right,rules,max_states)
        common=set(p)&set(q)
        if not common:
            records.append({**cp,'joinable':False})
            continue
        joined=min(common,key=lambda t:(len(p[t])+len(q[t]),repr(t)))
        x,y=p[joined],q[joined]
        assert check_path(x,rules) and check_path(y,rules)
        records.append({**cp,'joinable':True,'join':joined,'left_path':x,'right_path':y})
    return {'termination_certified':True,'confluence_certified':all(x['joinable'] for x in records),
            'arities':arities,'critical_pairs':records,'method':'strict skeleton decrease + linear LHS + critical pair lemma + Newman'}
