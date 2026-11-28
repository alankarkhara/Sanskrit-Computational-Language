"""Source-attributed, bounded Aṣṭādhyāyī interactions, with explicit audit status.

No downloaded Universal Dependencies sentences are bundled: retrieval was unavailable.
"""
from __future__ import annotations
import json, hashlib, unicodedata
from pathlib import Path
from grammar.derivation import derive, DerivationError, FAMILY, YAN, LONG, VOWELS, _last_vowel, _first_vowel

SOURCE_SANDHI = 'https://www.learnsanskrit.org/panini/vowel/'
SOURCE_UD = 'https://github.com/UniversalDependencies/UD_Sanskrit-UFAL'
FIXTURES = [
 {'left':'dadhi','right':'atra','expected':'dadhyatra','rule':'6.1.77','source':SOURCE_SANDHI,'review':'published pedagogical example; no independent reviewer sign-off'},
 {'left':'dadhi','right':'indraḥ','expected':'dadhīndraḥ','rule':'6.1.101','source':SOURCE_SANDHI,'review':'published pedagogical example; no independent reviewer sign-off'},
 {'left':'madhu','right':'atra','expected':'madhvatra','rule':'6.1.77','source':'https://brijs.github.io/ashtadhyayi-explorer/sutra/6.1.77/','review':'published example; no independent reviewer sign-off'},
]

def competing_rules(left,right):
    """Counterfactual overlap, not an alternate licensed classical derivation."""
    a=_last_vowel(left);b=_first_vowel(right)
    if not a or not b:return []
    options=[]
    if a in YAN:
        options.append({'sutra':'6.1.77','raw_candidate':left[:-len(a)]+YAN[a]+right,'eligible_after_exception':FAMILY.get(a)!=FAMILY.get(b)})
    if a in LONG and FAMILY.get(a) and FAMILY.get(a)==FAMILY.get(b):
        options.append({'sutra':'6.1.101','raw_candidate':left[:-len(a)]+LONG[a]+right[len(b):],'eligible_after_exception':True})
    return options

def run_audit():
    rows=[]
    for fixture in FIXTURES:
        cert=derive(fixture['left'],fixture['right'])
        p=cert['payload']; options=competing_rules(fixture['left'],fixture['right'])
        rows.append({'input':fixture['left']+' + '+fixture['right'], 'expected':fixture['expected'],
                     'actual':p['output'],'actual_rule':p['trace'][0]['sutra'],
                     'source':fixture['source'], 'review':fixture['review'],
                     'counterfactual_candidates':options,
                     'correct':p['output']==fixture['expected'] and p['trace'][0]['sutra']==fixture['rule']})
    return {'schema':'scl.external_audit/1','fixtures':rows,'passed':sum(x['correct'] for x in rows),
            'total':len(rows),'externally_annotated_sentence_corpus':{'status':'NOT_EVALUATED','source':SOURCE_UD,
            'reason':'No UD CoNLL-U file fetched into this offline runtime; no fabricated corpus scores'},
            'limits':'Published sandhi examples are source-attributed but do not constitute scholarly review of complete derivation chains.'}

if __name__=='__main__':
    print(json.dumps(run_audit(),ensure_ascii=False,indent=2))
