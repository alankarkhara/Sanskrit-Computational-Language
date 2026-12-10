"""Opt-in RC5 morphological transport. Version negotiated out of band (M5.1).
Only use an inflected clause when the receiver derives exactly one identical IR.
Existing S5 and W5.1 remain unchanged. No permission or execution semantics.
"""
from rc5.canonical import encode as explicit, decode as explicit_decode, compile_clause
from rc5.e11 import render
from rc5.extended_canonical import compile_extended
from rc5.canonical import canonical
import json


def decode(wire):
    if type(wire) is not str or len(wire)>200000: raise ValueError('wire limit')
    if wire.startswith('S5|'): return explicit_decode(wire)
    if wire.startswith('X5|'):
        ir=json.loads(wire[3:]); _validate_extended(ir)
        if 'X5|'+canonical(ir)!=wire: raise ValueError('noncanonical fallback')
        return ir
    r=compile_extended(wire) if any(w in ('saha','vinā') or w.endswith(',') for w in wire.split()) else compile_clause(wire)
    if r['status']!='single':
        r=compile_extended(wire)
    if r['status']!='single': raise ValueError('not uniquely reversible')
    return r['candidates'][0]


def _validate_extended(ir):
    # Reconstruct a grammatical witness rather than accepting arbitrary extension fields.
    s=_extended_surface(ir)
    if ir not in compile_extended(s).get('candidates',[]): raise ValueError('invalid extended IR')


def _extended_surface(ir):
    from grammar.clause_roles_rc4 import _MORPHOLOGY
    from rc5.clause import FORMS
    from rc5.advanced import HUMANS
    if set(ir)!= {'schema','base','extension'} or ir['schema']!='scl.extended-clause.rc5/1': raise ValueError('schema')
    b=ir['base']; explicit(b); e=ir['extension']; k=e['kind']
    words=[]
    from rc5.canonical import ROLES
    for role in ROLES:
        if role not in b['roles']: continue
        n=b['roles'][role]
        if k=='modifier' and e['target_role']==role:
            words.append(next(w for w,fs in FORMS.items() if (e['gender'],e['case'],e['number']) in fs))
        words.append(_MORPHOLOGY.generate(n['lemma'],n['vibhakti'],n['vacana']).surface)
    if k=='address': words.insert(0,e['surface']+',')
    elif k in ('companion','excluded_participant'):
        words.extend([HUMANS.generate(e['lemma'],e['case'],e['number']).surface,'saha' if k=='companion' else 'vinā'])
    elif k!='modifier': raise ValueError('extension')
    return ' '.join(words+[b['verb']['surface']])


def encode(ir):
    if ir.get('schema')=='scl.extended-clause.rc5/1':
        _validate_extended(ir); fallback='X5|'+canonical(ir); surface=_extended_surface(ir)
    else:
        fallback=explicit(ir)
        try: surface=render('rc4',ir)
        except ValueError: return fallback
    try:
        if decode(surface)==ir and len(surface.encode())<len(fallback.encode()): return surface
    except ValueError: pass
    return fallback
