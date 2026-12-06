"""Separate, deliberately small F0 certificate checker. No imports from SCL.
Checks equality of closed total expressions under a strict finite grammar.
It is NOT a formal proof of the main compiler or of open symbolic expressions.
"""
import json

class Rejected(ValueError):pass

def ev(node, depth=0):
    if depth>64 or type(node) not in (list,tuple):raise Rejected('invalid AST/depth')
    if len(node)==2 and node[0]=='literal' and type(node[1]) in (int,bool):return node[1]
    if len(node)==3 and node[0]=='unary':
        x=ev(node[2],depth+1)
        if node[1]=='-' and type(x) is int:return -x
        if node[1] in ('na','!') and type(x) is bool:return not x
    if len(node)==4 and node[0]=='binary':
        op=node[1]
        a=ev(node[2],depth+1);b=ev(node[3],depth+1)
        if op in ('+','-','*') and type(a) is int and type(b) is int:
            return {'+':lambda:a+b,'-':lambda:a-b,'*':lambda:a*b}[op]()
        if op=='<' and type(a) is int and type(b) is int:return a<b
        if op=='==' and type(a) is type(b) and type(a) in (int,bool):return a==b
        if op in ('ca','vā') and type(a) is bool and type(b) is bool:
            return a and b if op=='ca' else a or b
    raise Rejected('outside trusted closed F0 fragment')

def check(c):
    try:
        if type(c) is not dict or c.get('schema')!='SCL-LocalProof/1':return False
        a=ev(c['before']);b=ev(c['after'])
        return (type(a) is type(b) and a==b and c.get('effect')=='pure-total'
                and type(c.get('value')) is type(a) and c['value']==a
                and c.get('type')==('int' if type(a) is int else 'bool'))
    except (Rejected,KeyError,TypeError,ValueError,RecursionError,OverflowError):return False
