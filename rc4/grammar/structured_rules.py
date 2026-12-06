"""Restricted first-order term rewriting with critical pairs and sourced sandhi.

No assertion of global Pāṇinian precedence or completion is made.
"""
from dataclasses import dataclass
from itertools import count
import json, hashlib

@dataclass(frozen=True)
class Var:
    name: str

@dataclass(frozen=True)
class Term:
    symbol: str
    args: tuple = ()
    def __post_init__(self):
        if not isinstance(self.args, tuple): raise TypeError('args must be tuple')

@dataclass(frozen=True)
class Rule:
    id: str
    lhs: Term
    rhs: object
    source: str = ''
    overrides: tuple = ()

class DerivationError(ValueError): pass

def walk(t, path=()):
    yield path,t
    if isinstance(t,Term):
        for i,a in enumerate(t.args): yield from walk(a,path+(i,))

def at(t,p):
    for i in p: t=t.args[i]
    return t

def replace(t,p,v):
    if not p:return v
    if not isinstance(t,Term):raise DerivationError('invalid position')
    i=p[0]; arr=list(t.args);arr[i]=replace(arr[i],p[1:],v)
    return Term(t.symbol,tuple(arr))

def subst(t,env):
    if isinstance(t,Var):return subst(env[t.name],env) if t.name in env else t
    return Term(t.symbol,tuple(subst(x,env) for x in t.args))

def occurs(name,t,env):
    t=subst(t,env)
    return any(isinstance(x,Var) and x.name==name for _,x in walk(t))

def unify(a,b,env=None):
    env=dict(env or {}); agenda=[(a,b)]
    while agenda:
        a,b=agenda.pop();a=subst(a,env);b=subst(b,env)
        if a==b:continue
        if isinstance(a,Var):
            if occurs(a.name,b,env):return None
            env[a.name]=b
        elif isinstance(b,Var):
            if occurs(b.name,a,env):return None
            env[b.name]=a
        elif isinstance(a,Term) and isinstance(b,Term) and a.symbol==b.symbol and len(a.args)==len(b.args):
            agenda.extend(zip(a.args,b.args))
        else:return None
    return {k:subst(v,env) for k,v in env.items()}

def match(pattern,actual,env=None):
    env=dict(env or {})
    if isinstance(pattern,Var):
        if pattern.name in env:return env if env[pattern.name]==actual else None
        env[pattern.name]=actual;return env
    if not isinstance(actual,Term) or pattern.symbol!=actual.symbol or len(pattern.args)!=len(actual.args):return None
    for a,b in zip(pattern.args,actual.args):
        env=match(a,b,env)
        if env is None:return None
    return env

def renamed(t,prefix):
    if isinstance(t,Var):return Var(prefix+t.name)
    return Term(t.symbol,tuple(renamed(x,prefix) for x in t.args))

def critical_pairs(rules):
    """All non-variable-position first-order overlaps, including root overlaps.
    Ordered pairs are retained; trivial equality joins are not suppressed.
    """
    result=[]
    for i,a in enumerate(rules):
        for j,b in enumerate(rules):
            lhs_a,rhs_a=renamed(a.lhs,f'a{i}_'),renamed(a.rhs,f'a{i}_')
            lhs_b,rhs_b=renamed(b.lhs,f'b{j}_'),renamed(b.rhs,f'b{j}_')
            for p,t in walk(lhs_a):
                if isinstance(t,Var):continue
                sigma=unify(t,lhs_b)
                if sigma is None:continue
                left=subst(rhs_a,sigma)
                right=subst(replace(lhs_a,p,rhs_b),sigma)
                if left!=right:result.append((a.id,b.id,p,left,right))
    return result

def rewrites(t,rules):
    result=[]
    for path,node in walk(t):
        for rule in rules:
            env=match(rule.lhs,node)
            if env is not None:
                result.append((rule.id,replace(t,path,subst(rule.rhs,env))))
    return result

def normal_forms(t,rules,max_states=512):
    seen={t};queue=[t];nf=set();edges=[]
    while queue:
        x=queue.pop(0); successors=rewrites(x,rules)
        if not successors:nf.add(x)
        for rid,y in successors:
            edges.append((x,rid,y))
            if y not in seen:
                if len(seen)>=max_states:raise DerivationError('state bound exceeded')
                seen.add(y);queue.append(y)
    return nf,edges

