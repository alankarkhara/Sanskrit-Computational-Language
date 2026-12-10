"""Review-only contrasts for four source-linked, closed Sanskrit frames."""
from __future__ import annotations

_SOURCE="https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/"
_ENABLED=dict.fromkeys(("2.3.66","2.3.19","1.4.27","2.3.42"),True)


def _need(ok, message):
    if not ok:
        raise ValueError(message)


def _source(rule):
    return _SOURCE+rule.split(".")[0]+"/"+rule+".htm"


def _evidence(rule, note):
    return dict(sutra=rule,source=_source(rule),local_application=note)


def _entry(lemma,case,span,**extra):
    return dict(lemma=lemma,case=case,span=span,**extra)


def _match(words, choices, reason, *, optional=False):
    indexes=[i for i,w in enumerate(words) if w in choices]
    _need(len(indexes)==1 or (optional and not indexes),reason)
    return indexes[0] if indexes else None


# These heads and dependents are supplied cells of the named source examples.
_NOMINALIZED = {
    "bhojanam":("eat","odanasya","odana","devadattena","devadatta",("rocate","me")),
    "pānam":("drink","payasaḥ","payas","yajñadattena","yajñadatta",("sādhu","khalu")),
}
_HEAD_SURFACES={**_NOMINALIZED, **{s[:-1]+"ṃ":p for s,p in _NOMINALIZED.items()}}
_SPLIT_EVENTS = ("odanasya","pākaḥ","brāhmaṇānāṃ","ca","prādurbhāvaḥ")


def _genitive(spans,words):
    if tuple(words)==_SPLIT_EVENTS:
        return _report("separate_nominalized_events",dict(kind="separate_nominalized_events_in_text",
            events=[dict(action="cook",head_span=spans[1],
                         participant=_entry("odana","ṣaṣṭhī",spans[0],role="object")),
                    dict(action="appear",head_span=spans[4],
                         participant=_entry("brāhmaṇa","ṣaṣṭhī",spans[2],role="agent"))],
            rule_2_3_66_applied=False),{},[],control_source=_source("2.3.66"))
    hi=_match(words,_HEAD_SURFACES,"expected one licensed nominalization")
    action,object_word,obj,agent_word,agent,matrix=_HEAD_SURFACES[words[hi]]
    has_matrix=tuple(words[:len(matrix)])==matrix
    follows=words[len(matrix):] if has_matrix else words
    _need(len(follows)==3 and set(follows)=={words[hi],object_word,agent_word},
          "expected the licensed agent and object of the same nominalization")
    slots={
        "nominalized_agent":_entry(agent,"tṛtīyā",spans[words.index(agent_word)],attached_to="nominalized_event"),
        "nominalized_object":_entry(obj,"ṣaṣṭhī",spans[words.index(object_word)],attached_to="nominalized_event"),
    }
    if has_matrix and matrix==("rocate","me"):
        slots["matrix_experiencer"]=_entry("asmad","caturthī",spans[1],attached_to="matrix_evaluation",
                                           identity="unresolved_speaker",
                                           lexical_case_candidates=["caturthī","ṣaṣṭhī"])
    extra={}
    if has_matrix:
        extra["matrix_spans"]=spans[:len(matrix)]
    if "matrix_experiencer" in slots:
        extra["missing_roles"]=["matrix_experiencer_identity"]
        extra["questions"]=[dict(role="matrix_experiencer_identity",question="Who is speaking in me?")]
    return _report("nominalized_agent_object_split",
        dict(kind="agent_and_object_of_one_nominalized_event",action=action,same_nominalized_event=True,
             event_truth="not_established"),slots,
        [_evidence("2.3.66","genitive object distinguished from instrumental agent of the same head")],
        head_span=spans[hi],**extra)


_ARRIVAL={"āgataḥ":"m","āgatā":"f","sahāgataḥ":"m","sahāgatā":"f"}
_JOINED={"sahāgataḥ","sahāgatā"}
_COMITATIVE={"saha","sārdham"}
_ARRIVERS={"pitā":("pitṛ","m"),"rāmaḥ":("rāma","m"),"sītā":("sītā","f")}
_COMPANIONS={"putreṇa":"putra","rāmeṇa":"rāma","sītayā":"sītā","bālena":"bāla"}


def _company(spans,words):
    vi=_match(words,_ARRIVAL,"expected one supported arrival")
    ai=_match(words,_ARRIVERS,"expected one overt principal arriver")
    ci=_match(words,_COMPANIONS,"expected one licensed accompanying person")
    lemma,gender=_ARRIVERS[words[ai]]
    _need(gender==_ARRIVAL[words[vi]],"principal arriver and arrival predicate do not agree")
    if words[vi] in _JOINED:
        _need(len(words)==3 and ci+1==vi,"joined saha + arrival requires the companion directly before it")
        mi=vi
        normalized=["saha","āgataḥ" if gender=="m" else "āgatā"]
    else:
        mi=_match(words,_COMITATIVE,"expected an explicit companion marker")
        _need(len(words)==4 and ci+1==mi,"companion marker must directly follow its noun in this fragment")
        normalized=None
    return _report("comitative_arrival",
        dict(kind="companion_in_text",action="arrive",companion_as_instrument=False,independent_joint_action_inferred=False),
        {"principal_arriver":_entry(lemma,"prathamā",spans[ai]),
         "companion":_entry(_COMPANIONS[words[ci]],"tṛtīyā",spans[ci])},
        [_evidence("2.3.19","explicit comitative licenses instrumental on accompanying person")],
        predicate_span=spans[vi],comitative_marker_span=spans[mi],
        **({"normalized_joined_predicate":normalized} if normalized else {}))


