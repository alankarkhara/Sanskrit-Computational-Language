"""Additive generated nominal morphology and interacting clause extensions.
Bounded RC5 G5.1 profile. Uses the admitted inherited paradigms and predicate
frames. All admissible feature/attachment candidates survive. No effects.
"""
import itertools
import json
import unicodedata
from collections import defaultdict
from morphology import MorphologyEngine
from morphology.engine import CASES, NUMBERS
from grammar.clause_roles_rc4 import NOUNS
from rc5.advanced import HUMANS
from rc5.canonical import canonical, compile_clause

SCHEMA = 'scl.generated-clause.rc5/1'
PROFILE = 'G5.1'
# bāla was explicitly admitted in the old vocative adapter; do not expand the
# base predicate lexicon or alter any inherited table.
ADDRESS = MorphologyEngine({**NOUNS, 'bāla':'a_m'})
# The adjective nava/navā has a finite, regular three-gender profile. Generating
# the paradigm is not a claim to implement unrestricted adjective derivation.
ADJECTIVE_FORMS = defaultdict(set)
for lemma, paradigm in [('nava','a_m'),('nava','a_n'),('navā','ā_f')]:
    engine = MorphologyEngine({lemma:paradigm})
    for case, number in itertools.product(CASES, NUMBERS):
        a = engine.generate(lemma,case,number)
        ADJECTIVE_FORMS[a.surface].add((a.liṅga,a.vibhakti,a.vacana))

MAX_CANDIDATES = 256


def features(a):
    return dict(lemma=a.lemma,gender=a.liṅga,case=a.vibhakti,number=a.vacana)


def compile_generated(source):
    """Admit at most one comma-marked nominal address, one adjacent postposed
    saha/vinā phrase and one nava adjective. Base frames remain RC4 active
    present. Within this SCL segmentation profile, a free adjective may
    attach to any feature-compatible nominal head, including an extension.
    Punctuation is an explicit SCL marker, not a claim about all Sanskrit.
    """
    out = dict(schema=SCHEMA,profile=PROFILE,source=source,status='unsupported',
               candidates=[],authorized=False,executed=False,
               rules=['RC5-G-GENERATED-NOMINAL','RC5-G-MIXED-AGREEMENT'])
    def fail(reason, status='unsupported'):
        out.update(reason=reason,status=status,candidates=[])
        return out
    if type(source) is not str or len(source)>512:
        return fail('expected bounded clause text')
    words = unicodedata.normalize('NFC',source).split()
    if not 1<=len(words)<=12:
        return fail('unsupported token count')
    out['source']=' '.join(words)
    if any(',' in w[:-1] or (w.endswith(',') and len(w)==1) for w in words):
        return fail('unsupported punctuation')
    voc = [i for i,w in enumerate(words) if w.endswith(',')]
    particles = [i for i,w in enumerate(words) if w in ('saha','vinā')]
    if len(voc)>1 or len(particles)>1:
        return fail('one address and one participant phrase at most')
    removed=set(); addresses=[None]; participants=[None]
    if voc:
        i=voc[0]; removed.add(i)
        addresses=[features(a) for a in ADDRESS.analyze(words[i][:-1]) if a.vibhakti=='sambodhana']
        if not addresses:return fail('unsupported generated address form')
        out['rules']+=['RC5-G-VOCATIVE','2.3.47','2.3.48','2.3.49']
    if particles:
        i=particles[0]; particle=words[i]
        if i==0 or i-1 in removed:return fail('missing adjacent participant')
        if words[i-1] in ADJECTIVE_FORMS:return fail('participant head cannot be an adjective in this profile')
        removed.update((i-1,i))
        cases={'tṛtīyā'} if particle=='saha' else {'dvitīyā','tṛtīyā','pañcamī'}
        participants=[dict(kind='companion' if particle=='saha' else 'excluded_participant',**features(a))
                      for a in HUMANS.analyze(words[i-1]) if a.vibhakti in cases]
        if not participants:return fail('unsupported participant form')
        out['rules']+=['2.3.19','RC5-G-SAHA'] if particle=='saha' else ['2.3.32','RC5-G-VINA']
    mods=[i for i,w in enumerate(words) if i not in removed and w in ADJECTIVE_FORMS]
    if len(mods)>1:return fail('one free adjective at most')
    if mods:
        i=mods[0]
        # Never silently choose adjective over a lexical noun if a future
        # vocabulary introduces a homograph.
        if ADDRESS.analyze(words[i]):return fail('noun/adjective segmentation unresolved','hold')
        removed.add(i)
    base=compile_clause(' '.join(w for i,w in enumerate(words) if i not in removed))
    if base['status']=='unsupported':return fail(base.get('reason','unsupported base clause'))
    candidates=[]
    for ir,a,p in itertools.product(base['candidates'],addresses,participants):
        if p and ir['verb']['predicate'] not in ('gacchati','paṭhati'):continue
        heads={f'role:{r}':dict(lemma=b['lemma'],gender=b['liṅga'],case=b['vibhakti'],number=b['vacana'])
               for r,b in ir['roles'].items()}
        if a:heads['address']=a
        if p:heads['participant']=p
        modifiers=[None] if not mods else [dict(lemma='nava',target=target,gender=h['gender'],case=h['case'],number=h['number'])
            for target,h in heads.items() if (h['gender'],h['case'],h['number']) in ADJECTIVE_FORMS[words[mods[0]]]]
        for m in modifiers:
            candidates.append(dict(schema=SCHEMA,base=ir,address=a,participant=p,modifier=m))
            if len(candidates)>MAX_CANDIDATES:return fail('candidate complexity limit','hold')
    if not candidates:
        return fail('no compatible complete candidate','hold')
    out['candidates']=[json.loads(s) for s in sorted({canonical(c) for c in candidates})]
    out['status']='single' if len(out['candidates'])==1 else 'ambiguous'
    return out


def pack_report(source):
    """Source-replay profile, not a selected-candidate codec. All readings
    reconstruct; ambiguous source never represents one confirmed candidate.
    A JSON recipe with the same source and grammar is an equivalent control.
    """
    report=compile_generated(source)
    if report['status']=='unsupported':raise ValueError('unsupported source')
    return PROFILE+'|'+canonical(report['source']),report


def unpack_report(wire):
    if type(wire) is not str or len(wire)>4096 or not wire.startswith(PROFILE+'|'):
        raise ValueError('generated report wire')
    source=json.loads(wire[len(PROFILE)+1:])
    new,report=pack_report(source)
    if new!=wire:raise ValueError('noncanonical generated report wire')
    return report
