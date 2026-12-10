"""Genitive role contrasts in selected source-attested kṛt phrases."""
from __future__ import annotations

_SOURCE="https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.3.65.htm"
_PROFILES={
    "śāyikā":("recline","agent_genitive",{"bhavataḥ":"bhavat"}),
    "āsikā":("sit","agent_genitive",{"bhavataḥ":"bhavat"}),
    "sraṣṭā":("create","object_genitive",{"apām":"ap","apāṃ":"ap"}),
    "bhettā":("split","object_genitive",{"purām":"pur","purāṃ":"pur"}),
    "bhartā":("carry","object_genitive",{"vajrasya":"vajra"}),
}
_CONTROL={
    frozenset(("śastreṇa","bhettā")):("instrumental_not_genitive","śastreṇa","śastra","bhettā","tṛtīyā"),
    frozenset(("rāmasya","pustakam")):("nominal_relation_not_krt","rāmasya","rāma","pustakam","ṣaṣṭhī"),
    frozenset(("rāmasya","pustakaṃ")):("nominal_relation_not_krt","rāmasya","rāma","pustakaṃ","ṣaṣṭhī"),
}


def analyze_krt_genitive(spans, words):
    """None for unrelated input; unsupported nominalizations are not guessed."""
    control=_CONTROL.get(frozenset(words)) if len(words)==2 else None
    if control:
        kind,modifier,lemma,head,case=control
        return dict(construction="krt_genitive_control",readings=[dict(
            relation=dict(kind=kind),head_span=spans[words.index(head)],
            dependent=dict(lemma=lemma,case=case,span=spans[words.index(modifier)]),
            rule_witnesses=[])])
    heads=[i for i,w in enumerate(words) if w in _PROFILES]
    if not heads:
        return None
    if len(heads)!=1 or len(words)!=2:
        raise ValueError("expected one licensed nominalization and one explicit dependent")
    hi=heads[0]
    di=1-hi
    head=words[hi]
    action,role,lexicon=_PROFILES[head]
    dependent=words[di]
    if dependent not in lexicon:
        raise ValueError("genitive role unresolved outside the licensed lexical combination")
    entry=dict(lemma=lexicon[dependent],case="ṣaṣṭhī",span=spans[di])
    if dependent=="bhavataḥ":
        entry["lexical_case_candidates"]=["pañcamī","ṣaṣṭhī"]
    return dict(construction="krt_genitive_role",readings=[dict(
        relation=dict(kind=role,nominalized_action=action,event_truth="not_established"),
        bindings={role:entry},head_span=spans[hi],
        rule_witnesses=[dict(sutra="2.3.65",source=_SOURCE,
                             local_application="role is licensed by the specific nominalized predicate and dependent")])])
