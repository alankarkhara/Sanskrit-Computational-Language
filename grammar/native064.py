"""SCL 0.6.4 native evidence: source-bound, per-AST-node finite sandhi checks.
This is a conservative evidence sidecar and does not certify arbitrary source semantics.
"""
from __future__ import annotations
import hashlib,json,unicodedata
from scl import lex,Parser,compile_source

def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),default=list)
def sha(x):return hashlib.sha256(canon(x).encode('utf8')).hexdigest()
SOURCES={'6.1.77':'https://www.sanskritlibrary.org/grammatical/data/A.6.1.77.html',
         '6.1.101':'https://sanskritdictionary.com/panini/6-1-101'}
# Bounded authentic sandhi subcases, with explicit exception precedence.
VOWELS={'a','ā','i','ī','u','ū','ṛ','ṝ','e','ai','o','au'}
SAVARNA={'i':'i','ī':'i','u':'u','ū':'u','a':'a','ā':'a','ṛ':'ṛ','ṝ':'ṛ'}
LONG={'i':'ī','u':'ū','a':'ā','ṛ':'ṝ'}
YAN={'i':'y','ī':'y','u':'v','ū':'v','ṛ':'r','ṝ':'r'}
def derive(left,right):
    left=unicodedata.normalize('NFC',left);right=unicodedata.normalize('NFC',right)
    if not left or not right:raise ValueError('empty boundary')
    # longest-token match required for IAST digraph vowels
    a=next((v for v in sorted(VOWELS,key=len,reverse=True) if left.endswith(v)),None)
    b=next((v for v in sorted(VOWELS,key=len,reverse=True) if right.startswith(v)),None)
    if a is None or b is None:raise ValueError('outside vowel-boundary fragment')
    if a in SAVARNA and b in SAVARNA and SAVARNA[a]==SAVARNA[b]:
        rule='6.1.101';result=left[:-len(a)]+LONG[SAVARNA[a]]+right[len(b):]
        suppressed=['6.1.77'] if a in YAN else []
    elif a in YAN:
        rule='6.1.77';result=left[:-len(a)]+YAN[a]+right
        suppressed=[]
    else:raise ValueError('unsupported sandhi pair')
    return {'input':[left,right],'output':result,'rule':rule,'source':SOURCES[rule],
            'inherited_environment':{'saṃhitāyām':'6.1.72','aci':'6.1.77' if rule=='6.1.101' else 'own condition'},
            'adhikāra':('6.1.84' if rule=='6.1.101' else None),
            'apavāda_suppresses':suppressed,'visibility':'sandhi-boundary-only',
            'scholarly_review':'pending'}
def walk_ast(obj,path=()):
    if isinstance(obj,tuple):
        yield path,obj
        for i,v in enumerate(obj):yield from walk_ast(v,path+(i,))
    elif isinstance(obj,list):
        for i,v in enumerate(obj):yield from walk_ast(v,path+(i,))
    elif isinstance(obj,dict):
        for k,v in sorted(obj.items()):yield from walk_ast(v,path+(k,))
def evidence(source):
    source=unicodedata.normalize('NFC',source)
    syntax=Parser(lex(source)).program()
    compiled=compile_source(source,rewrite_policy='certified')
    items=[]
    for path,node in walk_ast(syntax):
        if not isinstance(node,tuple) or len(node)!=4 or node[0]!='call':continue
        callee,args,kwargs=node[1:]
        if callee!=('name','sandhi_pramāṇa'):continue
        if kwargs or len(args)!=2 or any(not isinstance(a,tuple) or a[0]!='literal' or not isinstance(a[1],str) for a in args):
            raise ValueError('sandhi_pramāṇa requires exactly two literal strings')
        analysis=derive(args[0][1],args[1][1]);items.append({'path':list(path),'ast_sha256':sha(node),'analysis':analysis})
    return {'schema':'SCL-NativeGrammarIR/0.6.4','source_sha256':hashlib.sha256(source.encode()).hexdigest(),
            'compiled_ir_sha256':sha(compiled),'nodes':items,'registry_sha256':sha(SOURCES),
            'assurance':'replayable bounded grammar evidence, NOT independently proved compiler soundness'}
def certificate(source):
    payload=evidence(source);return {'payload':payload,'sha256':sha(payload)}
def verify(source,cert):
    try:return cert==certificate(source)
    except (ValueError,KeyError,TypeError):return False
