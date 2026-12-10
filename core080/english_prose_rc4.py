"""Bounded English workflow prose to controlled, native SCL. Review only."""
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
import re

from grammar.clause_roles_rc4 import _ROLE_DEF
from grammar.panini import SOURCE
from .grounded089 import canonical
from .english_surface_rc4 import SurfaceIssue, bounds, diagnose, fragments, normalize_surface, sources
from .paragraph_rc4 import digest, ident, parse_paragraph, review

SCHEMA = "scl.english-prose.rc4/1"
MAX_SOURCE = 4096
MAX_CLAUSES = 8
MAX_READINGS = 16
_ID = r"[A-Za-z_][A-Za-z0-9_]{0,63}"
_ISO = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-][0-9]{2}:[0-9]{2})"
_LOCAL = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
_ZONE = r"[A-Za-z0-9_+/-]{1,64}"
_OPS = {"read":"observe","share":"share","transfer":"transfer"}
_CONDITION_LEAF = rf"{_ID} is (?:true|false)"
_CONDITION_BODY = rf"{_CONDITION_LEAF}(?: (?:and|or) {_CONDITION_LEAF}){{0,5}}"
_RESERVED = {"satya","asatya","it","a","an","the","you","me","them","her","him","us","we",
             "everyone","anyone","somebody","someone","nobody","all","they","she","he",
             "something","anything","nothing","ago","yesterday","today","tomorrow",
             "immediately","later","never","unless","not","and","or","before","after","only"}
_RX = re.compile(
    r"(?:(?P<sequence>then) )?(?:please )?"
    rf"(?:(?P<condition>(?P<condition_kind>if|unless) (?P<condition_body>{_CONDITION_BODY})), (?:then )?)?"
    rf"(?:have (?:(?P<actor_focus>only) )?(?P<actor>the same actor|{_ID}) )?(?:(?P<verb_focus>only) )?(?P<verb>read|share|transfer|send) "
    rf"(?:(?P<object_focus>only) )?(?P<object>(?:a |an |the )?{_ID}(?: and {_ID}){{0,3}})"
    rf"(?: (?P<preposition>with|to) (?P<recipient>{_ID}))?"
    rf" (?P<when>at (?:{_ISO}|{_LOCAL} in {_ZONE}|[0-9]{{2}}:[0-9]{{2}}:[0-9]{{2}} (?:today|tomorrow) in {_ZONE})|[1-9][0-9]{{0,4}} "
    rf"(?:seconds?|minutes?|hours?) after (?:event {_ID}|the scheduled time of step [1-8]))"
    rf"(?: (?P<deadline>before (?P<cutoff>{_ISO})(?P<local_deadline> for this step only)?))?"
    r"(?: (?:(?P<success>after step (?P<needed>[1-8]) succeeds)|"
    r"(?P<share_trigger>after the share(?P<share_success> succeeds)?)))?",
    re.IGNORECASE | re.ASCII,
)
_ALLOWED_SOURCE = re.compile(r"[A-Za-z0-9 .,;?:+_\-/\t\r\n]+\Z", re.ASCII)
_ENGINE_ERRORS = (ValueError, TypeError, AttributeError, KeyError, IndexError, OverflowError)

class _Boundary(ValueError):
    def __init__(self, state, code, question, where=None):
        super().__init__(question)
        self.data = dict(state=state, code=code, message=question)
        if where is not None:
            self.data["source_span"] = where

def _span(source, start, end):
    return {"start":start,"end":end,"text":source[start:end]}

def _symbol(s):
    return isinstance(s,str) and re.fullmatch(_ID,s,re.ASCII) is not None and s.lower() not in _RESERVED

def _stop(state, code, message, span=None):
    raise _Boundary(state,code,message,span)

def _quote(s):
    return json.dumps(s,ensure_ascii=False)

def _normalize(raw, start):
    """Compress ASCII whitespace; retain a raw offset range for each character."""
    units=[]
    for m in re.finditer(r"\S+|\s+",raw,re.ASCII):
        if m.group().isspace():
            units.append((" ",start+m.start(),start+m.end()))
        else:
            units.extend((c,start+m.start()+i,start+m.start()+i+1) for i,c in enumerate(m.group()))
    return units[bool(units and units[0][0]==" "):len(units)-bool(units and units[-1][0]==" ")]

