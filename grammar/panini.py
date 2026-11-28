"""Bounded Paninian semantic registry and checkable grammatical derivations.
Sutras are semantic definitions ONLY; table-driven morphology is not claimed Paninian.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from hashlib import sha256
import json
from morphology import MorphologyEngine
from morphology.engine import nfc
from grammar.context import ContextEngine, FRAMES, ContextError

SOURCE = 'https://www.gretil.uni-goettingen.de/gretil/corpustei/transformations/html/sa_pANini-aSTAdhyAyI.htm'
# These labels give definitions, not automatic universal vibhakti-to-role derivations.
SUTRAS = {
 '1.4.24': ('dhruvam apāye apādānam','apādāna'),
 '1.4.32': ('karmaṇā yam abhipraiti sa sampradānam','sampradāna'),
 '1.4.42': ('sādhakatamaṃ karaṇam','karaṇa'),
 '1.4.45': ("ādhāro ’dhikaraṇam",'adhikaraṇa'),
 '1.4.49': ('kartur īpsitatamaṃ karma','karma'),
 '1.4.54': ('svatantraḥ kartā','kartā'),
}
REGISTRY = {f'AST-{k}': {'sutra':k,'iast':v[0],'defines':v[1],
    'source':SOURCE,'status':'attested_reference','kind':'semantic_definition',
    'automatic_applicability':False} for k,v in SUTRAS.items()}
REGISTRY.update({
 'CTX-FRAME-01':{'status':'local_policy','kind':'predicate_frame','depends_on':[], 'source':'SCL beta'},
 'CTX-LICENSE-01':{'status':'local_policy','kind':'case_license','depends_on':['CTX-FRAME-01'], 'source':'SCL beta'},
 'CTX-AMBIG-01':{'status':'local_policy','kind':'preserve_ambiguity','depends_on':['CTX-LICENSE-01'], 'source':'SCL beta'},
 'CTX-EXCEPTION-01':{'status':'local_policy','kind':'explicit_exception','depends_on':['CTX-LICENSE-01'], 'source':'SCL stable candidate'},
})
# Exception applies only to the new sentence analyzer. Does not modify beta ContextEngine.
# Example: for 'gacchati' a goal in the accusative can be analysed as karma,
# but beta's original frame lacks this construction. We explicitly model its scope.
EXCEPTIONS = {('gacchati','karma','dvitīyā'): 'CTX-EXCEPTION-01'}
class GrammarIntegrityError(ValueError): pass

def validate_registry(registry=REGISTRY):
    visited=set();active=set()
    def visit(rule):
        if rule not in registry:raise GrammarIntegrityError(f'Missing rule dependency: {rule}')
        if rule in active:raise GrammarIntegrityError('Rule dependency cycle')
        if rule in visited:return
        active.add(rule)
        for dep in registry[rule].get('depends_on',[]):visit(dep)
        active.remove(rule);visited.add(rule)
    for r in registry:visit(r)
    if len({v['defines'] for v in registry.values() if v.get('status')=='attested_reference'})!=6:
        raise GrammarIntegrityError('Expected unique kāraka definitions')
    return True

def canonical(data):return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(data):return sha256(canonical(data).encode()).hexdigest()

def analyse_sentence(tokens,predicate,roles=None):
    """Whitespace-tokenized finite nominal sentences; verb is supplied separately.
    Ambiguity is retained and token assignments are never guessed.
    """
    validate_registry()
    pred=nfc(predicate)
    if pred not in FRAMES:raise ContextError(f'Unknown predicate: {pred}')
    if not isinstance(tokens,(list,tuple)) or not tokens:raise GrammarIntegrityError('Nonempty token sequence required')
    if roles is not None and (not isinstance(roles,(list,tuple)) or len(roles)!=len(tokens)):
        raise GrammarIntegrityError('Role hints must align with tokens')
    morph=MorphologyEngine(); ctx=ContextEngine(morph)
    results=[]
    for i,surface in enumerate(tokens):
        surface=nfc(surface);hint=roles[i] if roles is not None else None
        if hint is not None:hint=nfc(hint)
        if hint is not None and hint not in set(FRAMES[pred])|{'karma'}:
            raise GrammarIntegrityError(f'Unsupported requested role: {hint}')
        candidates=[]
        for analysis in morph.analyze(surface):
            for role,cases in FRAMES[pred].items():
                if (hint is None or hint==role) and analysis.vibhakti in cases:
                    candidates.append(_entry(analysis,pred,role,['CTX-FRAME-01','CTX-LICENSE-01','CTX-AMBIG-01']))
            for (p,r,c),rid in EXCEPTIONS.items():
                if p==pred and c==analysis.vibhakti and (hint is None or hint==r):
                    candidates.append(_entry(analysis,pred,r,['CTX-FRAME-01','CTX-LICENSE-01',rid,'CTX-AMBIG-01']))
        candidates.sort(key=lambda x:(x['vibhakti'],x['vacana'],x['karaka'],x['lemma']))
        results.append({'index':i,'surface':surface,'candidates':candidates})
    payload={'schema':'scl.grammar.certificate/1','predicate':pred,'tokens':results,
        'status':'ambiguous' if any(len(x['candidates'])>1 for x in results) else ('incomplete' if any(not x['candidates'] for x in results) else 'single-per-token'),
        'scope':'finite independent-token licensing; not a full syntactic parse'}
    return {'payload':payload,'sha256':digest(payload)}

def _entry(a,pred,role,extra):
    rid='AST-'+next(k for k,v in SUTRAS.items() if v[1]==role)
    return {'lemma':a.lemma,'vibhakti':a.vibhakti,'vacana':a.vacana,
      'karaka':role,'predicate':pred,'rules':[d['rule_id'] for d in a.derivation]+extra+[rid],
      'sutra_status':'definition-only','morphology_status':'local_table'}

def verify_certificate(certificate):
    if not isinstance(certificate,dict) or 'payload' not in certificate:return False
    p=certificate['payload']
    if digest(p)!=certificate.get('sha256'):return False
    try:
        recalculated=analyse_sentence([t['surface'] for t in p['tokens']],p['predicate'])
    except (ValueError,KeyError,TypeError):return False
    # Certificates with role hints use only complete candidates to avoid unsound narrowing.
    return recalculated==certificate

def audit_precedence(proposals):
    """Local-policy precedence: explicit exceptions > general, equal-rank contradictions rejected.
    This does NOT model all Pāṇinian vipratiṣedha/asiddhatva principles.
    """
    if not proposals:raise GrammarIntegrityError('No proposals')
    for p in proposals:
        if p['rule'] not in REGISTRY:raise GrammarIntegrityError('Unknown rule')
    ranked=sorted(proposals,key=lambda p:(-int(p.get('specificity',0)),p['rule']))
    best=[p for p in ranked if int(p.get('specificity',0))==int(ranked[0].get('specificity',0))]
    if len({canonical(p['result']) for p in best})>1:raise GrammarIntegrityError('Unresolved equal-specificity conflict')
    return best[0]
