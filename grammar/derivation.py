"""Bounded, generative vowel-sandhi derivation engine. Not a full Aṣṭādhyāyī interpreter."""
from __future__ import annotations
import hashlib, json, unicodedata
from pathlib import Path

class DerivationError(ValueError): pass
REGISTRY_PATH = Path(__file__).with_name('sutra_registry.json')
SCHEMA = 'scl.panini.derivation/1'
VOWELS = ('a','ā','i','ī','u','ū','ṛ','ṝ','ḷ','e','ai','o','au')
LONG = {'a':'ā','ā':'ā','i':'ī','ī':'ī','u':'ū','ū':'ū','ṛ':'ṝ','ṝ':'ṝ','ḷ':'ḹ'}
FAMILY = {'a':'a','ā':'a','i':'i','ī':'i','u':'u','ū':'u','ṛ':'ṛ','ṝ':'ṛ','ḷ':'ḷ'}
YAN = {'i':'y','ī':'y','u':'v','ū':'v','ṛ':'r','ṝ':'r','ḷ':'l'}

def canon(obj): return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',',':'))
def sha(obj): return hashlib.sha256(canon(obj).encode('utf-8')).hexdigest()
def registry():
    obj=json.loads(REGISTRY_PATH.read_text(encoding='utf-8'))
    validate_registry(obj)
    return obj

def validate_registry(data):
    if data.get('schema')!='scl.panini.registry/1':raise DerivationError('Unsupported registry schema')
    items=data.get('rules',[])
    by={r['id']:r for r in items}
    if len(by)!=len(items):raise DerivationError('Duplicate sūtra ID')
    seen=set(); active=set()
    def visit(key):
        if key not in by:raise DerivationError('Missing dependency: '+key)
        if key in active:raise DerivationError('Cyclic sūtra dependencies')
        if key in seen:return
        active.add(key)
        for dep in by[key]['dependencies']:visit(dep)
        active.remove(key);seen.add(key)
    for key in by:visit(key)
    for r in items:
        if not r.get('source','').startswith('https://') or not r.get('scope'):
            raise DerivationError('Missing source/scope')
    return True

def _last_vowel(s):
    return next((v for v in sorted(VOWELS,key=len,reverse=True) if s.endswith(v)),None)
def _first_vowel(s):
    return next((v for v in sorted(VOWELS,key=len,reverse=True) if s.startswith(v)),None)

def derive(left,right):
    reg=registry()
    if not isinstance(left,str) or not isinstance(right,str):raise DerivationError('String operands required')
    left=unicodedata.normalize('NFC',left);right=unicodedata.normalize('NFC',right)
    if not left or not right or not left.isalpha() or not right.isalpha():raise DerivationError('Nonempty alphabetic operands required')
    a=_last_vowel(left);b=_first_vowel(right)
    if a is None or b is None:raise DerivationError('Unsupported boundary; explicit vowel hiatus required')
    prior=left+' + '+right
    candidates=[]
    # Higher-specificity savarṇa dīrgha applies before iko yaṇ aci.
    if FAMILY.get(a) and FAMILY.get(a)==FAMILY.get(b) and a in LONG:
        candidates.append(('6.1.101',left[:-len(a)]+LONG[a]+right[len(b):],['6.1.72']))
    if a in YAN and b in VOWELS and FAMILY.get(a)!=FAMILY.get(b):
        candidates.append(('6.1.77',left[:-len(a)]+YAN[a]+right,['6.1.72','1.3.10']))
    if not candidates:raise DerivationError('No supported rule applicable; no silent identity fallback')
    if len(candidates)!=1:raise DerivationError('Unresolved rule conflict')
    rid,result,deps=candidates[0]
    rules={r['id']:r for r in reg['rules']}
    if rules[rid]['implementation']!='bounded_executable':raise DerivationError('Unimplemented sūtra')
    trace=[{'index':0,'before':prior,'after':result,'sutra':rid,'dependencies':deps,'scope':rules[rid]['scope'],'status':'bounded_subcase'}]
    payload={'schema':SCHEMA,'input':{'left':left,'right':right},'output':result,'trace':trace,'registry_sha256':sha(reg),'coverage':'single external vowel boundary; not full Paninian derivation'}
    return {'payload':payload,'sha256':sha(payload)}

def verify(cert):
    try:
        if not isinstance(cert,dict) or set(cert)!={'payload','sha256'}:return False
        p=cert['payload']
        if p.get('schema')!=SCHEMA or sha(p)!=cert['sha256']:return False
        return derive(p['input']['left'],p['input']['right'])==cert
    except (KeyError,TypeError,ValueError,AttributeError):return False
