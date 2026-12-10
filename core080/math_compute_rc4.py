"""Additive RC4 native computation block: bounded, exact and replayable.

No Python evaluation, implicit coercion, external effects, clocks, or imports
beyond the two versioned internal packages. No claims of theorem proving.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

from .language import parse, tokenize
from . import math_ops_rc4, compute_ops_rc4, precision_ops_rc4
from grammar.math_compute_vocab_data_rc4 import VOCAB

SCHEMA="scl.rc4.math-compute/1"
MAX_BYTES=65536
MAX_DEPTH=32
MAX_NODES=4096
MAX_STEPS=20000
MAX_INTEGER_BITS=256
MAX_TEXT_BYTES=4096
MAX_COLLECTION=256
MAX_REPORT_BYTES=6*1024*1024
IMPORTS={"gaṇita":("math",{**math_ops_rc4.OPS,**precision_ops_rc4.OPS}),"saṅgaṇana":("compute",compute_ops_rc4.OPS)}
SPECIAL={"gaṇanā","upayoga","sthāna","kārya","darśaya","parīkṣā","yadi","sūcī","pāṭha","bhinnam","daśāṃśa","satya","asatya"}
INTEGER=re.compile(r"-?(?:0|[1-9][0-9]{0,76})\Z",re.ASCII)
DECIMAL=re.compile(r"-?(?:0|[1-9][0-9]{0,40})\.[0-9]{1,36}\Z",re.ASCII)

class ComputeError(ValueError): pass

def req(ok,message):
    if not ok:raise ComputeError(message)

def _id(x):return isinstance(x,str) and x.isidentifier()

def _canonical(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def _digest(v):return sha256(_canonical(v)).hexdigest()

def _validate_scalar(x):
    if type(x) is bool:return x
    if type(x) is int:
        req(x.bit_length()<=MAX_INTEGER_BITS,"integer magnitude exceeds package budget")
    elif type(x) is Fraction:
        req(x.numerator.bit_length()<=MAX_INTEGER_BITS and x.denominator.bit_length()<=MAX_INTEGER_BITS,
            "rational numerator or denominator exceeds package budget")
    elif type(x) is str:
        req(len(x.encode())<=MAX_TEXT_BYTES,"text budget exceeded")
    else:
        raise ComputeError("unsupported value type")
    return x

def _safe_value(v,depth=0,budget=None):
    if budget is None:budget=[MAX_NODES]
    budget[0]-=1
    req(budget[0]>=0 and depth<=MAX_DEPTH,"value nesting or size budget exceeded")
    if type(v) in (tuple,list):
        req(len(v)<=MAX_COLLECTION,"collection capacity exceeded")
        return [_safe_value(x,depth+1,budget) for x in v]
    return _validate_scalar(v)

def encode(value):
    v=_safe_value(value)
    def enc(x):
        if type(x) is list:return [enc(a) for a in x]
        if type(x) is Fraction:
            return x.numerator if x.denominator==1 else {"numerator":x.numerator,"denominator":x.denominator}
        return x
    return enc(v)

def _implementation():
    paths=[Path(__file__),Path(math_ops_rc4.__file__),Path(compute_ops_rc4.__file__),Path(precision_ops_rc4.__file__),Path(__file__).with_name("language.py")]
    return {p.name:sha256(p.read_bytes()).hexdigest() for p in paths}

def _registry():
    canonical={}
    for domain,ops in IMPORTS.values():
        for name in ops:
            req(_id(name) and name not in canonical and name not in SPECIAL,"invalid or colliding operation registration")
            canonical[name]=domain
    result={}
    for entry in VOCAB:
        term,concept,domain=entry["term"],entry["concept"],entry["domain"]
        if concept not in canonical:continue
        req(canonical[concept]==domain,"vocabulary maps an operation to the wrong package")
        if not _id(term) or term in SPECIAL:continue
        if term in canonical:
            req(term==concept,"vocabulary conflicts with canonical operator")
        req(term not in result or result[term]==concept,"conflicting executable vocabulary aliases")
        result[term]=concept
    return canonical,result

def vocabulary():
    canonical,aliases=_registry()
    items=[]
    for entry in VOCAB:
        term,concept=entry["term"],entry["concept"]
        status="reference_only"
        if concept in canonical:
            status="native_alias" if aliases.get(term)==concept or term==concept else "canonical_operator_available"
        items.append({**entry,"status":status,
                      "canonical_operator":concept if concept in canonical else None,
                      "required_package":next((k for k,(d,_) in IMPORTS.items() if d==canonical[concept]),None) if concept in canonical else None})
    return dict(schema=SCHEMA,native_imports=list(IMPORTS),terms=items,
                canonical_operators=dict(sorted(canonical.items())),aliases=dict(sorted(aliases.items())))

def _load(source):
    req(isinstance(source,str) and len(source.encode())<=MAX_BYTES,"source must be bounded UTF-8")
    tokens=tokenize(source);depth=0
    req(len(tokens)<=MAX_NODES,"source token budget exceeded")
    for tok in tokens:
        if tok=="(":depth+=1
        elif tok==")":depth-=1
        req(0<=depth<=MAX_DEPTH,"source nesting budget or unbalanced parentheses")
    req(depth==0,"unbalanced parentheses")
    root=parse(source)
    req(type(root) is tuple and len(root)>=3 and root[0]=="gaṇanā" and _id(root[1]),"expected (gaṇanā name ...)")
    return root

@dataclass
class Function:
    params: tuple
    body: object
    env: dict
    funcs: dict

class Machine:
    def __init__(self,root):
        self.root=root
        self.canon,self.alias=_registry()
        self.op={n:op for _,ops in IMPORTS.values() for n,op in ops.items()}
        self.imported=set()
        self.steps=0
        self.trace=[]
        self.outputs=[]
        self.checks=[]
        self.env={}
        self.funcs={}
        self.labels=set()
        self.output_bytes=0

    def spend(self):
        self.steps+=1
        req(self.steps<=MAX_STEPS,"evaluation step budget exceeded")

    def name(self,x,names):
        req(_id(x) and x not in SPECIAL and x not in self.canon and x not in self.alias and x not in names,
            "invalid, reserved or duplicate binding: "+str(x))

    def invoke(self,head):
        name=self.alias.get(head,head)
        if name=="round":
            raise ComputeError("rounding requires an explicit scale and tie policy; use round_half_even or round_half_away")
        req(name in self.canon,"unknown native operation: "+head)
        package_domain=self.canon[name]
        req(any(IMPORTS[i][0]==package_domain for i in self.imported),
            "operation requires an explicit package import: "+head)
        return name

    def validate(self,e,names,funcs):
        if type(e) is str:
            if e in ("satya","asatya") or INTEGER.fullmatch(e):return
            req(e in names,"unbound name: "+e)
            return
        req(type(e)is tuple and e and type(e[0]) is str,"invalid expression")
        head,*args=e
        if head=="pāṭha":
            req(len(args)==1 and type(args[0])is str,"pāṭha requires one text literal")
            _validate_scalar(args[0]);return
        if head=="daśāṃśa":
            req(len(args)==1 and type(args[0])is str and DECIMAL.fullmatch(args[0]),
                "daśāṃśa requires bounded decimal digits (no exponent)")
            return
        if head in ("bhinnam","yadi"):
            req(len(args)==(2 if head=="bhinnam" else 3),"invalid "+head+" arity")
        elif head=="sūcī":
            req(len(args)<=MAX_COLLECTION,"list exceeds capacity")
        elif head in funcs:
            req(len(args)==len(funcs[head].params),"wrong function arity: "+head)
        else:
            self.invoke(head)
        for x in args:self.validate(x,names,funcs)

    def eval(self,e,env,funcs):
        self.spend()
        if type(e)is str:
            if e=="satya":return True
            if e=="asatya":return False
            if INTEGER.fullmatch(e):return _validate_scalar(int(e))
            return env[e]
        head,*args=e
        if head=="yadi":
            cond=self.eval(args[0],env,funcs)
            req(type(cond)is bool,"yadi test must be Boolean")
            return self.eval(args[1] if cond else args[2],env,funcs)
        if head=="pāṭha":return args[0]
        if head=="daśāṃśa":return _validate_scalar(Fraction(args[0]))
        values=[self.eval(a,env,funcs) for a in args]
        if head=="bhinnam":
            num,den=values
            req(type(num)is int and type(den)is int and den!=0,"bhinnam needs integer numerator and nonzero integer denominator")
            return _validate_scalar(Fraction(num,den))
        if head=="sūcī":return _safe_value(values)
        if head in funcs:
            f=funcs[head]
            merged={**f.env,**dict(zip(f.params,values))}
            return self.eval(f.body,merged,f.funcs)
        name=self.invoke(head)
        try:
            result=_safe_value(self.op[name](*values))
        except (ValueError,TypeError,ZeroDivisionError,OverflowError) as e:
            raise ComputeError(name+": "+str(e)) from e
        # Hash inputs/results, not a second copy of entire user arrays per trace row.
        self.trace.append(dict(operator=name,spelling=head,input_digest=_digest(encode(values)),
                               output_digest=_digest(encode(result))))
        return result

    def run(self):
        begun=False
        for row in self.root[2:]:
            req(type(row)is tuple and row and type(row[0])is str,"invalid computation statement")
            head,*a=row
            if head=="upayoga":
                req(not begun and len(a)==1 and isinstance(a[0],str) and a[0] in IMPORTS and a[0] not in self.imported,
                    "imports must be recognized, distinct and declared first")
                self.imported.add(a[0]);continue
            begun=True
            if head=="sthāna":
                req(len(a)==2,"sthāna needs a name and expression")
                key,e=a;self.name(key,{**self.env,**self.funcs})
                self.validate(e,self.env,self.funcs);self.env[key]=self.eval(e,self.env,self.funcs)
            elif head=="kārya":
                req(len(a)==3 and type(a[1])is tuple and a[1] and len(a[1])<=16,"kārya needs a name, parameter list and expression")
                key,params,e=a;self.name(key,{**self.env,**self.funcs})
                available=set(self.env)|set(self.funcs)|{key}
                for p in params:self.name(p,available);available.add(p)
                self.validate(e,set(self.env)|set(params),self.funcs)
                self.funcs[key]=Function(params,e,dict(self.env),dict(self.funcs))
            elif head in ("darśaya","parīkṣā"):
                req(len(a)==(2 if head=="darśaya" else 3) and _id(a[0]) and a[0] not in self.labels,"invalid or duplicate result label")
                self.labels.add(a[0])
                for e in a[1:]:self.validate(e,self.env,self.funcs)
                value=encode(self.eval(a[1],self.env,self.funcs))
                self.output_bytes+=len(_canonical({"name":a[0],"value":value}))
                req(self.output_bytes<=2*1024*1024,"output space budget exceeded")
                if head=="darśaya":self.outputs.append(dict(name=a[0],value=value))
                else:
                    expected=encode(self.eval(a[2],self.env,self.funcs))
                    req(_canonical(value)==_canonical(expected),"exact result check failed: "+a[0])
                    self.checks.append(dict(name=a[0],passed=True,value=value))
            else:raise ComputeError("unsupported top-level statement: "+head)
        req(bool(self.imported),"at least one explicit package import is required")
        req(bool(self.outputs or self.checks),"program must contain a result or exact result check")
        return dict(outputs=self.outputs,checks=self.checks,trace=self.trace)

def run(source):
    root=_load(source)
    report=Machine(root).run()
    payload=dict(schema=SCHEMA,program=root[1],source_sha256=sha256(source.encode()).hexdigest(),
                 vocabulary_sha256=_digest(vocabulary()),implementation_sha256=_implementation(),**report)
    req(len(_canonical(payload))<=MAX_REPORT_BYTES,"certificate output budget exceeded")
    return dict(payload=payload,sha256=_digest(payload))

def verify(source,certificate):
    try:return type(certificate)is dict and _canonical(run(source))==_canonical(certificate)
    except (OSError,ValueError,TypeError,OverflowError,RecursionError,KeyError):return False

def _read(file,limit):
    with Path(file).open("rb") as h:
        data=h.read(limit+1)
    req(len(data)<=limit,"input file exceeds budget")
    return data.decode("utf-8")

def _unique_json(entries):
    d={}
    for key,value in entries:
        req(key not in d,"duplicate JSON key: "+key)
        d[key]=value
    return d

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest="action",required=True)
    s=sp.add_parser("vocabulary")
    s=sp.add_parser("run");s.add_argument("source")
    s=sp.add_parser("certify");s.add_argument("source")
    s=sp.add_parser("verify");s.add_argument("source");s.add_argument("certificate")
    a=p.parse_args(argv)
    try:
        if a.action=="vocabulary":result=vocabulary()
        else:
            source=_read(a.source,MAX_BYTES)
            if a.action=="verify":
                cert=json.loads(_read(a.certificate,2*MAX_REPORT_BYTES),object_pairs_hook=_unique_json)
                result=dict(verified=verify(source,cert))
            else:
                result=run(source)
                if a.action=="run":
                    result={k:result["payload"][k] for k in ("outputs","checks")}
    except (ValueError,TypeError,OSError,OverflowError,RecursionError,KeyError) as err:
        p.exit(2,json.dumps({"state":"invalid","reason":str(err)},ensure_ascii=False)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 1 if result.get("verified") is False else 0
if __name__=="__main__":raise SystemExit(main())
