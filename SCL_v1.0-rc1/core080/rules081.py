"""SCL v0.8.1 certified, scope-aware rewrite kernel.

Only structurally verified identities are admitted; arbitrary rewrite propositions
are intentionally not expressible. This is a restricted programming-language
interpretation of scope/inheritance/exception/visibility, not an implementation
of the whole Ashtadhyayi.
"""
import copy
from .language import compile_program, run_ir, digest, SclError, require

# Each entry has a *local mathematical justification*; no broad rewrite theorem claimed.
# The protected constructors enforce integer and Boolean typing from the 080 IR.
RULES = {
 'add-zero-left': {'op':'yoga','pattern':'zero-left','result':'right','type':'Int'},
 'add-zero-right':{'op':'yoga','pattern':'zero-right','result':'left','type':'Int'},
 'sub-zero':{'op':'vyavakalana','pattern':'zero-right','result':'left','type':'Int'},
 'mul-one-left':{'op':'guṇana','pattern':'one-left','result':'right','type':'Int'},
 'mul-one-right':{'op':'guṇana','pattern':'one-right','result':'left','type':'Int'},
 'mul-zero-left':{'op':'guṇana','pattern':'zero-left','result':'zero','type':'Int'},
 'mul-zero-right':{'op':'guṇana','pattern':'zero-right','result':'zero','type':'Int'},
 'if-true':{'op':'if','pattern':'true-condition','result':'then','type':'any'},
 'if-false':{'op':'if','pattern':'false-condition','result':'else','type':'any'},
}
# WARNING: mul-zero is NOT semantics-preserving under eager arithmetic with
# overflow, division errors or evaluation budgets: remove these unsafe rules.
del RULES['mul-zero-left']; del RULES['mul-zero-right']

DEFAULT_RULES=('add-zero-left','add-zero-right','sub-zero','mul-one-left','mul-one-right','if-true','if-false')


def _options(config):
    if config is None: config={}
    require(type(config)==dict,'rule configuration must be an object')
    allowed={'inherited','scopes','rules','exceptions','visibility','max_passes'}
    require(set(config)<=allowed,'unknown rule configuration field')
    inherited=config.get('inherited',{})
    require(type(inherited)==dict,'inherited conditions must be a dictionary')
    require(set(inherited)<={'enabled','phases'},'unknown inherited condition')
    enabled=inherited.get('enabled',True)
    require(type(enabled)==bool,'enabled must be Boolean')
    phases=inherited.get('phases',['initial','simplified'])
    require(type(phases)==list and phases and all(type(x)==str and x in ('initial','simplified') for x in phases) and len(set(phases))==len(phases),'invalid phases')
    scope=config.get('scopes',{})
    require(type(scope)==dict and all(type(k)==str and type(v)==list and all(type(z)==str for z in v) for k,v in scope.items()),'invalid scopes')
    for name in scope: require(name=='global' or name.startswith('function:'),'invalid scope key')
    rules=config.get('rules',list(DEFAULT_RULES))
    require(type(rules)==list and len(set(rules))==len(rules) and all(x in RULES for x in rules),'unknown/duplicate rule')
    exceptions=config.get('exceptions',{})
    require(type(exceptions)==dict and all(k in RULES and type(v)==list and all(x in RULES for x in v) for k,v in exceptions.items()),'invalid exception declaration')
    for winner,losers in exceptions.items():
        require(winner not in losers,'self-suppression')
    visibility=config.get('visibility',{})
    require(type(visibility)==dict and all(k in RULES and type(v)==str and v in phases for k,v in visibility.items()),'invalid rule visibility')
    for scope_name,rs in scope.items():
        require(all(x in RULES for x in rs),'unknown scoped rule')
    passes=config.get('max_passes',24)
    require(type(passes)==int and 1<=passes<=100,'invalid max_passes')
    return {'enabled':enabled,'phases':phases,'scopes':scope,'rules':rules,'exceptions':exceptions,'visibility':visibility,'max_passes':passes}


def _match(rule,node):
    d=RULES[rule]
    if not isinstance(node,(list,tuple)) or len(node)<3 or node[0]!=d['op']: return None
    patt=d['pattern']
    if patt=='zero-left' and node[1]==['int',0]:return node[2]
    if patt=='zero-right' and node[2]==['int',0]:return node[1]
    if patt=='one-left' and node[1]==['int',1]:return node[2]
    if patt=='one-right' and node[2]==['int',1]:return node[1]
    if patt=='true-condition' and node[1]==['bool',True]:return node[2]
    if patt=='false-condition' and node[1]==['bool',False]:return node[3]
    return None