def _role(rule_id, span, value, role=None):
    out=dict(rule_id=rule_id,source_span=span,value=value)
    if role:
        sutra, wording=_ROLE_DEF[role]
        out["role_definition"]={"sutra":sutra,"iast":wording,"source":SOURCE,
                                "basis":"role definition only; this is an SCL-local English frame"}
    return out

def _timing(text, index, source_span):
    if text.lower().startswith("at "):
        value=text[3:]
        relative=re.fullmatch(rf"([0-9]{{2}}:[0-9]{{2}}:[0-9]{{2}}) (today|tomorrow) in ({_ZONE})",value,re.I|re.ASCII)
        if relative:
            clock,day,zone=relative.groups()
            return f"(dināntara {1 if day.lower()=='tomorrow' else 0} {_quote(clock)} {_quote(zone)})"
        if " in " in value.lower():
            local, zone=re.split(r" in ",value,maxsplit=1,flags=re.I)
            return f"(deśakāla {_quote(local)} {_quote(zone)})"
        return _quote(value)
    m=re.fullmatch(rf"([1-9][0-9]{{0,4}}) (seconds?|minutes?|hours?) after "
                   rf"(?:event ({_ID})|the scheduled time of step ([1-8]))",text,re.ASCII|re.I)
    n,unit,event,step=m.groups()
    if step and int(step)>=index:
        _stop("unsupported","forward_time_anchor","Name an earlier step for a scheduled-time anchor.",source_span)
    if event and not _symbol(event):
        _stop("unsupported","invalid_event","Use an explicit event identifier.",source_span)
    seconds=int(n)*{"second":1,"minute":60,"hour":3600}[unit.lower().rstrip("s")]
    if seconds>31536000:
        _stop("unsupported","time_budget","The elapsed delay exceeds the RC4 limit.",source_span)
    anchor=f"(ghaṭanā {event})" if event else f"(padasamaya step{step})"
    return f"(kālāntara {seconds} {anchor})"

def _compound_guard(body, kind, at):
    pieces=re.split(r" (and|or) ",body,flags=re.I|re.ASCII)
    junctions={x.lower() for x in pieces[1::2]}
    if len(junctions)>1:
        _stop("clarify_source","mixed_condition_scope",
              "How should 'and' and 'or' be grouped? Use one named Boolean result or restate the condition.",at)
    leaves=[]
    for piece in pieces[::2]:
        fact,truth=re.split(r" is ",piece,maxsplit=1,flags=re.I|re.ASCII)
        if not _symbol(fact):
            _stop("unsupported","fact_reference","Use a registered Boolean fact identifier.",at)
        leaves.append(f"(satyaśarta {fact} {'satya' if truth.lower()=='true' else 'asatya'})")
    op=("sarvaśarta" if junctions=={"and"} else "ekāpiśarta") if junctions else None
    guard=f"({op} {' '.join(leaves)})" if op else leaves[0]
    return f"(viparītaśarta {guard})" if kind.lower()=="unless" else guard

