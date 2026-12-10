"""Canonical IR for a bounded set of single grammatical extensions.
Retains all base predicate and nominal features, plus the extension's own features.
No compound, mixed-extension, or unrestricted Sanskrit claim.
"""
import unicodedata,json
from rc5.canonical import compile_clause,canonical
from rc5.clause import FORMS,VOC
from rc5.advanced import HUMANS


def compile_extended(source):
    out=dict(source=source,status='unsupported',candidates=[],authorized=False,executed=False)
    if type(source) is not str:return out
    words=unicodedata.normalize('NFC',source).split()
    if not 1<=len(words)<=12:return out
    mods=[i for i,w in enumerate(words) if w in FORMS]
    voc=[i for i,w in enumerate(words) if w.endswith(',')]
    particles=[i for i,w in enumerate(words) if w in ('saha','vinā')]
    if len(mods)+len(voc)+len(particles)!=1:return out
    extensions=[]
    if mods:
        i=mods[0]; removed={i}
    elif voc:
        i=voc[0]; removed={i}; lemma=VOC.get(words[i][:-1])
        if lemma is None:return out
        extensions=[dict(kind='address',lemma=lemma,number='ekavacana',surface=words[i][:-1])]
    else:
        i=particles[0]
        if i==0:return out
        removed={i-1,i}; particle=words[i]; cases={'tṛtīyā'} if particle=='saha' else {'dvitīyā','tṛtīyā','pañcamī'}
        for r in HUMANS.analyze(words[i-1]):
            if r.vibhakti in cases:extensions.append(dict(kind='companion' if particle=='saha' else 'excluded_participant',lemma=r.lemma,case=r.vibhakti,number=r.vacana))
        if not extensions:return out
    base=compile_clause(' '.join(w for j,w in enumerate(words) if j not in removed))
    if base['status']=='unsupported':return out
    candidates=[]
    for ir in base['candidates']:
        if particles and ir['verb']['predicate'] not in ('gacchati','paṭhati'):continue
        ext=extensions
        if mods:
            ext=[]
            for role,b in ir['roles'].items():
                if (b['liṅga'],b['vibhakti'],b['vacana']) in FORMS[words[i]]:
                    ext.append(dict(kind='modifier',lemma='nava',target_role=role,gender=b['liṅga'],case=b['vibhakti'],number=b['vacana']))
        for e in ext:candidates.append(dict(schema='scl.extended-clause.rc5/1',base=ir,extension=e))
    out['candidates']=[json.loads(x) for x in sorted({canonical(c) for c in candidates})]
    n=len(out['candidates']);out['status']='single' if n==1 else 'ambiguous' if n else 'hold'
    return out
