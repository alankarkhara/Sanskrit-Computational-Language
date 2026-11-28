"""Proof-producing equality decision for *integer polynomial* ASTs.
A polynomial canonical form is a finite map from monomials to integer coefficients.
This is complete for equality in the commutative ring Z[x_1,...,x_n].
No division, effects, floating-point numbers, comparisons, or function calls.
"""

def canonical(node):
    tag=node[0]
    if tag=='literal' and type(node[1]) is int:
        return {(): node[1]} if node[1] else {}
    if tag=='name': return {((node[1],1),):1}
    if tag=='unary' and node[1]=='-':return scale(canonical(node[2]),-1)
    if tag=='binary':
        op=node[1]
        if op not in ('+','-','*'):raise ValueError('outside polynomial fragment')
        a,b=canonical(node[2]),canonical(node[3])
        if op=='+':return add(a,b)
        if op=='-':return add(a,scale(b,-1))
        return multiply(a,b)
    raise ValueError('outside polynomial fragment')

def add(a,b):
    c=dict(a)
    for m,v in b.items():c[m]=c.get(m,0)+v
    return {k:v for k,v in c.items() if v}
def scale(a,c):return {k:v*c for k,v in a.items() if v*c}
def multiply(a,b):
    out={}
    for ma,va in a.items():
        for mb,vb in b.items():
            exp={}
            for x,n in ma+mb:exp[x]=exp.get(x,0)+n
            mon=tuple(sorted(exp.items()))
            out[mon]=out.get(mon,0)+va*vb
    return {k:v for k,v in out.items() if v}
def serialize(p):
    return [{'monomial':[[x,n] for x,n in key], 'coefficient':value} for key,value in sorted(p.items())]
def certify_symbolic(before,after):
    try:
        b,a=canonical(before),canonical(after)
        if b!=a:return None
        return {'schema':'SCL-Polynomial/1','before':before,'after':after,
                'canonical':serialize(b),'domain':'integer-polynomial-all-valuations',
                'effect':'pure-total-under-typed-integer-bindings'}
    except (ValueError,TypeError,RecursionError,OverflowError):return None
def verify_symbolic(cert):
    if set(cert)!={'schema','before','after','canonical','domain','effect'}:return False
    if cert.get('schema')!='SCL-Polynomial/1':return False
    return certify_symbolic(cert['before'],cert['after'])==cert