def _parse(source, addressee, op_ids):
    clauses=[]
    antecedents={}
    people={}
    connector=None
    paragraph=1
    explicit_paragraph_break=False
    for start,end,covered_end in sources(source):
        boundary=source[start:end]
        new_paragraph=bool(clauses and (explicit_paragraph_break or
                            re.match(r"^[ \t]*(?:\r?\n)[ \t]*(?:\r?\n)",boundary)))
        if new_paragraph:
            paragraph+=1
            # Actor carry and local participant guesses stop here. Keep
            # object antecedent candidates for explicit translation review.
            people.clear()
        separator=source[end:covered_end]
        explicit_paragraph_break="\n" in separator
        incoming_connector=None if new_paragraph else connector
        connector=_span(source,end,covered_end) if separator.strip().lower()=="and" else None
        if len(clauses)>=MAX_CLAUSES:
            _stop("unsupported","clause_budget","Split the paragraph into at most eight workflow clauses.")
        where=_span(source,start,covered_end)
        units=_normalize(source[start:end],start)
        original="".join(t[0] for t in units)
        try:
            units,normalizations,mode=normalize_surface(units,source[end:covered_end])
        except SurfaceIssue as exc:
            _stop(exc.state,exc.code,str(exc),where)
        clean="".join(t[0] for t in units)
        matched=_RX.fullmatch(clean)
        if not matched:
            if re.search(r"\bafter the share\b",original,re.I|re.ASCII):
                _stop("clarify_source","share_trigger_time",
                      "Do you mean after the scheduled share time, or only after its success is verified? "
                      "Give the read time, or identify a trusted completion-time event. No time was assumed.",where)
            question=diagnose(original)
            if question is not None:
                _stop("clarify_source",*question,where)
            _stop("unsupported","unsupported_clause",
                  "Rewrite this clause as a supported directive, with explicit action, references and time. No partial translation was emitted.",where)
        i=len(clauses)+1
        def span(k):
            a,b=matched.span(k)
            return None if a<0 else _span(source,*bounds(units[a:b]))
        captures=matched.groupdict()
        seq=bool(captures["sequence"])
        if seq and i==1:
            _stop("unsupported","missing_predecessor","'Then' needs an earlier clause.",span("sequence"))
        actor=captures["actor"] or addressee
        actor_link=None
        same_actor=bool(captures["actor"] and captures["actor"].lower()=="the same actor")
        if same_actor:
            if not clauses or new_paragraph or not (seq or incoming_connector is not None):
                _stop("clarify_source","actor_carry_boundary",
                      "Name the actor explicitly. 'The same actor' needs a connected prior step in this paragraph.",span("actor"))
            prior_actor=clauses[-1]["actor_source"]
            if prior_actor is None:
                _stop("clarify_source","actor_carry_reference",
                      "Name the actor explicitly. The prior step does not name or explicitly carry a resolved actor.",span("actor"))
            actor,actor_link=clauses[-1]["actor"],prior_actor
        if actor and actor.lower() in ("her","him","them","she","he","they"):
            if len(people)!=1 or actor.lower() in ("them","they"):
                _stop("clarify_source","participant_reference","Who is the actor referred to here? Give their registered ID.",span("actor"))
            actor,actor_link=next(iter(people.items()))
        if actor is None:
            _stop("clarify_source","addressee","Who should carry out this directive? Name the actor or supply a trusted addressee.",where)
        recipient=captures["recipient"]
        if recipient and recipient.lower() in ("her","him","them","she","he","they"):
            _stop("clarify_source","participant_reference","Who is the exact recipient? Give their registered ID.",span("recipient"))
        if not _symbol(actor) or (recipient is not None and not _symbol(recipient)):
            _stop("unsupported","participant_reference","Use explicit actor/recipient IDs, not unresolved participant pronouns.",where)
        verb=captures["verb"].lower()
        prep=(captures["preposition"] or "").lower()
        if (verb=="read" and prep) or (verb=="share" and prep!="with") or (verb in ("transfer","send") and prep!="to"):
            _stop("unsupported","action_frame","Read takes no recipient, share uses 'with', and transfer/send use 'to'.",where)
        marked=[axis for axis in ("actor","verb","object") if captures[axis+"_focus"]]
        if "verb" in marked or len(marked)>1:
            _stop("clarify_source","focus_scope",
                  "Does 'only' restrict the actor, the object, or the action? State one restriction explicitly.",where)
        focus=marked[0] if marked else None
        if focus and (verb!="read" or not _symbol(captures["object"]) or not captures["actor"]
                      or actor_link is not None):
            _stop("clarify_source","focus_binding","Name one exact actor and object for this 'only' restriction on reading.",where)
        if mode=="modal":
            _stop("clarify_source","directive_force","Is this a recommendation, or do you want this person to take the specified action?",where)
        effects=("share","transfer") if verb=="send" else (_OPS[verb],)
        name=captures["object"]
        # A type selector means one unidentified object, not any eligible
        # object. The planner must ask before using a grant or custody.
        if name.lower()=="it":
            if not antecedents:
                _stop("clarify_source","antecedent","Which earlier object does 'it' mean? Name the object.",span("object"))
            objects=tuple((native,antecedent) for native,antecedent in antecedents.values())
        elif re.search(r" and ",name,re.I|re.ASCII):
            refs=re.split(r" and ",name,flags=re.I|re.ASCII)
            if verb!="read" or focus or not all(_symbol(x) for x in refs) or len(set(refs))!=len(refs):
                _stop("clarify_source","coordination_binding",
                      "List distinct registered objects for an observation, or spell out each requested action.",span("object"))
            objects=((f"(samūha {' '.join(refs)})",None),)
            start_at=matched.start("object")
            cursor=0
            for ref in refs:
                k=name.index(ref,cursor)
                where_ref=_span(source,*bounds(units[start_at+k:start_at+k+len(ref)]))
                antecedents.setdefault(("exact",ref),(ref,where_ref))
                cursor=k+len(ref)
        else:
            parts=name.split()
            if not _symbol(parts[-1]):
                _stop("unsupported","object_reference","Use an explicit object ID, 'a TYPE', or a previously mentioned singular 'it'.",span("object"))
            if len(parts)==2:
                # Each indefinite mention is a distinct discourse referent,
                # even if the type names agree. A definite 'the TYPE' is not
                # silently interpreted as an arbitrary member of the type.
                if parts[0].lower()=="the":
                    _stop("clarify_source","definite_reference","Which exact object does this description identify? Give its registered ID.",span("object"))
                key=("indefinite",i)
                expr=f"(prakāra {parts[-1]} one)"
            else:
                key=("exact",parts[-1])
                expr=parts[-1]
            objects=((expr,None),)
            antecedents.setdefault(key,(f"(tad step{i})",span("object")))
        guard=None
        if captures["condition_body"] is not None:
            guard=_compound_guard(captures["condition_body"],captures["condition_kind"],span("condition"))
        need=captures["needed"]
        if need and int(need)>=i:
            _stop("unsupported","forward_success_dependency","Name an earlier step for a success dependency.",span("success"))
        time=_timing(captures["when"],i,span("when"))
        triggers=(None,)
        anchor=None
        if captures["share_trigger"]:
            anchors=[c["step_id"] for c in clauses if c["paragraph"]==paragraph and c["verb"]=="share"]
            if len(anchors)!=1:
                _stop("clarify_source","share_trigger_reference",
                      "Which earlier share does this refer to? Name the step explicitly.",span("share_trigger"))
            anchor=anchors[0]
            triggers=("verified_success",) if captures["share_success"] else ("scheduled_order","verified_success")
        options=[]
        for (obj,antecedent),effect,trigger in product(objects,effects,triggers):
            fields=[f"(kartā {actor})",f"(kriyā {op_ids[effect]})",f"(kriyāphala {effect})",
                    f"(karma {obj})",f"(kāla {time})"]
            witnesses=[
                _role("SCL-EN-ADDRESSEE" if not captures["actor"] else "SCL-EN-EXPLICIT-ACTOR",
                      span("actor") or span("verb"),actor,"kartā"),
                _role("SCL-EN-OPERATION",span("verb"),{"effect":effect,"catalog_operation":op_ids[effect]}),
                _role("SCL-EN-ANAPHORA" if antecedent else "SCL-EN-OBJECT",span("object"),obj,"karma"),
                _role("SCL-EN-TIME",span("when"),time),
            ]
            if focus:
                fields.append(f"(avadhāraṇa {focus})")
                witnesses.append(dict(rule_id="SCL-EN-EXCLUSIVE-FOCUS",source_span=span(focus+"_focus"),
                    value={"axis":focus,"target":actor if focus=="actor" else name},
                    focused_span=span(focus),basis="SCL extension; not a Pāṇinian exclusivity rule"))
            if same_actor:
                witnesses[0].update(rule_id="SCL-EN-ACTOR-CARRY",antecedent_span=actor_link,
                    inherited_from=f"step{i-1}",lineage=clauses[-1]["actor_lineage"]+[f"step{i}"],
                    resolution="explicitly carries the connected previous step's actor within this paragraph")
            elif actor_link is not None:
                witnesses[0].update(rule_id="SCL-EN-PERSON-CANDIDATE",antecedent_span=actor_link,
                    resolution="sole prior named participant in this bounded fragment; explicit reading confirmation required")
            if antecedent is not None:
                witnesses[2]["antecedent_span"]=antecedent
            if recipient:
                fields.append(f"(sampradāna {recipient})")
                witnesses.append(_role("SCL-EN-RECIPIENT",span("recipient"),recipient,"sampradāna"))
            if incoming_connector is not None:
                witnesses.append(_role("SCL-EN-COORDINATION",incoming_connector,
                                         "explicit coordination; not a successful dependency"))
            order=[f"step{i-1}"] if seq else []
            if seq:
                witnesses.append(_role("SCL-EN-ORDER",span("sequence"),f"step{i-1}"))
            if trigger:
                if anchor not in order:
                    order.append(anchor)
                witnesses.append(_role("SCL-EN-SHARE-TRIGGER",span("share_trigger"),
                                       {"step":anchor,"meaning":trigger}))
                if trigger=="verified_success":
                    fields.append(f"(apekṣā {anchor})")
            if order:
                fields.append(f"(paścāt {' '.join(order)})")
            if need:
                fields.append(f"(apekṣā step{need})")
                witnesses.append(_role("SCL-EN-SUCCESS",span("success"),f"step{need}"))
            payload=dict(step=f"step{i}",source_span=where,witnesses=witnesses)
            if trigger:
                payload["trigger_reading"]=dict(step=anchor,meaning=trigger,source_span=span("share_trigger"))
            if paragraph>1:payload["paragraph"]=paragraph
            if normalizations:
                payload["normalizations"]=normalizations
                for witness,field in zip(witnesses,("actor" if captures["actor"] else "verb","verb","object","when")):
                    start_offset,end_offset=matched.span(field)
                    witness["source_fragments"]=[_span(source,a,b) for a,b in fragments(units[start_offset:end_offset])]
            options.append((f" (pada step{i} "+ " ".join(fields)+")",payload))
        clauses.append(dict(step_id=f"step{i}",verb=verb,options=options,then=seq or incoming_connector is not None,
                            guard=guard,guard_span=span("condition"),
                            deadline=_quote(captures["cutoff"]) if captures["cutoff"] else None,
                            deadline_span=span("deadline"),deadline_local=bool(captures["local_deadline"]),
                            paragraph=paragraph,source_span=where,actor=actor,actor_carried=same_actor,
                            actor_source=actor_link if same_actor else span("actor") if captures["actor"] and actor_link is None else None,
                            actor_lineage=clauses[-1]["actor_lineage"]+[f"step{i}"] if same_actor else [f"step{i}"]))
        if actor_link is None and captures["actor"]:
            people.setdefault(actor,span("actor"))
        if recipient:
            people.setdefault(recipient,span("recipient"))
    if not clauses:
        _stop("unsupported","empty_source","Give at least one supported directive.")
    return clauses

