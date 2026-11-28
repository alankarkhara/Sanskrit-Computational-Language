"""Explicit fuel semantics and observation-qualified certificates for SCL Core.
Fuel counts AST evaluator-entry events, not elapsed time or machine instructions.
Resource exhaustions are observable. For finite specified budgets only.
"""
import hashlib, json
from .language import compile_program, SclError, checked_int, digest
from .rules081 import compile_081
from .independent082 import check as independent_rewrite_check
from .rules081 import certify_081

class ResourceFailure(Exception): pass

def observe(ir, fuel):
    if type(fuel)!=int or fuel<0: raise ValueError('fuel must be nonnegative integer')
    state={'remaining':fuel,'used':0,'trace':[]}
    def ev(node, env, funcs):
        if state['remaining']==0: raise ResourceFailure('fuel_exhausted')
        state['remaining']-=1; state['used']+=1
        op=node[0];state['trace'].append(op)
        if op in ('int','bool','str'):return node[1]
        if op=='var':return env[node[1]]
        if op=='let':
            v=ev(node[2],env,funcs);return ev(node[3],{**env,node[1]:v},funcs)
        if op=='if':return ev(node[2] if ev(node[1],env,funcs) else node[3],env,funcs)
        if op=='call':
            d=funcs[node[1]];values={r:ev(a,env,funcs) for r,a in node[2]}
            return ev(d[4],values,funcs)
        a=ev(node[1],env,funcs);b=ev(node[2],env,funcs)
        if op=='eq':return a==b
        if op=='laghu':return a<b
        if op=='yoga':return checked_int(a+b)
        if op=='vyavakalana':return checked_int(a-b)
        if op=='guṇana':return checked_int(a*b)
        if op=='bhāga':
            if b==0:raise SclError('division by zero')
            if a%b:raise SclError('nonintegral division')
            return checked_int(a//b)
        raise SclError('unexpected op')
    output=[]; values={}; funcs={d[1]:d for d in ir['definitions'] if d[0]=='function'}
    try:
        for d in ir['definitions']:
            if d[0]=='value':values[d[1]]=ev(d[3],values,funcs)
        for _,n in ir['outputs']:output.append(ev(n,values,funcs))
        status='ok';err=None
    except (ResourceFailure,SclError,KeyError,TypeError,OverflowError) as exc:
        status='error';err='fuel_exhausted' if isinstance(exc,ResourceFailure) else str(exc)
    return {'status':status,'output':output,'error':err,'fuel_limit':fuel,'fuel_used':state['used'],
            'fuel_remaining':state['remaining'],'event_trace':state['trace']}

def projection(record, fields):return {f:record[f] for f in fields}

def certify(source, budgets, config=None, fields=('status','output','error')):
    permitted={'status','output','error','fuel_used','fuel_remaining','event_trace'}
    if type(budgets)!=list or not budgets or len(set(budgets))!=len(budgets) or any(type(x)!=int or x<0 or x>1000000 for x in budgets):raise ValueError('invalid budgets')
    if type(fields) not in (list,tuple) or not fields or len(set(fields))!=len(fields) or not set(fields)<=permitted:raise ValueError('invalid observations')
    compiled=compile_081(source,config)
    pairs=[]
    for b in budgets:
        before=observe(compiled['source_ir'],b);after=observe(compiled['target_ir'],b)
        pairs.append({'budget':b,'source':before,'target':after,'preserved':projection(before,fields)==projection(after,fields)})
    proof=certify_081(source,config)
    result={'schema':'scl-resource-084','source_sha256':hashlib.sha256(source.encode()).hexdigest(),
            'rewrites':proof,'observation_fields':list(fields),'resource_model':'ast-entry-fuel-v1',
            'quantification':'exact-only-for-enumerated-budgets','evaluations':pairs,
            'preserved_on_declared_budgets':all(x['preserved'] for x in pairs)}
    return json.loads(json.dumps(result,ensure_ascii=False))

def verify(source, cert):
    try:
        if type(cert)!=dict or cert.get('schema')!='scl-resource-084':return False
        proof=cert['rewrites']
        if not independent_rewrite_check(source,proof):return False
        budgets=[x['budget'] for x in cert['evaluations']]
        expected=certify(source,budgets,proof['input_configuration'],cert['observation_fields'])
        return cert==expected
    except (ValueError,TypeError,IndexError,KeyError,SclError,OverflowError):return False
