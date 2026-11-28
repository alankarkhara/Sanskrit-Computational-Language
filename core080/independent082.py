"""Separate, fail-closed v0.8.2 verifier. No dependency on rules081.
Reconstructs the limited rewrite using independently expressed structural rules.
This is executable cross-implementation checking, NOT a proof assistant.
"""
import copy, hashlib, json
from .language import compile_program, digest

IDENTITIES={
 'add-zero-left':('yoga',1,['int',0],2),
 'add-zero-right':('yoga',2,['int',0],1),
 'sub-zero':('vyavakalana',2,['int',0],1),
 'mul-one-left':('guṇana',1,['int',1],2),
 'mul-one-right':('guṇana',2,['int',1],1),
 'if-true':('if',1,['bool',True],2),
 'if-false':('if',1,['bool',False],3),
}
PHASES=('initial','simplified')

def _canonical(obj): return json.loads(json.dumps(obj,ensure_ascii=False))
def _matches(node,name):
    op,index,needle,pick=IDENTITIES[name]
    if type(node)==list and len(node)>pick and node[0]==op and node[index]==needle:
        return copy.deepcopy(node[pick])
    return None

def _validate(conf):
    if conf is None: conf={}
    if type(conf)!=dict or set(conf)-{'inherited','scopes','rules','exceptions','visibility','max_passes'}: raise ValueError('configuration')
    inh=conf.get('inherited',{})
    if type(inh)!=dict or set(inh)-{'enabled','phases'}:raise ValueError('inheritance')
    enabled=inh.get('enabled',True)
    phases=inh.get('phases',list(PHASES))
    if type(enabled)!=bool or type(phases)!=list or not phases or len(set(phases))!=len(phases) or any(p not in PHASES for p in phases):raise ValueError('phases')
    rules=conf.get('rules',list(IDENTITIES))
    if type(rules)!=list or len(set(rules))!=len(rules) or any(r not in IDENTITIES for r in rules):raise ValueError('rules')
    scopes=conf.get('scopes',{})
    if type(scopes)!=dict:raise ValueError('scopes')
    for s,rs in scopes.items():
        if type(s)!=str or not (s=='global' or s.startswith('function:')) or type(rs)!=list or any(r not in IDENTITIES for r in rs):raise ValueError('scope')
    exc=conf.get('exceptions',{})
    if type(exc)!=dict:raise ValueError('exceptions')
    for k,vs in exc.items():
        if k not in IDENTITIES or type(vs)!=list or k in vs or any(v not in IDENTITIES for v in vs):raise ValueError('exception')
    vis=conf.get('visibility',{})
    if type(vis)!=dict or any(k not in IDENTITIES or v not in phases for k,v in vis.items()):raise ValueError('visibility')
    budget=conf.get('max_passes',24)
    if type(budget)!=int or not 1<=budget<=100:raise ValueError('budget')
    return enabled,phases,set(rules),scopes,exc,vis,budget

def _tree(node,active,scope,phase,exc,vis,steps,path=()):
    if type(node)!=list:return node
    matching=[(r,_matches(node,r)) for r in sorted(active) if vis.get(r,'initial')==phase]
    matching=[x for x in matching if x[1] is not None]
    if matching:
        excluded=set()
        for r,_ in matching:excluded.update(exc.get(r,[]))
        survivors=[(r,v) for r,v in matching if r not in excluded]
        if not survivors or len({digest(v) for _,v in survivors})!=1:raise ValueError('conflict')
        winner,value=survivors[0]
        steps.append({'phase':phase,'path':list(path),'before':copy.deepcopy(node),'after':copy.deepcopy(value),
            'candidates':[r for r,_ in matching],
            'suppressed':sorted(set(r for r,_ in matching)-set(r for r,_ in survivors)),
            'applied':winner,'scope':scope})
        return value
    return [_tree(child,active,scope,phase,exc,vis,steps,path+(i,)) if type(child)==list else child for i,child in enumerate(node)]

def check(source,cert):
    try:
        if type(source)!=str or type(cert)!=dict or cert.get('schema')!='scl-rule-081':return False
        if hashlib.sha256(source.encode()).hexdigest()!=cert['source_sha256']:return False
        conf=cert.get('input_configuration')
        enabled,phases,rules,scopes,exc,vis,budget=_validate(conf)
        source_ir=_canonical(compile_program(source))
        target=_canonical(source_ir)
        trace=[]
        def apply(node,scope):
            active=set(rules) if enabled else set()
            if 'global' in scopes:active.intersection_update(scopes['global'])
            if scope in scopes:active.intersection_update(scopes[scope])
            for phase in phases:
                for _ in range(budget):
                    result=_tree(node,active,scope,phase,exc,vis,trace)
                    if result==node:break
                    node=result
                else:raise ValueError('budget')
            return node
        for definition in target['definitions']:
            if definition[0]=='function':definition[4]=apply(definition[4],'function:'+definition[1])
        for definition in target['definitions']:
            if definition[0]=='value':definition[3]=apply(definition[3],'global')
        for output in target['outputs']:output[1]=apply(output[1],'global')
        target['version']='0.8.1';target['rewrite_policy']='certified-fragment'
        compiled={'source_ir':source_ir,'target_ir':target,'steps':trace,'configuration':cert['compiled']['configuration']}
        # Full structural equality; does not trust claimed digest or result.
        if cert['compiled']!={**compiled,'configuration':cert['compiled']['configuration']}:return False
        # Independently normalize settings, matching the compiler's canonical representation.
        canonical={'enabled':enabled,'phases':phases,'scopes':scopes,'rules':list(conf.get('rules',list(IDENTITIES))) if conf else list(IDENTITIES),
            'exceptions':exc,'visibility':vis,'max_passes':budget}
        if compiled['configuration']!=canonical:return False
        if cert.get('digest')!=digest(compiled):return False
        # Explicitly do not trust externally reported outputs; compare with actual evaluator.
        from .language import run_ir
        if cert['source_output']!=run_ir(source_ir) or cert['target_output']!=run_ir(target):return False
        return True
    except (TypeError,ValueError,KeyError,IndexError,OverflowError,RecursionError):return False
