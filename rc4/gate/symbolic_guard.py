"""Fail-closed admissibility for open expression rewrites.

The existing symbolic kernel proves polynomial identities but does not establish
purity or binding properties of arbitrary SCL variables. This policy explicitly
requires trusted evidence of those properties and *still* defers compilation
until source-to-IR evidence is bound; it does not claim general certification.
"""
class EvidenceError(ValueError): pass

def assess(evidence):
    required = {'type_checked','effects','binding_closed','integer_semantics','symbolic_identity','source_ir_bound'}
    if type(evidence) is not dict or set(evidence) != required:
        raise EvidenceError('missing or unknown proof obligations')
    if type(evidence['type_checked']) is not bool or type(evidence['binding_closed']) is not bool or type(evidence['integer_semantics']) is not bool or type(evidence['symbolic_identity']) is not bool or type(evidence['source_ir_bound']) is not bool:
        raise EvidenceError('invalid proof flags')
    if type(evidence['effects']) is not list or any(type(x) is not str for x in evidence['effects']):
        raise EvidenceError('invalid effect declaration')
    if any(not evidence[k] for k in required if k != 'effects') or evidence['effects'] != ['pure','total']:
        raise EvidenceError('rewrite not certified')
    # Flags are claims, not verified proofs; authorization stays disabled.
    return {'obligations_reported': True, 'authorized_for_codegen': False}
