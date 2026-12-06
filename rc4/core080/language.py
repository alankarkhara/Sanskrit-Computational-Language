"""A deliberately small, deterministic SCL core.

Not a Sanskrit text analyzer. Grammar is canonical S-expressions with Sanskrit
programming constructs. All admitted programs are total over bounded integers
and terminate structurally (no recursion or loops in this core).
"""
import hashlib
import json
import re
from pathlib import Path

class SclError(ValueError): pass

TOKEN = re.compile(r'\s*(;[^\n]*|\(|\)|"(?:\\.|[^"\\])*"|[^\s()";]+)')
INT_MIN, INT_MAX = -(2**63), 2**63-1

def tokenize(source):
    result=[]; p=0
    while p<len(source):
        m=TOKEN.match(source,p)
        if not m:
            if source[p:].isspace(): break
            raise SclError('invalid character at '+str(p))
        p=m.end(); t=m.group(1)
        if not t.startswith(';'): result.append(t)
    return result

def parse(source):
    ts=tokenize(source); pos=0
    def one():
        nonlocal pos
        if pos>=len(ts): raise SclError('unexpected EOF')
        t=ts[pos]; pos+=1
        if t==')': raise SclError('unexpected )')
        if t=='(':
            out=[]
            while True:
                if pos>=len(ts): raise SclError('unclosed (')
                if ts[pos]==')': pos+=1; return tuple(out)
                out.append(one())
        if t.startswith('"'):
            try: return json.loads(t)
            except (ValueError, json.JSONDecodeError): raise SclError('invalid quoted string')
        return t
    tree=one()
    if pos!=len(ts): raise SclError('trailing forms')
    return tree

def atom(x): return isinstance(x,str)
def form(x, head, arity=None):
    return isinstance(x,tuple) and len(x)>0 and x[0]==head and (arity is None or len(x)==arity)
def identifier(x):
    return atom(x) and re.fullmatch(r'[^\W\d][\wāīūṛṝḷṅñṭḍṇśṣḥṃ]*',x,re.UNICODE) and x not in ('satya','asatya','Int','Bool','String')
def require(cond,msg):
    if not cond: raise SclError(msg)

def checked_int(n):
    require(type(n)==int and INT_MIN<=n<=INT_MAX,'integer overflow')
    return n

def expression(exp, env, functions):
    """Return (type, frozen typed AST). Static checks have no runtime side-effects."""
    if atom(exp):
        if exp in ('satya','asatya'): return ('Bool',('bool',exp=='satya'))
        if re.fullmatch(r'-?(0|[1-9][0-9]*)',exp): return ('Int',('int',checked_int(int(exp))))
        require(exp in env,'undefined identifier: '+exp)
        return (env[exp],('var',exp))
    require(isinstance(exp,tuple) and exp and atom(exp[0]),'invalid expression')
    op=exp[0]
    if op=='pāṭha':
        require(len(exp)==2 and atom(exp[1]),'pāṭha expects text')
        return ('String',('str',exp[1]))
    if op=='yadi':
        require(len(exp)==4,'yadi requires condition and two arms')
        ct,c=expression(exp[1],env,functions); require(ct=='Bool','condition must be Bool')
        lt,l=expression(exp[2],env,functions); rt,r=expression(exp[3],env,functions)
        require(lt==rt,'branch type mismatch')
        return (lt,('if',c,l,r))
    if op=='sthāna':
        require(len(exp)==4 and identifier(exp[1]) and exp[1] not in env,'invalid local binding')
        t,v=expression(exp[2],env,functions)
        et,e=expression(exp[3],{**env,exp[1]:t},functions)
        return (et,('let',exp[1],v,e))
    if op in ('yoga','vyavakalana','guṇana','bhāga','sama','laghu'):
        require(len(exp)==3,'binary operator requires exactly two operands')
        t1,a=expression(exp[1],env,functions); t2,b=expression(exp[2],env,functions)
        if op=='sama': require(t1==t2,'equality operands must have same type'); return ('Bool',('eq',a,b))
        require(t1==t2=='Int','arithmetic requires Int')
        return ('Bool' if op=='laghu' else 'Int',(op,a,b))
    if op=='āhvāna':
        require(len(exp)>=2 and atom(exp[1]) and exp[1] in functions,'unknown function')
        sig=functions[exp[1]]; declared=dict(sig['params'])
        supplied={}; args=[]
        for pair in exp[2:]:
            require(isinstance(pair,tuple) and len(pair)==2 and atom(pair[0]),'argument must be (role value)')
            role=pair[0]; require(role in declared,'unknown role '+role)
            require(role not in supplied,'duplicate role '+role)
            typ,v=expression(pair[1],env,functions)
            require(typ==declared[role],'role type mismatch: '+role)
            supplied[role]=v
        require(set(supplied)==set(declared),'missing required roles')
        return (sig['result'],('call',exp[1],tuple((r,supplied[r]) for r,_ in sig['params'])))
    raise SclError('unknown expression operator: '+op)

