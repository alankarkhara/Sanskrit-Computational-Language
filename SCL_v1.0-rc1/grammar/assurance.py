"""Conservative SCL grammatical rule audit and source-bound certificate replay.
This audits a finite declarative policy. It does not prove general Paninian priority.
"""
from __future__ import annotations
import hashlib
from itertools import combinations
from grammar.panini import canonical, digest, analyse_sentence, verify_certificate, REGISTRY, GrammarIntegrityError

class RuleConflictError(GrammarIntegrityError): pass

def validate_policies(policies):
    """Each rule has id, predicate, role, case, priority, decision and dependency IDs.
    At the same maximal priority for one context, differing decisions are forbidden.
    Lower ranked policies are explicitly shadowed, not silently conflated.
    """
    rules={}
    for p in policies:
        if not isinstance(p,dict) or not all(k in p for k in ('id','predicate','role','case','priority','decision')):
            raise RuleConflictError('Malformed grammatical policy')
        rid=p['id']
        if not isinstance(rid,str) or not rid or rid in rules: raise RuleConflictError('Duplicate/invalid rule id')
        if type(p['priority']) is not int: raise RuleConflictError('Priority must be an integer')
        if type(p['decision']) is not bool: raise RuleConflictError('Decision must be a Boolean')
        rules[rid]=p
    active=set(); seen=set()
    def visit(rid):
        if rid not in rules: raise RuleConflictError('Missing dependency: '+rid)
        if rid in active: raise RuleConflictError('Dependency cycle')
        if rid in seen: return
        active.add(rid)
        for dep in rules[rid].get('depends_on',[]): visit(dep)
        active.remove(rid);seen.add(rid)
    for rid in rules: visit(rid)
    contexts={}
    for p in policies:
        key=(p['predicate'],p['role'],p['case'])
        contexts.setdefault(key,[]).append(p)
    conflicts=[]; shadows=[]
    for key, group in sorted(contexts.items()):
        high=max(x['priority'] for x in group)
        winners=[x for x in group if x['priority']==high]
        if len({x['decision'] for x in winners})>1:
            conflicts.append({'context':key,'rules':sorted(x['id'] for x in winners)})
        for p in group:
            if p['priority']<high: shadows.append({'context':key,'shadowed':p['id'],'by':sorted(x['id'] for x in winners)})
    if conflicts: raise RuleConflictError('Equal-priority contradiction: '+canonical(conflicts))
    return {'schema':'scl.grammar.rule-audit/1','rules':len(rules),'contexts':len(contexts),
            'shadowed':shadows,'status':'finite-policy-conflict-free',
            'scope':'exact predicate/role/case keys; not complete Ashtadhyayi precedence'}

def grammar_bundle(source,ir,requests=()):
    """Bind source, emitted IR and explicit grammar requests; replay all components.
    Claims integrity/reproducibility, not a proof of linguistic correctness.
    """
    items=[]
    for r in requests:
        if not isinstance(r,dict) or set(r)!={'predicate','tokens'}: raise GrammarIntegrityError('Bad grammar request')
        items.append({'request':r,'certificate':analyse_sentence(r['tokens'],r['predicate'])})
    payload={'schema':'scl.compiler.grammar-chain/1',
             'source_sha256':hashlib.sha256(source.encode('utf-8')).hexdigest(),
             'ir_sha256':digest(ir),'grammar':items,
             'rule_registry_sha256':digest(REGISTRY),
             'assurance':'recompilation and deterministic replay, no independent linguistic review'}
    return {'payload':payload,'sha256':digest(payload)}

def verify_bundle(source,bundle,compile_fn):
    try:
        payload=bundle['payload']
        if payload['schema']!='scl.compiler.grammar-chain/1' or digest(payload)!=bundle['sha256']:return False
        if hashlib.sha256(source.encode('utf-8')).hexdigest()!=payload['source_sha256']:return False
        if digest(REGISTRY)!=payload['rule_registry_sha256']:return False
        ir=compile_fn(source)
        if digest(ir)!=payload['ir_sha256']:return False
        for item in payload['grammar']:
            request=item['request']
            if set(request)!={'predicate','tokens'}:return False
            if item['certificate']!=analyse_sentence(request['tokens'],request['predicate']):return False
            if not verify_certificate(item['certificate']):return False
        return True
    except (KeyError,ValueError,TypeError,AttributeError): return False