def _scope_options(clauses):
    """Alternatives over finite connected clauses in the same paragraph."""
    for field in ("guard","deadline"):
        for start,clause in enumerate(clauses):
            if clause[field] is None:
                continue
            stop=start+1
            while stop<len(clauses) and not (field=="deadline" and clause["deadline_local"]):
                next_clause=clauses[stop]
                if (next_clause["paragraph"]!=clause["paragraph"] or not next_clause["then"]
                    or next_clause[field] is not None):
                    break
                stop+=1
            yield tuple((field,start,end,clause[field],clause[field+"_span"])
                        for end in range(start+1,stop+1))


def _scope_trace(clauses, field, start, end, source_span):
    def step(index):
        return f"step{index+1}"
    next_clause=clauses[end] if end<len(clauses) else None
    if field=="deadline" and clauses[start]["deadline_local"]:
        boundary="explicit_local_scope"
    elif next_clause is None:
        boundary="end_of_text"
    elif next_clause["paragraph"]!=clauses[start]["paragraph"]:
        boundary="paragraph_boundary"
    elif not next_clause["then"]:
        boundary="no_explicit_continuation"
    elif next_clause[field] is not None:
        boundary="new_explicit_source_for_same_field"
    else:
        boundary="scope_option_stops_here"
    return dict(field=field,source_step=step(start),source_span=source_span,paragraph=clauses[start]["paragraph"],
                bindings=[dict(step=step(i),origin="explicit" if i==start else "inherited")
                          for i in range(start,end)],
                stop=dict(reason=boundary,before_step=step(end) if next_clause else None,
                          following_span=next_clause["source_span"] if next_clause else None))



