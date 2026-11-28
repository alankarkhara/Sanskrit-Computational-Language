"""SCL 0.6.3: many-sorted, guarded finite-domain rewrite certification.
Trust boundary: executable checker, not independently proved formal verification.
"""
from dataclasses import dataclass
from itertools import product
import hashlib, json
from .structured_rules import Term, Var, walk, replace

class SortError(ValueError): pass

@dataclass(frozen=True)
class Sig:
    args: tuple
    result: str

@dataclass(frozen=True)
class Guard:
    var: str
    permitted: frozenset

@dataclass(frozen=True)
class SRule:
    id: str
    lhs: object
    rhs: object
    guards: tuple = ()
    source: str = ''
    inherited: tuple = ()
    phase: str = 'phonology'
    suppresses: tuple = ()

class ManySorted:
    def __init__(self, signatures, variables, domains, rules):
        self.sig=dict(signatures); self.varsort=dict(variables)
        self.domains={s:tuple(v) for s,v in domains.items()}; self.rules=tuple(rules)
        self.ids={r.id:r for r in rules}
        if len(self.ids)!=len(self.rules):raise SortError('duplicate identifiers')
        self.phases=('lexical','morphology','phonology')
        for r in rules:
            if r.phase not in self.phases:raise SortError('invalid phase')
            if self.sort(r.lhs)!=self.sort(r.rhs):raise SortError('non-preserving rule')
            lv=self.vars(r.lhs)
            if not self.vars(r.rhs)<=lv:raise SortError('unbound output variables')
            if set(r.inherited)-set(self.ids) or set(r.suppresses)-set(self.ids):raise SortError('unknown inherited or suppressed rule')
            for g in r.guards:
                if g.var not in lv:raise SortError('unbound guard')
                s=self.varsort[g.var]
                if s not in self.domains or not g.permitted or not g.permitted<=set(self.domains[s]):raise SortError('invalid guard')
        def visit(i, stack, done):
            if i in stack:raise SortError('inheritance cycle')
            if i in done:return
            for j in self.ids[i].inherited:visit(j,stack|{i},done)
            done.add(i)
        done=set()
        for i in self.ids:visit(i,set(),done)
    def vars(self,t):
        return {t.name} if isinstance(t,Var) else set().union(*(self.vars(a) for a in t.args)) if t.args else set()
    def sort(self,t,vtypes=None):
        vtypes=vtypes or self.varsort
        if isinstance(t,Var):
            if t.name not in vtypes:raise SortError('untyped variable '+t.name)
            return vtypes[t.name]
        if not isinstance(t,Term) or t.symbol not in self.sig:raise SortError('unknown constructor')
        signature=self.sig[t.symbol]
        if len(signature.args)!=len(t.args):raise SortError('bad arity')
        if any(self.sort(x,vtypes)!=s for x,s in zip(t.args,signature.args)):raise SortError('bad argument sort')
        return signature.result
    def apply(self,t,env):
        if isinstance(t,Var):
            return self.apply(env[t.name],env) if t.name in env else t
        return Term(t.symbol,tuple(self.apply(a,env) for a in t.args))
    def unify(self,left,right,vtypes=None):
        """Robinson unification with sorts at every variable binding and occurs-check."""
        vtypes=vtypes or self.varsort
        if self.sort(left,vtypes)!=self.sort(right,vtypes):return None
        env={}; agenda=[(left,right)]
        while agenda:
            a,b=agenda.pop();a=self.apply(a,env);b=self.apply(b,env)
            if a==b:continue
            if self.sort(a,vtypes)!=self.sort(b,vtypes):return None
            if isinstance(b,Var) and not isinstance(a,Var):a,b=b,a
            if isinstance(a,Var):
                if a.name in self.vars(b):return None
                env[a.name]=b
            elif isinstance(a,Term) and isinstance(b,Term) and a.symbol==b.symbol and len(a.args)==len(b.args):
                agenda.extend(zip(a.args,b.args))
            else:return None
        env={k:self.apply(v,env) for k,v in env.items()}
        for k,v in env.items():
            if self.sort(v,vtypes)!=vtypes[k]:raise SortError('substitution violates sort')
        return env
    def matching(self,p,t):
        if self.sort(p)!=self.sort(t):return None
        env={}
        def go(x,y):
            if isinstance(x,Var):
                if x.name in env:return env[x.name]==y
                if self.sort(x)!=self.sort(y):return False
                env[x.name]=y;return True
            return isinstance(y,Term) and x.symbol==y.symbol and len(x.args)==len(y.args) and all(go(a,b) for a,b in zip(x.args,y.args))
        return env if go(p,t) else None
    def eligible(self,r,env,available,phase):
        if r.id not in available or not set(r.inherited)<=available:return False
        if self.phases.index(r.phase)>self.phases.index(phase):return False
        return all(isinstance(env.get(g.var),Term) and not env[g.var].args and env[g.var].symbol in g.permitted for g in r.guards)
    def transitions(self,t,available=None,phase='phonology'):
        self.sort(t)
        available=set(self.ids) if available is None else set(available)
        results=[]
        for path,node in walk(t):
            candidates=[]
            for r in self.rules:
                if self.sort(node)!=self.sort(r.lhs):continue
                env=self.matching(r.lhs,node)
                if env is not None and self.eligible(r,env,available,phase):candidates.append((r,env))
            suppressed=set().union(*(set(r.suppresses) for r,_ in candidates)) if candidates else set()
            for r,env in candidates:
                if r.id in suppressed:continue
                out=replace(t,path,self.apply(r.rhs,env))
                if self.sort(out)!=self.sort(t):raise SortError('runtime preservation failure')
                results.append((r.id,path,out))
        return results
    def explore(self,start,bound=256):
        self.sort(start);seen={start};queue=[start];edges=[]
        while queue:
            t=queue.pop(0)
            for rid,path,out in self.transitions(t):
                edges.append((t,rid,path,out))
                if out not in seen:
                    if len(seen)>=bound:return {'status':'unknown-bound','states':seen,'edges':edges}
                    seen.add(out);queue.append(out)
        return {'status':'exhausted','states':seen,'edges':edges}
    def critical_pairs(self,max_instances=2048,bound=256):
        """Finite-domain overlap instances; incomplete for infinite types or non-ground guards."""
        pairs=[];count=0
        for i,a in enumerate(self.rules):
            for j,b in enumerate(self.rules):
                if i>j:continue
                va={n:f'A{i}_{n}' for n in self.vars(a.lhs)|self.vars(a.rhs)}
                vb={n:f'B{j}_{n}' for n in self.vars(b.lhs)|self.vars(b.rhs)}
                types={**{v:self.varsort[k] for k,v in va.items()},**{v:self.varsort[k] for k,v in vb.items()}}
                def rename(t,m):return Var(m[t.name]) if isinstance(t,Var) else Term(t.symbol,tuple(rename(x,m) for x in t.args))
                la,ra,lb,rb=rename(a.lhs,va),rename(a.rhs,va),rename(b.lhs,vb),rename(b.rhs,vb)
                for path,node in walk(la):
                    if isinstance(node,Var) or self.sort(node,types)!=self.sort(lb,types):continue
                    sigma=self.unify(node,lb,types)
                    if sigma is None:continue
                    openvars=set()
                    for t in (la,ra,lb,rb):
                        openvars|=self.vars(self.apply(t,sigma))
                    for original in list(va.values())+list(vb.values()):openvars|=self.vars(self.apply(Var(original),sigma))
                    names=sorted(openvars)
                    if any(types[n] not in self.domains for n in names):raise SortError('nonfinite residual variable')
                    for vals in product(*(self.domains[types[n]] for n in names)):
                        count+=1
                        if count>max_instances:return {'status':'unknown-assignment-bound','pairs':pairs}
                        subs={**sigma,**{n:Term(v) for n,v in zip(names,vals)}}
                        ea={n:self.apply(Var(v),subs) for n,v in va.items()}
                        eb={n:self.apply(Var(v),subs) for n,v in vb.items()}
                        if not self.eligible(a,ea,set(self.ids),'phonology') or not self.eligible(b,eb,set(self.ids),'phonology'):continue
                        source=self.apply(la,subs)
                        choices=self.transitions(source)
                        if (a.id,(),self.apply(ra,subs)) not in choices or not any(rid==b.id and p==path for rid,p,_ in choices):continue
                        left=self.apply(ra,subs);right=self.apply(replace(la,path,rb),subs)
                        if left==right:continue
                        L=self.explore(left,bound);R=self.explore(right,bound)
                        status='unknown-bound' if L['status']!='exhausted' or R['status']!='exhausted' else ('joinable' if L['states'] & R['states'] else 'not-joinable-in-exhausted-graph')
                        pairs.append({'rules':(a.id,b.id),'source':source,'left':left,'right':right,'status':status})
        return {'status':'exhaustive-finite-domains' if count<=max_instances else 'unknown','pairs':pairs,'instances':count}

