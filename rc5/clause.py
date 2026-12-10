"""Bounded clause attachment; no inferred identity or execution."""
from grammar.clause_roles_rc4 import analyze_clause, ClauseRoleError
import unicodedata
from morphology import MorphologyEngine

# Finite adjective paradigms (not general adjective derivation).
# Explicit attested forms for a single adjective, independent of noun lexicon.
FORMS = {'navaḥ':{('puṃliṅga','prathamā','ekavacana')},
         'navam':{('puṃliṅga','dvitīyā','ekavacana'),('napuṃsakaliṅga','prathamā','ekavacana'),('napuṃsakaliṅga','dvitīyā','ekavacana')},
         'navā':{('strīliṅga','prathamā','ekavacana')},
         'nave':{('napuṃsakaliṅga','prathamā','dvivacana'),('napuṃsakaliṅga','dvitīyā','dvivacana'),('puṃliṅga','saptamī','ekavacana'),('napuṃsakaliṅga','saptamī','ekavacana')}}
# Singular vocative forms from explicitly admitted a-stems; no identity binding.
VOC = {'rāma':'rāma','bāla':'bāla','sīte':'sītā'}

def interpret(source):
    words=unicodedata.normalize('NFC',source).split()
    result=dict(source=source,initial=[],surviving=[],excluded=[],rules=[],authorized=False,executed=False)
    try:
        if not words or len(words)>12: raise ClauseRoleError('unsupported token count')
        if "vinā" in words:
            from rc5.advanced import exclusion_clause
            return exclusion_clause(source)
        if "saha" in words:
            return accompaniment(source,words,result)
        voc=[i for i,w in enumerate(words) if w.endswith(',')]
        mods=[i for i,w in enumerate(words) if w in FORMS]
        if len(voc)>1 or len(mods)>1 or (voc and mods): raise ClauseRoleError('one extension per clause')
        if voc and words[voc[0]][:-1] not in VOC: raise ClauseRoleError('unsupported address form')
        removed=set(voc+mods); positions=[i for i in range(len(words)) if i not in removed]
        base=analyze_clause(' '.join(words[i] for i in positions))
        for a in base['analyses']:
            bindings=a['bindings']; candidate={r:b['lemma'] for r,b in bindings.items()}
            if mods:
                for role,b in bindings.items():
                    row=dict(roles=candidate,modifier_target=positions[b['position']],modifier_role=role)
                    result['initial'].append(row)
                    if (b['liṅga'],b['vibhakti'],b['vacana']) in FORMS[words[mods[0]]]: result['surviving'].append(row)
                    else: result['excluded'].append(dict(candidate=row,rule='RC5-G-AGREEMENT'))
            elif voc:
                for attachment in ('address','predicate_argument'):
                    row=dict(roles=candidate,address=VOC[words[voc[0]][:-1]],attachment=attachment)
                    result['initial'].append(row)
                    if attachment=='address': result['surviving'].append(row)
                    else: result['excluded'].append(dict(candidate=row,rule='RC5-G-VOCATIVE'))
            else:
                result['initial'].append(candidate);result['surviving'].append(candidate)
        result['rules']=['RC5-G-AGREEMENT'] if mods else ['RC5-G-VOCATIVE','2.3.47','2.3.48','2.3.49'] if voc else []
        n=len(result['surviving']);result['status']='single' if n==1 else 'ambiguous' if n else 'hold'
    except (ClauseRoleError,ValueError) as e: result.update(status='unsupported',reason=str(e))
    return result


def accompaniment(source, words, result):
    """Only explicit adjacent human instrumental + saha, in a motion/read frame."""
    if words.count('saha')!=1 or words.index('saha')==0:
        raise ClauseRoleError('expected one explicit postposed saha')
    index=words.index('saha'); pos=index-1
    morph=MorphologyEngine({'rāma':'a_m','deva':'a_m','sītā':'ā_f'})
    candidates=[a for a in morph.analyze(words[pos]) if a.vibhakti=='tṛtīyā']
    if not candidates: raise ClauseRoleError('unsupported companion instrumental')
    base=analyze_clause(' '.join(w for i,w in enumerate(words) if i not in (pos,index)))
    if base['finite_verb']['predicate'] not in ('gacchati','paṭhati'):
        raise ClauseRoleError('unsupported accompaniment frame')
    for a in base['analyses']:
        roles={r:b['lemma'] for r,b in a['bindings'].items()}
        for c in candidates:
            for kind in ('companion','instrument'):
                row=dict(roles=roles,attachment=kind,companion=c.lemma,number=c.vacana)
                result['initial'].append(row)
                if kind=='companion': result['surviving'].append(row)
                else: result['excluded'].append(dict(candidate=row,rule='2.3.19/RC5-G-SAHA'))
    result.update(rules=['2.3.19','RC5-G-SAHA'],status='single' if len(result['surviving'])==1 else 'ambiguous')
    return result
