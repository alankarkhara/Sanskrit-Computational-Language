"""Bounded clause semantic IR and compact review-only transport. Not execution authority."""
import json
import hashlib
import re
from grammar.clause_roles_rc4 import analyze_clause, ClauseRoleError, _FRAMES, _VERBS

SCHEMA = 'scl.clause.rc5/1'
# Shared versioned codebook. JSON comparator receives the same codebook.
ROLES = ('kartā','karma','karaṇa','sampradāna','apādāna','adhikaraṇa')
GENDERS = ('puṃliṅga','strīliṅga','napuṃsakaliṅga')
NUMBERS = ('ekavacana','dvivacana','bahuvacana')
CASES = ('prathamā','dvitīyā','tṛtīyā','caturthī','pañcamī','ṣaṣṭhī','saptamī')

def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)

def compile_clause(source):
    try: base = analyze_clause(source)
    except (ClauseRoleError, ValueError, TypeError) as e:
        return dict(status='unsupported',reason=str(e),source=source,authorized=False,executed=False)
    verb = {k:v for k,v in base['finite_verb'].items() if k not in ('position','form_status')}
    meanings = []
    for analysis in base['analyses']:
        roles = {role:{k:b[k] for k in ('lemma','liṅga','vacana','vibhakti','sense')} for role,b in analysis['bindings'].items()}
        meanings.append(dict(schema=SCHEMA,verb=verb,roles=roles))
    candidates = [json.loads(v) for v in sorted({canonical(m) for m in meanings})]
    return dict(status='single' if len(candidates)==1 else 'ambiguous',candidates=candidates,source=source,trace=base,authorized=False,executed=False)

def encode(ir):
    """Compact native clause notation; only admitted exact IR, never silent field omission."""
    if type(ir) is not dict or set(ir)!= {'schema','verb','roles'} or ir['schema']!=SCHEMA: raise ValueError('unsupported IR')
    v=ir['verb']; roles=ir['roles']; surface=v['surface']
    if surface not in _VERBS or not roles or set(roles)-set(ROLES): raise ValueError('unsupported predicate or roles')
    parts=['S5',surface]
    for role in ROLES:
        if role not in roles: continue
        b=roles[role]; lemma=b['lemma']
        if not re.fullmatch(r'[^\s|:]+',lemma): raise ValueError('unsupported lemma')
        parts.append(f'{ROLES.index(role)}:{lemma}:{GENDERS.index(b["liṅga"])}{NUMBERS.index(b["vacana"])}{CASES.index(b["vibhakti"])}')
    wire='|'.join(parts)
    if canonical(decode(wire))!=canonical(ir): raise ValueError('nonrepresentable fields or invalid IR')
    return wire

def decode(wire):
    if type(wire) is not str or len(wire)>4096: raise ValueError('invalid wire')
    parts=wire.split('|')
    if len(parts)<3 or parts[0]!='S5' or parts[1] not in _VERBS: raise ValueError('unsupported wire')
    surface=parts[1]; predicate,root,number=_VERBS[surface]
    verb=dict(surface=surface,predicate=predicate,dhātu=root,puruṣa='prathama',vacana=number,lakāra='laṭ',pada='parasmaipada')
    if predicate=='ānayati': verb['upasarga']='ā'
    roles={}; prior=-1; frame={r:(c,required) for r,c,required in _FRAMES[predicate]}
    for part in parts[2:]:
        m=re.fullmatch(r'([0-5]):([^\s|:]+):([0-2])([0-2])([0-6])',part)
        if not m: raise ValueError('invalid role')
        idx,lemma,g,n,c=m.groups(); idx=int(idx); role=ROLES[idx]
        if idx<=prior or role not in frame or CASES[int(c)]!=frame[role][0]: raise ValueError('role order or licensing')
        prior=idx
        roles[role]=dict(lemma=lemma,liṅga=GENDERS[int(g)],vacana=NUMBERS[int(n)],vibhakti=CASES[int(c)],sense='motion-goal' if predicate=='gacchati' and role=='karma' else role)
    if any(required and role not in roles for role,(_,required) in frame.items()) or roles['kartā']['vacana']!=number: raise ValueError('missing or disagreeing role')
    # Check noun lemma/features against the same finite morphology lexicon.
    from grammar.clause_roles_rc4 import _MORPHOLOGY, NOUNS
    for b in roles.values():
        if b['lemma'] not in NOUNS: raise ValueError('unknown lemma')
        # Gender follows the admitted noun class; no arbitrary type assertion.
        expected={'a_m':'puṃliṅga','a_n':'napuṃsakaliṅga','ā_f':'strīliṅga'}.get(NOUNS[b['lemma']])
        if expected!=b['liṅga']: raise ValueError('unsupported noun class or gender')
    return dict(schema=SCHEMA,verb=verb,roles=roles)

def proof(source, ir):
    """Replayable source-to-candidate binding, not a signature or authorization."""
    result=compile_clause(source)
    if ir not in result.get('candidates',[]): raise ValueError('not a surviving candidate')
    return dict(source=source,wire=encode(ir),digest=hashlib.sha256(canonical(ir).encode()).hexdigest(),candidate_count=len(result['candidates']),authorized=False,executed=False)

def verify(record, expected_source):
    try: return record==proof(expected_source,decode(record['wire']))
    except (ValueError,TypeError,KeyError,IndexError): return False

def compile_workflow(source, *, operations=None):
    """Preserve exact native paragraph semantics, including all surviving alternatives.
    Does not equate reordered steps or distinct task/object identifiers.
    """
    from core080.english_prose_rc4 import translate
    from core080.paragraph_rc4 import parse_paragraph
    r=translate(source,operations=operations)
    candidates={}
    for c in r['candidates'].values():
        ir=parse_paragraph(c['native'])
        if canonical(ir)!=canonical(c['paragraph']): raise ValueError('native paragraph mismatch')
        candidates[canonical(ir)]={'ir':ir,'wire':c['native']}
    return dict(source=source,status=r['state'],candidates=[candidates[k] for k in sorted(candidates)],trace=r,authorized=False,executed=False)

def compact_json(ir):
    """Equivalent positional JSON using the exact native codebook, not a weakened baseline."""
    parts=encode(ir).split('|'); rows=[]
    for part in parts[2:]:
        i,lemma,features=part.split(':'); rows.append([int(i),lemma,features])
    return canonical([parts[0],parts[1],*rows])

def decode_compact_json(wire):
    data=json.loads(wire)
    if type(data) is not list or len(data)<3 or data[0]!='S5' or type(data[1]) is not str: raise ValueError('invalid JSON profile')
    parts=data[:2]
    for row in data[2:]:
        if type(row) is not list or len(row)!=3 or type(row[0]) is not int or any(type(x) is not str for x in row[1:]): raise ValueError('invalid JSON role')
        parts.append(':'.join(map(str,row)))
    ir=decode('|'.join(parts))
    if compact_json(ir)!=canonical(data): raise ValueError('noncanonical JSON profile')
    return ir