def _actor_traces(clauses):
    """Trace explicit actor carry runs without inferring omitted actors."""
    out=[]
    for start, clause in enumerate(clauses):
        if clause["actor_carried"] or clause["actor_source"] is None:
            continue
        end=start+1
        while end<len(clauses) and clauses[end]["actor_carried"] and clauses[end]["paragraph"]==clause["paragraph"]:
            end+=1
        if end==start+1:
            continue
        trace=_scope_trace(clauses,"actor",start,end,clause["actor_source"])
        if end<len(clauses) and clauses[end]["paragraph"]==clause["paragraph"]:
            trace["stop"]["reason"]=("new_explicit_actor" if clauses[end]["actor_source"] else
                                    "no_explicit_actor_carry")
        out.append(trace)
    return out


def _questions(clauses, conditions):
    questions=[]
    for clause in clauses:
        rows=[d for _,d in clause["options"]]
        fields=[r["witnesses"] for r in rows]
        effects=list(dict.fromkeys(w[1]["value"]["effect"] for w in fields))
        if len(effects)>1:
            questions.append(dict(kind="operation",step=rows[0]["step"],span=fields[0][1]["source_span"],
                options=effects,question="Does 'send' mean sharing access or transferring custody?"))
        refs={w[2]["antecedent_span"]["start"]:w[2]["antecedent_span"]
              for w in fields if "antecedent_span" in w[2]}
        if len(refs)>1:
            questions.append(dict(kind="reference",step=rows[0]["step"],span=fields[0][2]["source_span"],
                options=list(refs.values()),question="Which earlier object does 'it' refer to?"))
        trigger_rows=[r["trigger_reading"] for r in rows if "trigger_reading" in r]
        trigger_modes=list(dict.fromkeys(t["meaning"] for t in trigger_rows))
        if len(trigger_modes)>1:
            questions.append(dict(kind="success_trigger",step=rows[0]["step"],span=trigger_rows[0]["source_span"],
                options=trigger_modes,question="Should this wait for the scheduled share, or only run if that share succeeds?"))
    from grammar.rule_resolution_rc4 import resolve_menu
    for dimension in conditions:
        menus=[[f"step{i+1}" for i in range(start,end)] for _,start,end,_,_ in dimension]
        review=resolve_menu(menus)
        if review["status"]=="clarification_required":
            field=dimension[0][0]
            questions.append(dict(kind="scope",span=dimension[0][4],
                options=[row["value"] for row in review["surviving"]],resolution=review,
                question="Which steps does the deadline govern?" if field=="deadline" else "Which steps does the 'if' condition govern?"))
    return questions