def compile_program(source):
    tree=parse(source); require(form(tree,'krama'),'expected (krama ...)')
    imports = [d for d in tree[1:] if isinstance(d,tuple) and d and d[0]=="upayoga"]
    if imports:
        require(imports==[("upayoga","rc3_rules")] and tree[1]==imports[0],
                "expected one leading (upayoga rc3_rules)")
        library_path = Path(__file__).resolve().parents[1] / "language" / "rc3_rules.scl"
        library = parse(library_path.read_text(encoding="utf-8"))
        require(form(library,"krama"),"invalid standard library")
        functions = [decl for decl in library[1:] if form(decl,"kārya")]
        tree = ("krama", *functions, *tree[2:])
    globals_={}; funcs={}; defs=[]; prints=[]; defined_values=set()
    # Signatures are collected ahead of bodies; recursion is forbidden via call graph.
    for decl in tree[1:]:
        require(isinstance(decl,tuple) and decl and atom(decl[0]),'invalid declaration')
        if decl[0]=='kārya':
            require(len(decl)==5 and identifier(decl[1]) and decl[1] not in funcs and decl[1] not in globals_,'invalid/duplicate function')
            require(isinstance(decl[2],tuple) and decl[3] in ('Int','Bool','String'),'invalid function signature')
            params=[]
            for p in decl[2]:
                require(isinstance(p,tuple) and len(p)==2 and identifier(p[0]) and p[1] in ('Int','Bool','String'),'invalid role type')
                require(p[0] not in dict(params),'duplicate formal role')
                params.append((p[0],p[1]))
            funcs[decl[1]]={'params':tuple(params),'result':decl[3]}
        elif decl[0]=='mūlya':
            require(len(decl)==4 and identifier(decl[1]) and decl[2] in ('Int','Bool','String'),'invalid value declaration')
            require(decl[1] not in globals_ and decl[1] not in funcs,'duplicate value')
            globals_[decl[1]]=decl[2]
        elif decl[0]=='darśaya': require(len(decl)==2,'invalid display')
        else: raise SclError('unknown declaration '+decl[0])
    require(set(globals_).isdisjoint(funcs),'name collision')
    for decl in tree[1:]:
        if decl[0]=='kārya':
            name=decl[1]; sig=funcs[name]
            typ,body=expression(decl[4],dict(sig['params']),funcs)
            require(typ==sig['result'],'function return type mismatch '+name)
            defs.append(('function',name,sig['params'],sig['result'],body))
        elif decl[0]=='mūlya':
            typ,val=expression(decl[3],{k:globals_[k] for k in defined_values},funcs)
            require(typ==decl[2],'global value type mismatch')
            defs.append(('value',decl[1],typ,val)); defined_values.add(decl[1])
        else:
            typ,val=expression(decl[1],globals_,funcs)
            prints.append((typ,val))
    # Unconditional dependency audit (including branches); no recursive functions.
    graph={d[1]:set() for d in defs if d[0]=='function'}
    def gather(n):
        if not isinstance(n,tuple): return set()
        if n and n[0]=='call': return {n[1]} | set().union(*(gather(v) for _,v in n[2]))
        return set().union(*(gather(v) for v in n[1:] if isinstance(v,tuple))) if len(n)>1 else set()
    for d in defs:
        if d[0]=='function': graph[d[1]]=gather(d[4])
    visiting=set(); visited=set()
    def dfs(n):
        require(n not in visiting,'recursive call cycle')
        if n in visited:return
        visiting.add(n)
        for v in graph[n]: dfs(v)
        visiting.remove(n);visited.add(n)
    for n in graph:dfs(n)
    ir={'version':'0.8.0','definitions':defs,'outputs':prints,'guarantees':['unique-parse','unique-static-type','explicit-roles','acyclic-functions','deterministic-evaluator']}
    return ir

def evaluate(exp,env,functions,budget):
    budget[0]-=1; require(budget[0]>=0,'evaluation step budget exhausted')
    op=exp[0]
    if op in ('int','bool','str'): return exp[1]
    if op=='var':return env[exp[1]]
    if op=='let': return evaluate(exp[3],{**env,exp[1]:evaluate(exp[2],env,functions,budget)},functions,budget)
    if op=='if':return evaluate(exp[2] if evaluate(exp[1],env,functions,budget) else exp[3],env,functions,budget)
    if op=='call':
        _, name, args=exp; d=functions[name]
        values={r:evaluate(v,env,functions,budget) for r,v in args}
        return evaluate(d[4],values,functions,budget)
    a=evaluate(exp[1],env,functions,budget); b=evaluate(exp[2],env,functions,budget)
    if op=='eq':return a==b
    if op=='laghu':return a<b
    if op=='yoga':return checked_int(a+b)
    if op=='vyavakalana':return checked_int(a-b)
    if op=='guṇana':return checked_int(a*b)
    if op=='bhāga':
        require(b!=0,'division by zero')
        require(a%b==0,'nonintegral division')
        return checked_int(a//b)
    raise SclError('unknown compiled operation')

def run_ir(ir,steps=100000):
    functions={d[1]:d for d in ir['definitions'] if d[0]=='function'}
    budget=[steps]; out=[]
    values={}
    for d in ir['definitions']:
        if d[0]=='value': values[d[1]]=evaluate(d[3],values,functions,budget)
    for _,node in ir['outputs']:out.append(evaluate(node,values,functions,budget))
    return out

def execute(source):return run_ir(compile_program(source))

def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def certify(source):
    ir=compile_program(source)
    return {'schema':'scl-semantic-080','source_sha256':hashlib.sha256(source.encode()).hexdigest(),'ir_sha256':digest(ir),'ir':json.loads(json.dumps(ir,ensure_ascii=False)),'output':run_ir(ir)}
def verify(source,certificate):
    try: return certify(source)==certificate
    except (SclError,TypeError,KeyError,ValueError): return False