def _at_path(node,path):
    for index in path:node=node[index]
    return node


def _rewrite_node(node,active,opts,phase,steps,path=()):
    if not isinstance(node,list):return node
    # bottom-up, with explicit inhibition: only the initial phase sees original
    # fragments; newly generated nodes are eligible in a later visible phase.
    old=copy.deepcopy(node)
    matches=[]
    for rule in active:
        if opts['visibility'].get(rule,'initial')!=phase:continue
        result=_match(rule,old)
        if result is not None: matches.append((rule,copy.deepcopy(result)))
    if matches:
        suppressed=set()
        for winner,_ in matches:
            suppressed.update(opts['exceptions'].get(winner,[]))
        surviving=[(r,v) for r,v in matches if r not in suppressed]
        require(surviving,'cyclic exception precedence: all applicable rules suppressed')
        results={digest(v) for _,v in surviving}
        require(len(results)==1,'divergent rewrite rules: '+','.join(r for r,_ in surviving))
        choice=surviving[0]
        steps.append({'phase':phase,'path':list(path),'before':old,'after':choice[1],
                      'candidates':[r for r,_ in matches],'suppressed':sorted(set(r for r,_ in matches)-set(r for r,_ in surviving)),
                      'applied':choice[0], 'scope':active.scope_name})
        return choice[1]
    # descend only if current node not rewritten
    return [_rewrite_node(v,active,opts,phase,steps,path+(i,)) if isinstance(v,list) else v for i,v in enumerate(old)]

class Active(list):
    def __init__(self,rs,name): super().__init__(rs);self.scope_name=name


def _optimize(ir,opts):
    import json
    ir=json.loads(json.dumps(ir,ensure_ascii=False))
    steps=[]
    for d in ir['definitions']:
        if d[0]=='function':
            scope='function:'+d[1]
            applicable=set(opts['rules'])
            if 'global' in opts['scopes']:applicable &= set(opts['scopes']['global'])
            if scope in opts['scopes']:applicable &= set(opts['scopes'][scope])
            active=Active(sorted(applicable) if opts['enabled'] else [],scope)
            for phase in opts['phases']:
                for _ in range(opts['max_passes']):
                    new=_rewrite_node(d[4],active,opts,phase,steps)
                    if new==d[4]:break
                    d[4]=new
                else: raise SclError('rewrite pass budget exhausted')
    applicable=set(opts['rules'])
    if 'global' in opts['scopes']:applicable &= set(opts['scopes']['global'])
    active=Active(sorted(applicable) if opts['enabled'] else [],'global')
    for d in ir['definitions']:
        if d[0]=='value':
            for phase in opts['phases']:
                for _ in range(opts['max_passes']):
                    new=_rewrite_node(d[3],active,opts,phase,steps)
                    if new==d[3]:break
                    d[3]=new
                else:raise SclError('rewrite pass budget exhausted')
    for entry in ir['outputs']:
        for phase in opts['phases']:
            for _ in range(opts['max_passes']):
                new=_rewrite_node(entry[1],active,opts,phase,steps)
                if new==entry[1]:break
                entry[1]=new
            else:raise SclError('rewrite pass budget exhausted')
    ir['version']='0.8.1'
    ir['rewrite_policy']='certified-fragment'
    return ir,steps


def compile_081(source,configuration=None):
    opts=_options(configuration)
    baseline=compile_program(source)
    ir,steps=_optimize(baseline,opts)
    return {'source_ir':baseline,'target_ir':ir,'steps':steps,'configuration':opts}


def execute_081(source,configuration=None):
    return run_ir(compile_081(source,configuration)['target_ir'])


def certify_081(source,configuration=None):
    import hashlib
    compiled=compile_081(source,configuration)
    result={'schema':'scl-rule-081','source_sha256':hashlib.sha256(source.encode('utf-8')).hexdigest(),
            'input_configuration':configuration,'compiled':compiled,'source_output':run_ir(compiled['source_ir']),
            'target_output':run_ir(compiled['target_ir']),
            'digest':digest(compiled)}
    import json
    return json.loads(json.dumps(result,ensure_ascii=False))


def verify_081(source,certificate):
    try:
        return isinstance(certificate,dict) and certify_081(source,certificate['input_configuration'])==certificate
    except (ValueError,TypeError,KeyError,IndexError,OverflowError):return False