_PREVENT={"vārayati","nivartayati"}
_PLANT_SOURCE={"yavebhyaḥ","yavebhyo"}
_COW={"gām":"ekavacana","gāṃ":"ekavacana","gāḥ":"bahuvacana","gā":"bahuvacana"}
_CONTROLLERS={"rāmaḥ":"rāma","sītā":"sītā","devadattaḥ":"devadatta"}


def _prevention(spans,words):
    vi=_match(words,_PREVENT,"expected one admitted prevention predicate")
    pi=_match(words,_PLANT_SOURCE,"expected barley as the entity kept from contact")
    ci=_match(words,_COW,"expected a cow or cows as the prevented participant")
    ai=_match(words,_CONTROLLERS,"expected at most one controller",optional=True)
    li=_match(words,{"kṣetre"},"expected at most one field location",optional=True)
    _need({x for x in (vi,pi,ci,ai,li) if x is not None}==set(range(len(words))),
          "unsupported additional prevention arguments")
    _need(words[pi]!="yavebhyo" or pi+1==ci,"the joined barley form requires a following cow form")
    _need(words[ci]!="gā" or ci+1==vi,"the shortened cows form requires the following prevention predicate")
    slots={"prevented_participant":_entry("go","dvitīyā",spans[ci],number=_COW[words[ci]]),
           "protected_from_contact":_entry("yava","pañcamī",spans[pi],
                                           lexical_case_candidates=["caturthī","pañcamī"])}
    if ai is not None:
        slots["controller"]=_entry(_CONTROLLERS[words[ai]],"prathamā",spans[ai])
    if li is not None:
        slots["locus"]=_entry("kṣetra","saptamī",spans[li])
    missing=[] if ai is not None else ["controller"]
    return _report("prevention_roles",
        dict(kind="prevention_in_text",actual_departure="not_established",successful_prevention="not_established"),
        slots,[_evidence("1.4.27","entity from which contact is prevented is apādāna in this frame")],
        finite_verb_span=spans[vi],missing_roles=missing,
        questions=[dict(role="controller",question="Who is keeping the cow or cows away?")] if missing else [])


_GROUPS={"māthurāḥ":"māthura","pāṭaliputrakāḥ":"pāṭaliputraka"}
_BASELINES={"pāṭaliputrakebhyaḥ":"pāṭaliputraka","māthurebhyaḥ":"māthura"}
_QUALITIES={"āḍhyatarāḥ":"wealth","sukumāratarāḥ":"delicacy"}


def _comparison(spans,words):
    _need(len(words)==3,"expected exactly two groups and one comparison expression")
    si=_match(words,_GROUPS,"expected a named subject of comparison")
    bi=_match(words,_BASELINES,"expected the admitted distinct comparison group")
    qi=_match(words,_QUALITIES,"expected one qualified comparative predicate")
    _need(_GROUPS[words[si]]!=_BASELINES[words[bi]],"this profile compares two distinct groups")
    return _report("comparison_roles",
        dict(kind="comparison_in_text",dimension=_QUALITIES[words[qi]],direction="greater",
             wealth_or_quality_verified=False,origin_inferred=False),
        {"compared_group":_entry(_GROUPS[words[si]],"prathamā",spans[si]),
         "comparison_baseline":_entry(_BASELINES[words[bi]],"pañcamī",spans[bi],
                                      lexical_case_candidates=["caturthī","pañcamī"])},
        [_evidence("2.3.42","ablative names the distinct comparison group, not a material or physical source")],
        comparative_span=spans[qi])


def _report(construction,relation,bindings,witnesses,**extra):
    _need(all(_ENABLED.get(w["sutra"],False) for w in witnesses),"contrast rule is disabled")
    return dict(construction=construction,readings=[dict(relation=relation,bindings=bindings,
                                                        rule_witnesses=witnesses,**extra)])


def analyze_event_role_contrast(spans,words):
    """Dispatch only the explicitly supported new constructions."""
    tokens=set(words)
    if tuple(words)==_SPLIT_EVENTS or tokens.intersection(_HEAD_SURFACES):
        return _genitive(spans,words)
    if tokens.intersection(_JOINED) or (tokens.intersection(_ARRIVAL) and tokens.intersection(_COMITATIVE)):
        return _company(spans,words)
    if tokens.intersection(_PREVENT):
        return _prevention(spans,words)
    if tokens.intersection(_QUALITIES):
        return _comparison(spans,words)
    return None