def check_pairs(rules,max_states=512):
    """Bounded joinability evidence, NOT universal confluence unless hypotheses proved."""
    report=[]
    for a,b,p,left,right in critical_pairs(rules):
        ln,_=normal_forms(left,rules,max_states);rn,_=normal_forms(right,rules,max_states)
        report.append({'rules':[a,b],'position':list(p),'joinable':bool(ln & rn),
                       'left_normals':sorted(map(repr,ln)),'right_normals':sorted(map(repr,rn))})
    return report

# Inherited environment is explicit, not inferred from sūtra number alone.
VOWELS=frozenset('a ā i ī u ū ṛ ṝ ḷ e ai o au'.split())
SAVARNA={'a':'a','ā':'a','i':'i','ī':'i','u':'u','ū':'u','ṛ':'ṛ','ṝ':'ṛ','ḷ':'ḷ'}
YANA={'i':'y','ī':'y','u':'v','ū':'v','ṛ':'r','ṝ':'r','ḷ':'l'}
LONG={'a':'ā','i':'ī','u':'ū','ṛ':'ṝ'}
SOURCES={'6.1.77':'https://www.sanskritlibrary.org/grammatical/data/A.6.1.77.html',
         '6.1.101':'https://sanskritdictionary.com/panini/6-1-101',
         '6.1.87':'https://www.learnsanskrit.org/vyakarana/sounds/ac-sandhi/',
         '6.1.88':'https://www.learnsanskrit.org/vyakarana/sounds/ac-sandhi/'}

def sandhi(left,right,context=('saṃhitā',)):
    """Restricted vowel-final/vowel-initial combination with explicit precedence.
    Inputs are complete tokens. Preserves word-level provenance.
    """
    import unicodedata
    left=unicodedata.normalize('NFC',left);right=unicodedata.normalize('NFC',right)
    if 'saṃhitā' not in context:raise DerivationError('missing saṃhitā environment')
    if not left or not right:raise DerivationError('empty input')
    vowels=sorted(VOWELS,key=len,reverse=True)
    l=next((v for v in vowels if left.endswith(v)),None)
    r=next((v for v in vowels if right.startswith(v)),None)
    if l is None or r is None:raise DerivationError('unsupported phoneme boundary')
    candidates=[]
    if l in SAVARNA and r in SAVARNA and SAVARNA[l]==SAVARNA[r] and SAVARNA[l] in LONG:
        candidates.append(('6.1.101',LONG[SAVARNA[l]],('6.1.77',)))
    if l in YANA:
        candidates.append(('6.1.77',YANA[l]+r,()))
    if l in ('a','ā') and r in ('i','ī','u','ū','ṛ','ṝ'):
        candidates.append(('6.1.87',{'i':'e','ī':'e','u':'o','ū':'o','ṛ':'ar','ṝ':'ar'}[r],()))
    if l in ('a','ā') and r in ('e','ai','o','au'):
        candidates.append(('6.1.88', 'ai' if r in ('e','ai') else 'au',()))
    suppressed={x for _,_,overrides in candidates for x in overrides}
    selected=[x for x in candidates if x[0] not in suppressed]
    if len(selected)!=1:raise DerivationError('no unique supported rule')
    rid,replacement,_=selected[0]
    output=left[:-len(l)]+replacement+right[len(r):]
    return {'input':[left,right],'boundary':[l,r], 'rule':rid,
            'source':SOURCES[rid], 'inherited':['6.1.72: saṃhitāyām'],
            'suppressed':sorted(suppressed),'output':output,'status':'bounded-subcase'}

def certificate(left,right):
    data={'schema':'scl.grammar.structured/0.6.1','derivation':sandhi(left,right)}
    data['digest']=hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    return data

def verify(c):
    if c.get('schema')!='scl.grammar.structured/0.6.1':return False
    try:return certificate(*c['derivation']['input'])==c
    except (KeyError,TypeError,DerivationError):return False
