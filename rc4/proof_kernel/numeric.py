"""SCL-F0: total, closed, typed integer/boolean expression calculus.
This module uses precise mathematical integers (Python's arbitrary precision integers).
No variables, function calls, division, floats, state, or I/O belong to F0.
"""
from dataclasses import dataclass
from typing import Union

@dataclass(frozen=True)
class Num: value: int
@dataclass(frozen=True)
class Bool: value: bool
@dataclass(frozen=True)
class Unary:
    op: str
    arg: 'Expr'
@dataclass(frozen=True)
class Binary:
    op: str
    left: 'Expr'
    right: 'Expr'
Expr = Union[Num, Bool, Unary, Binary]
class TypeErrorF0(Exception): pass


def typeof(e: Expr) -> str:
    if type(e) is Num and type(e.value) is int: return 'Int'
    if type(e) is Bool and type(e.value) is bool: return 'Bool'
    if type(e) is Unary:
        t = typeof(e.arg)
        if (e.op, t) == ('neg', 'Int'): return 'Int'
        if (e.op, t) == ('not', 'Bool'): return 'Bool'
    if type(e) is Binary:
        a, b = typeof(e.left), typeof(e.right)
        if e.op in ('+', '-', '*') and a == b == 'Int': return 'Int'
        if e.op in ('<', '==') and a == b == 'Int': return 'Bool'
        if e.op in ('and', 'or') and a == b == 'Bool': return 'Bool'
    raise TypeErrorF0(f'ill-typed F0 expression: {e!r}')


def value(e): return type(e) in (Num, Bool)


def primitive(e):
    if type(e) is Unary and value(e.arg):
        if e.op == 'neg': return Num(-e.arg.value)
        if e.op == 'not': return Bool(not e.arg.value)
    if type(e) is Binary and value(e.left) and value(e.right):
        a,b=e.left.value,e.right.value
        return {'+':lambda:Num(a+b),'-':lambda:Num(a-b),'*':lambda:Num(a*b),
                '<':lambda:Bool(a<b),'==':lambda:Bool(a==b),
                'and':lambda:Bool(a and b),'or':lambda:Bool(a or b)}[e.op]()
    raise ValueError('not a primitive redex')


def step(e):
    """One CBV left-to-right small-step; returns None precisely on values for well-typed terms."""
    typeof(e)
    if value(e): return None
    if type(e) is Unary:
        if not value(e.arg): return Unary(e.op, step(e.arg))
        return primitive(e)
    if type(e) is Binary:
        if not value(e.left): return Binary(e.op, step(e.left), e.right)
        if not value(e.right): return Binary(e.op, e.left, step(e.right))
        return primitive(e)
    raise AssertionError('unreachable for well-typed F0')


def evaluate(e, fuel=100000):
    typeof(e)
    for _ in range(fuel):
        if value(e): return e
        e = step(e)
    raise RuntimeError('evaluation fuel exhausted (not a counterexample)')


def size(e):
    if value(e): return 1
    if type(e) is Unary: return 1+size(e.arg)
    return 1+size(e.left)+size(e.right)


def check_derivation(e, limit=100000):
    """Replay check each F0 reduction: progress, type preservation, and strictly lower size."""
    t=typeof(e); steps=0
    while not value(e):
        n=step(e)
        assert n is not None and typeof(n)==t and size(n)<size(e)
        e=n; steps+=1
        if steps>limit: raise RuntimeError('resource bound exceeded')
    return {'type':t,'value':e.value,'steps':steps}
