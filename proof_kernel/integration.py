"""SCL-F0 / AST translation and independently replayable local rewrite certificates.
Accepted fragment: closed exact integer/boolean expression; +,-,*,<,==,and,or,
integer negation and boolean not. No floats, division, calls, names, effects.
"""
from .numeric import Num, Bool, Unary, Binary, typeof, evaluate, check_derivation, TypeErrorF0

class OutsideF0(ValueError): pass

def to_f0(node):
    kind=node[0]
    if kind=='literal':
        if type(node[1]) is int: return Num(node[1])
        if type(node[1]) is bool: return Bool(node[1])
    if kind=='unary':
        op={'-':'neg','na':'not','!':'not'}.get(node[1])
        if op is not None: return Unary(op,to_f0(node[2]))
    if kind=='binary':
        op={'ca':'and','vā':'or'}.get(node[1],node[1])
        if op in ('+','-','*','<','==','and','or'):
            return Binary(op,to_f0(node[2]),to_f0(node[3]))
    raise OutsideF0(f'AST construct outside F0: {kind}')

def certify_local(before,after):
    """Return a certificate only if both terms translate, type-match and evaluate equally."""
    try:
        b,a=to_f0(before),to_f0(after)
        tb,ta=typeof(b),typeof(a)
        if tb!=ta: return None
        bd,ad=check_derivation(b),check_derivation(a)
        if bd['value']!=ad['value']: return None
        return {'schema':'SCL-LocalProof/1','fragment':'SCL-F0',
                'before':before,'after':after,'type':tb,
                'value':bd['value'],'before_steps':bd['steps'],'after_steps':ad['steps'],
                'effect':'pure-total'}
    except (OutsideF0,TypeErrorF0,ValueError,TypeError,RecursionError,RuntimeError):
        return None

def verify_local(c):
    """Reject forged proof metadata; recompute fragment, type, outcomes and derivations."""
    if c.get('schema')!='SCL-LocalProof/1' or c.get('effect')!='pure-total':return False
    result=certify_local(c['before'],c['after'])
    return result is not None and all(c.get(k)==v for k,v in result.items()) and set(c)-set(result) <= {'rule_names'}

def verify_ir_certificates(ir):
    records=ir.get('certificates',[])
    return all(verify_local(c) for c in records) and len(records)==ir.get('rewrite_count',-1)


def verify_all_certificates(ir):
    """Locally replay each certificate. End-to-end source linkage requires source replay."""
    from .symbolic import verify_symbolic
    cs=ir.get('certificates',[])
    return len(cs)==ir.get('rewrite_count') and all(
        verify_symbolic(c) if c.get('schema')=='SCL-Polynomial/1' else verify_local(c)
        for c in cs)

def verify_source_ir(source, ir):
    """Replay the deterministic compiler and compare full IR to supplied artifact.
    This is an executable consistency check, not an independent verified compiler.
    """
    from scl import compile_source
    try:
        rebuilt=compile_source(source,rewrite_policy=ir.get('rewrite_policy','legacy'))
        return rebuilt==ir and verify_all_certificates(ir)
    except (ValueError,TypeError,KeyError,RuntimeError,RecursionError):return False