def _translate(source, *, addressee, operations):
    """Enumerate the finite grammar without using grants, facts, or eligibility."""
    if not isinstance(source,str) or not 1<=len(source)<=MAX_SOURCE:
        raise ValueError("Expected original English source of 1 to 4096 characters.")
    ops={"observe":"read","share":"share","transfer":"transfer"} if operations is None else operations
    if (not isinstance(ops,dict) or set(ops)!={"observe","share","transfer"}
            or not all(_symbol(v) for v in ops.values()) or len(set(ops.values()))!=3):
        raise ValueError("Use three distinct registered operation IDs keyed by observe/share/transfer.")
    if addressee is not None and not _symbol(addressee):
        raise ValueError("Use an explicit trusted addressee ID.")
    base=dict(schema=SCHEMA,source=source,source_sha256=sha256(source.encode("utf-8")).hexdigest(),
              context={"addressee":addressee,"operations":deepcopy(ops)},
              boundary="Text interpretation only. Neither a translation nor a selection authorizes execution.")
    try:
        if _ALLOWED_SOURCE.fullmatch(source) is None:
            _stop("unsupported","unsupported_character","This English grammar admits only its documented ASCII text and punctuation; no characters were discarded.")
        clauses=_parse(source,addressee,ops)
        conditions=list(_scope_options(clauses))
        dimensions=[x["options"] for x in clauses]+conditions
        count=1
        for dimension in dimensions:
            count*=len(dimension)
            if count>MAX_READINGS:
                _stop("clarify_source","reading_budget","Too many readings. Name each object, operation, condition and deadline scope explicitly; no alternatives were dropped.")
        candidates={}
        for combination in product(*dimensions):
            steps=combination[:len(clauses)]
            scopes=[]
            witnesses=[]
            scope_trace=_actor_traces(clauses)
            for field,start,end,value,span in combination[len(clauses):]:
                targets=[f"step{i+1}" for i in range(start,end)]
                prefix="condition" if field=="guard" else "deadline"
                native_field="śarta" if field=="guard" else "antima"
                scopes.append(f" (vyāpti {prefix}{start+1} (lakṣya (sūcī {' '.join(targets)})) ({native_field} {value}))")
                witnesses.append(_role("SCL-EN-GUARD-SCOPE" if field=="guard" else "SCL-EN-DEADLINE-SCOPE",span,targets))
                scope_trace.append(_scope_trace(clauses,field,start,end,span))
            native="(pariccheda english_workflow\n"+"\n".join([step for step,_ in steps]+scopes)+"\n)"
            candidate=dict(native=native,paragraph=parse_paragraph(native),steps=[d for _,d in steps],scope_witnesses=witnesses)
            if scope_trace:
                candidate["paragraph_scope_trace"]=scope_trace
            candidates[f"reading{len(candidates)+1}"]=candidate
        return {**base,"state":"review_translation","candidates":candidates,"ambiguities":_questions(clauses,conditions),
                "question":"Confirm the intended reading, or reject all. Translation selection does not approve actions."}
    except _Boundary as error:
        return {**base,**error.data,"candidates":{}}