def serialize(t):
    if isinstance(t,Var):return {'var':t.name}
    return {'symbol':t.symbol,'args':[serialize(a) for a in t.args]}

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def sandhi_model():
    """Sourced rule subcases. Inheritance reflects documented context, not full Paninian scope."""
    S=Sig; T=lambda s:Term(s)
    sig={x:S((),'Vowel') for x in ('i','ī','a','e','y','ī-result','ya-result')}
    sig['junction']=S(('Vowel','Vowel'),'Junction')
    sig.update({'resolved':S(('Vowel',),'Junction')})
    # Typed pair (i,i) is homogeneous; an explicit override blocks the general i->y rule.
    x=Var('x');y=Var('y')
    rules=[SRule('6.1.77',Term('junction',(T('i'),y)),Term('resolved',(T('y'),)),
                 (Guard('y',frozenset({'a','i','ī','e'})),),'https://brijs.github.io/ashtadhyayi-explorer/sutra/6.1.77/'),
           SRule('6.1.101',Term('junction',(T('i'),y)),Term('resolved',(T('ī-result'),)),
                 (Guard('y',frozenset({'i','ī'})),),'https://sanskritdictionary.com/panini/6-1-101',
                 suppresses=('6.1.77',))]
    # Note: RHS is a representative boundary outcome; not a complete phonological realization.
    return ManySorted(sig,{'x':'Vowel','y':'Vowel'},{'Vowel':('a','i','ī','e')},rules)

def verbal_condition_model():
    """Typed conflict audit for documented 7.3.101 environment; not a full verb generator.
    Case distinction checks applicability only, existing verbal_059 generates forms.
    """
    S=Sig;T=lambda x:Term(x);v=Var('v');c=Var('c')
    sig={x:S((),'Ending') for x in ('mi','vaḥ','maḥ','ti','si')}
    sig.update({x:S((),'Class') for x in ('thematic','athematic')})
    sig['stem']=S(('Class','Ending'),'VerbState')
    sig['lengthened']=S(('Class','Ending'),'VerbState')
    r=SRule('7.3.101',Term('stem',(c,v)),Term('lengthened',(c,v)),
         (Guard('c',frozenset({'thematic'})),Guard('v',frozenset({'mi','vaḥ','maḥ'}))),
         'https://brijs.github.io/ashtadhyayi-explorer/sutra/7.3.101/',phase='morphology')
    return ManySorted(sig,{'c':'Class','v':'Ending'},
                      {'Class':('thematic','athematic'),'Ending':('mi','vaḥ','maḥ','ti','si')},[r])