def translate(source, *, addressee=None, operations=None):
    """Produce the complete bounded reading set and its review fingerprint."""
    report=_translate(source,addressee=addressee,operations=operations)
    return {**report,"translation_digest":digest(report)}

def verify_translation(report):
    """Recompute native readings and source spans, not only their digests."""
    try:
        return type(report) is dict and canonical(report)==canonical(translate(
            report["source"],addressee=report["context"]["addressee"],operations=report["context"]["operations"]))
    except (*_ENGINE_ERRORS, UnicodeError):
        return False

def review_english(source,snapshot,*,addressee=None,operations=None,selected=None,translation_digest=None,answers=None):
    """Explicit selection even for a singleton; then only the existing RC4 review."""
    report=translate(source,addressee=addressee,operations=operations)
    if selected is None:
        if answers or translation_digest is not None:
            raise ValueError("Confirm a translation before supplying a fingerprint or planner answers.")
        return report
    if not ident(selected) or selected not in report["candidates"]:
        raise ValueError("Select one available reading, or revise the English source.")
    if translation_digest!=report["translation_digest"]:
        raise ValueError("Translation changed or was not reviewed: confirm the current fingerprint before selecting.")
    task=deepcopy(report["candidates"][selected]["paragraph"])
    task["provenance"]=dict(prose_digest=digest(source),alternatives_digest=report["translation_digest"],selected=selected)
    return dict(translation=report,paragraph=task,review=review(task,snapshot,answers))

def main(argv=None):
    import argparse
    from pathlib import Path
    from paragraph_rc4_cli import read
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("--addressee")
    p.add_argument("--operations")
    p.add_argument("--select")
    p.add_argument("--snapshot")
    p.add_argument("--translation-digest")
    p.add_argument("--answers")
    args=p.parse_args(argv)
    try:
        if len({bool(args.select),bool(args.snapshot),bool(args.translation_digest)})!=1 or (args.answers and not args.select):
            raise ValueError("Use --select, --snapshot and --translation-digest together; --answers needs a selection.")
        # Preserve CRLF and all character offsets from the original UTF-8 bytes.
        with args.source.open(encoding="utf-8",newline="") as f:
            source=f.read(MAX_SOURCE+1)
        options=dict(addressee=args.addressee,operations=read(args.operations) if args.operations else None)
        data=(review_english(source,read(args.snapshot),selected=args.select,translation_digest=args.translation_digest,
                             answers=read(args.answers) if args.answers else None,**options)
              if args.select else translate(source,**options))
    except (*_ENGINE_ERRORS, OSError, UnicodeError) as err:
        p.exit(2,json.dumps({"state":"invalid","reason":str(err)},ensure_ascii=False)+"\n")
    print(json.dumps(data,ensure_ascii=False,indent=2))
    return 2 if data.get("state")=="unsupported" else 0

if __name__=="__main__":
    raise SystemExit(main())
