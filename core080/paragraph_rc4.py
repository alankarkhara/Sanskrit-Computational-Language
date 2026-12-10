"""Bounded paragraph review, approval, execution and replay over synthetic state.

No network, scheduler, real effects, permission grants, or free-text intent inference.
"""
from collections import defaultdict
import heapq
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from importlib.resources import files
import tzdata
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .language import compile_program, evaluate
from .grounded089 import canonical, signature_ok
from .operational_rules import apply_custody
from .typed_objects import review as typed_review, SCHEMA as TYPED

SCHEMA = "scl.paragraph/1"
MAX_STEPS = 64
TZDATA_VERSION = "2026.6"

@lru_cache(maxsize=128)
def zone(name):
    req(tzdata.__version__ == TZDATA_VERSION,"use the pinned RC4 timezone database")
    req(isinstance(name,str) and name and all(x not in ("", ".", "..") and x.replace("_","").replace("-","").replace("+","").isalnum() for x in name.split("/")),"invalid IANA zone name")
    try:
        with files("tzdata.zoneinfo").joinpath(*name.split("/")).open("rb") as handle:
            return ZoneInfo.from_file(handle, key=name)
    except (FileNotFoundError, IsADirectoryError, ValueError) as err:
        raise ZoneInfoNotFoundError(name) from err
FIELDS = {"actor","verb","object","recipient","at","schedule","window","deadline","guard","after","needs","override","retry","compensate","except","clause","command_clause","expected_effect","exclusive_focus"}
INHERITABLE = {"actor","recipient","at","schedule","window","deadline","guard"}

def req(value, message):
    if not value:
        raise ValueError(message)

def shape(d, required, allowed=None):
    req(isinstance(d,dict) and set(required)<=set(d)<=set(allowed if allowed is not None else required),
        "invalid or unsupported fields")

def ident(s):
    return isinstance(s,str) and s.isidentifier()

def seq(xs):
    return isinstance(xs,list) and all(ident(x) for x in xs) and len(set(xs))==len(xs)

@lru_cache
def library():
    source=Path(__file__).resolve().parents[1]/"language"/"rc4_rules.scl"
    return {d[1]:d for d in compile_program(source.read_text())["definitions"]}

def rule(name,**args):
    lib=library()
    return evaluate(lib[name][4],args,lib,[10000])

def digest(value):
    return sha256(canonical(value)).hexdigest()

class Clarify(Exception):
    def __init__(self, key, kind, values, prompt):
        self.data=dict(state="clarifying",key=key,kind=kind,candidates=values,question=prompt)

class Choices:
    def __init__(self, answers):
        req(isinstance(answers,dict),"answers must be a mapping")
        self.answers=answers
        self.used=set()
        self.trace=[]
    def select(self,key,kind,values,prompt):
        by={canonical(x):x for x in values}
        req(bool(by),"no admissible candidates: "+key)
        values=list(by.values())
        if kind in {"reference","scope","scope conflict"}:
            from grammar.rule_resolution_rc4 import resolve_menu
            # These are candidates the existing reviewer has already licensed.
            # Resolve equality/ambiguity, not grants, deadlines or approval.
            assessment=resolve_menu(values)
            unique=assessment["status"]=="selected"
        else:
            unique=rule("unique_binding",count=len(values))
        if unique:
            return values[0]
        if key not in self.answers:
            raise Clarify(key,kind,values,prompt)
        answer=canonical(self.answers[key])
        req(answer in by,"answer not in candidate set: "+key)
        self.used.add(key)
        self.trace.append({"key":key,"kind":kind,"candidates":values,"selected":by[answer]})
        return by[answer]
    def confirm(self,key,kind,values,prompt):
        """Require an explicit answer even if only one safe policy is offered."""
        req(bool(values),"no admissible choices: "+key)
        if key not in self.answers:
            raise Clarify(key,kind,values,prompt)
        by={canonical(v):v for v in values};fingerprint=canonical(self.answers[key])
        req(fingerprint in by,"answer not in candidate set: "+key)
        answer=by[fingerprint]
        self.used.add(key)
        self.trace.append({"key":key,"kind":kind,"candidates":values,"selected":answer})
        return answer

    def choice(self,x,key,kind):
        if isinstance(x,dict) and "choose" in x:
            shape(x,{"choose"})
            req(isinstance(x["choose"],list) and 1<=len(x["choose"])<=16,"invalid candidate list")
            return self.select(key,kind,x["choose"],"Which interpretation is intended for "+key+"?")
        return x

def absolute(s):
    req(isinstance(s,str) and "T" in s,"explicit timestamp required")
    try:
        t=datetime.fromisoformat(s)
    except ValueError as e:
        raise ValueError("invalid timestamp") from e
    req(t.utcoffset() is not None and not t.microsecond and 1970<=t.year<=2100,
        "timestamp needs an offset, whole seconds and a year from 1970 to 2100")
    return int(t.timestamp())

def from_wall(wall, zone_name, choice, key):
    try:
        t=datetime.fromisoformat(wall)
        z=zone(zone_name)
    except (ValueError,TypeError,ZoneInfoNotFoundError) as e:
        raise ValueError("invalid local time or IANA zone: "+key) from e
    req("T" in wall and t.tzinfo is None and not t.microsecond and 1970<=t.year<=2100,"invalid local clock input")
    candidates=[]
    for i in (0,1):
        x=t.replace(tzinfo=z,fold=i)
        u=x.astimezone(UTC)
        if u.astimezone(z).replace(tzinfo=None)==t:
            candidates.append(u.isoformat())
    req(candidates,"nonexistent local time; revise the request: "+key)
    return absolute(choice.select(key+".fold","time",candidates,"Which occurrence of the repeated local time?"))

def instant(spec, choice, key, clock, events, times):
    spec=choice.choice(spec,key,"time")
    if isinstance(spec,str):
        return absolute(spec)
    req(isinstance(spec,dict),"unsupported time expression")
    if set(spec)=={"local","zone"}:
        return from_wall(spec["local"],spec["zone"],choice,key)
    if set(spec)=={"calendar_days","clock","zone"}:
        n=spec["calendar_days"]
        req(type(n) is int and -365<=n<=365 and isinstance(spec["clock"],str),"invalid calendar displacement")
        try:
            local_date=datetime.fromtimestamp(clock,zone(spec["zone"])).date()+timedelta(days=n)
        except (TypeError,ZoneInfoNotFoundError) as e:
            raise ValueError("invalid IANA zone: "+key) from e
        return from_wall(f"{local_date}T{spec['clock']}",spec["zone"],choice,key)
    if set(spec)=={"offset_s","anchor"}:
        n=spec["offset_s"]
        req(type(n) is int and -31536000<=n<=31536000,"elapsed offset outside range")
        a=spec["anchor"]
        if a=="reference":
            return clock+n
        if isinstance(a,dict) and set(a)=={"event"} and ident(a["event"]) and a["event"] in events:
            return events[a["event"]]+n
        if isinstance(a,dict) and set(a)=={"step"} and ident(a["step"]) and a["step"] in times:
            return times[a["step"]]+n
        raise ValueError("unknown/unordered time anchor: "+key)
    raise ValueError("unsupported or underspecified time expression: "+key)

def selected(spec, steps, c, key):
    if isinstance(spec,dict) and "choose" in spec:
        shape(spec,{"choose"})
        req(isinstance(spec["choose"],list) and 1<=len(spec["choose"])<=16,"bad scope alternatives")
        variants=[]
        for targets in spec["choose"]:
            req(seq(targets) and targets and set(targets)<=set(steps),"scope names unknown steps")
            variants.append([x for x in steps if x in targets])
        return c.select(key,"scope",variants,"Which steps does the modifier govern?")
    req(seq(spec) and spec and set(spec)<=set(steps),"invalid explicit scope")
    return [x for x in steps if x in spec]

def resolve_guard(spec,c,key,facts):
    if spec is None:
        return "pass"
    spec=c.choice(spec,key,"condition scope")
    if isinstance(spec,dict) and ("op" in spec or "threshold" in spec):
        from .paragraph_quantity_rc4 import quantity_guard
        return quantity_guard(spec,facts,c,key,rule)
    shape(spec,{"fact","is"})
    f,v=spec["fact"],spec["is"]
    req(ident(f) and type(v) is bool,"condition requires a named Boolean fact and expected polarity")
    req(f not in facts or type(facts[f]) is bool,"Boolean guard requires a Boolean fact")
    return rule("guard_status",known=f in facts,value=facts.get(f)==v)

def prepare_guard(raw,c,key,facts,ends,needs,deps):
    """Normalize refs and preserve three-valued unknowns before signed review."""
    if raw is None:return "pass",None
    from .paragraph_guards_rc4 import normalize_guard, evaluate_guard
    missing=[];dynamic=False
    def prepare_leaf(leaf,path):
        nonlocal dynamic
        leaf_key=key+"."+".".join(map(str,path)) if path else key
        leaf=c.choice(leaf,leaf_key,"condition scope")
        req(isinstance(leaf,dict),"compound condition leaf needs an explicit predicate")
        if "completed_step" in leaf:
            shape(leaf,{"completed_step","is"})
            ref=leaf["completed_step"]
            req(ident(ref) and ref in ends and type(leaf["is"])is bool,
                "a signed outcome guard needs an earlier step and explicit polarity")
            if raw==leaf:
                req(leaf["is"] or ref not in needs,"negative outcome guard conflicts with success dependency")
            deps.add(ref)
            dynamic=True
            return {"kind":"outcome","step":ref,"expected":leaf["is"]}
        v=resolve_guard(leaf,c,leaf_key,facts)
        if v=="unresolved":missing.append(leaf_key)
        return {"kind":"static","value":None if v=="unresolved" else v=="pass"}
    tree=normalize_guard(raw,prepare_leaf,with_path=True)
    verdict=evaluate_guard(tree,lambda leaf:leaf.get("value"))
    # Known decisive composition can make a missing fact irrelevant. If it
    # still matters and is not a future outcome, ask before a plan is signed.
    if verdict is None and missing:
        raise Clarify(key,"state",[],"Obtain a trusted value for the unresolved condition before execution.")
    if verdict is None:
        req(dynamic,"unknown guard cannot produce an executable plan")
        return "pass",tree
    return ("pass" if verdict else "skip"),None

def _runtime_guard(tree,results,sizes):
    from .paragraph_guards_rc4 import evaluate_guard
    def leaf(x):
        if x["kind"]=="static":return x["value"]
        prior=x["step"]; logged=results[prior]
        req(len(logged)==sizes[prior],"outcome fact cannot be read before the producing step is terminal")
        return rule("guard_committed_outcome",terminal=True,all_done=all(v=="completed" for v in logged),expected=x["expected"])
    value=evaluate_guard(tree,leaf)
    req(type(value)is bool,"unresolved guard cannot execute")
    return value

def _frozen_eligible(snapshot, type_name, actor, verb, recipient, ling):
    """An eligibility policy can read trusted frozen facts, never create a grant."""
    from .paragraph_clause_bridge_rc4 import effect_context_allowed
    objects=snapshot["objects"]
    eligible=[]
    for oid, o in objects.items():
        if o["type"]!=type_name:
            continue
        ops=snapshot["types"].get(o["type"],{}).get("operations",{})
        if verb not in ops or actor not in o["holders"] or [actor,verb,oid,recipient] not in snapshot["grants"]:
            continue
        if ling and not effect_context_allowed(dict(linguistic=ling,object=oid,actor=actor,verb=verb),snapshot,objects):
            continue
        eligible.append(oid)
    return sorted(eligible)

def refs(spec,objects,c,k,prior,eligible_ids=None):
    from .paragraph_cardinality_rc4 import select_cardinality
    cardinal=select_cardinality(spec,objects=objects,choice=c,key=k,eligible_ids=eligible_ids)
    if cardinal is not None:return cardinal
    from .paragraph_groups_rc4 import group_ref
    group=group_ref(spec,objects=objects,prior=prior,choice=c,key=k,rule=rule)
    if group is not None:
        return group
    if isinstance(spec,dict) and set(spec)=={"same_as"}:
        a=spec["same_as"]
        req(ident(a) and a in prior and len(prior[a])==1,"reference requires an earlier single object")
        return prior[a][:]
    if isinstance(spec,dict) and set(spec)=={"type","quantifier"}:
        req(ident(spec["type"]),"invalid type selector")
        ids=sorted(oid for oid,o in objects.items() if o["type"]==spec["type"])
        req(ids,"selector matched nothing")
        q=c.choice(spec["quantifier"],k+".quantifier","quantifier")
        if q=="all":
            return ids
        req(q=="one","supported quantifiers are one and all")
        return [c.select(k,"reference",ids,"Which exact object?")]
    req(ident(spec) and spec in objects,"unknown required object")
    return [spec]

def _review(task,snapshot,answers):
    shape(task,{"schema","task","steps","scopes"},{"schema","task","steps","scopes","provenance"})
    if "provenance" in task:
        prov=task["provenance"]
        shape(prov,{"prose_digest","alternatives_digest","selected"})
        req(all(isinstance(prov[x],str) and len(prov[x])==64 and all(y in "0123456789abcdef" for y in prov[x]) for x in ("prose_digest","alternatives_digest")) and ident(prov["selected"]),"invalid prose provenance")
    req(task["schema"]==SCHEMA and ident(task["task"]),"invalid paragraph task")
    from .paragraph_quantity_rc4 import validate_quantity_fact
    from .paragraph_recovery_rc4 import normalize_retry, normalize_compensation
    from .paragraph_time_rc4 import resolve_schedule
    snap_fields={"people","types","objects","grants","reference","events","facts","valid_until"}
    shape(snapshot,snap_fields,snap_fields|{"failures","clause_context"})
    req(seq(snapshot["people"]) and snapshot["people"],"invalid participant registry")
    req(isinstance(snapshot["objects"],dict) and snapshot["objects"] and len(snapshot["objects"])<=128 and all(ident(x) for x in snapshot["objects"]),"invalid object registry")
    clock=absolute(snapshot["reference"])
    validity=absolute(snapshot["valid_until"])
    req(clock<validity,"snapshot validity must end after reference")
    ev=snapshot["events"]; facts=snapshot["facts"]
    req(isinstance(ev,dict) and all(ident(x) for x in ev),"invalid event registry")
    events={k:absolute(v) for k,v in ev.items()}
    req(isinstance(facts,dict) and all(ident(k) and (type(v) is bool or validate_quantity_fact(v)) for k,v in facts.items()),"invalid trusted facts")
    raw=task["steps"]; scopes=task["scopes"]; c=Choices(answers)
    req(isinstance(raw,list) and 1<=len(raw)<=MAX_STEPS,"invalid paragraph length")
    req(isinstance(scopes,list) and len(scopes)<=MAX_STEPS,"invalid scope count")
    ids=[]
    focus_contracts={}
    for step in raw:
        clause_fields=({"clause","command_clause"} & step.keys()) if isinstance(step,dict) else set()
        req(len(clause_fields)<=1,"a step cannot be both a clause template and a directive")
        required={"id",*clause_fields} if clause_fields else {"id","verb","object"}
        shape(step,required,FIELDS|{"id"})
        if "exclusive_focus" in step:
            axis=step["exclusive_focus"]
            req(axis in ("actor","object") and not clause_fields
                and all(ident(step.get(k)) for k in ("actor","verb","object"))
                and step.get("expected_effect")=="observe",
                "exclusive focus requires one explicit actor and object for an observation")
        if "expected_effect" in step:
            req(step["expected_effect"] in ("observe","share","transfer"),"invalid expected operation effect")
        if clause_fields:
            req(not ({"actor","verb","object","recipient"} & step.keys()),"explicit role fields cannot rewrite a parsed clause")
            text=step[next(iter(clause_fields))]
            req(isinstance(text,str) and 1<=len(text)<=512,"invalid clause text")
        req(ident(step["id"]) and step["id"] not in ids,"invalid or duplicate step identifier")
        ids.append(step["id"])
        if "exclusive_focus" in step:
            focus_contracts[step["id"]]=step["exclusive_focus"]
    from .paragraph_scope_rc4 import collect_scopes, resolve_fields
    if snapshot.get("clause_context") is not None or any("clause" in step or "command_clause" in step for step in raw):
        from .paragraph_clause_bridge_rc4 import validate_context
        validate_context(snapshot)
    inherited=collect_scopes(scopes,ids,c,selected,INHERITABLE)
    times={}; ends={}; prior={}; ancestors={}; plan=[]; touched=[]; by_step=defaultdict(list)
    field_witnesses={}
    for step in raw:
        i=step["id"]; p="step."+i
        shaped=dict(step); lexical={}; linguistic=None
        if "clause" in shaped or "command_clause" in shaped:
            from .paragraph_clause_bridge_rc4 import bind
            command="command_clause" in shaped
            f="command_clause" if command else "clause"
            lexical,linguistic=bind(shaped.pop(f),snapshot,c,p+".clause",
                                   mode="directive" if command else "explicit_present_template")
            shaped.update(lexical)
        d,witness=resolve_fields(shaped,inherited.get(i,{}),c,INHERITABLE)
        if lexical:
            req(all(d.get(k)==v for k,v in lexical.items()),"scope cannot silently replace a parsed Sanskrit role")
        field_witnesses[i]=witness
        req(not ("at" in d and "schedule" in d),"time and schedule both supplied; specify only one")
        at_expr=d.get("at")
        if at_expr is None and "schedule" not in d:
            raise Clarify(p+".at","time",[],"Specify an explicit time or anchor and revise the request.")
        after=d.get("after",[]); needs=d.get("needs",[])
        req(seq(after) and seq(needs),"invalid dependencies")
        deps=set(after+needs)
        retry=d.get("retry")
        comp=d.get("compensate")
        if comp is not None:
            comp=normalize_compensation(comp,i,ends)
            deps.update((comp["if_failed"],comp["undo"]))
            req(not (set(needs)&{comp["if_failed"],comp["undo"]}),
                "recovery trigger and undo must not be success dependencies")
        def schedule_instant(expr, choice, key, reference, named_events, prior_times):
            expr=choice.choice(expr,key,"time")
            if isinstance(expr,dict) and isinstance(expr.get("anchor"),dict) and "step" in expr["anchor"]:
                anchor=expr["anchor"]["step"]
                req(ident(anchor),"invalid step anchor")
                req(anchor in prior_times,"unknown/unordered/recurrent time-anchor dependency: "+key)
                deps.add(anchor)
            return instant(expr,choice,key,reference,named_events,prior_times)
        guard_spec=c.choice(d.get("guard"),p+".guard","condition scope")
        guard,outcome_guard=prepare_guard(guard_spec,c,p+".guard",facts,ends,needs,deps)
        schedule_limits={}
        if "schedule" in d:
            ts=resolve_schedule(d["schedule"],instant=schedule_instant,choice=c,key=p+".schedule",clock=clock,events=events,times=times,limits=schedule_limits)
        else:
            ts=[schedule_instant(at_expr,c,p+".at",clock,events,times)]
        obj_expr=c.choice(d["object"],p+".object.expr","reference")
        completed_from=None
        if isinstance(obj_expr,dict) and "completed_from" in obj_expr:
            shape(obj_expr,{"completed_from"},{"completed_from","subset"})
            completed_from=obj_expr["completed_from"]
            req(ident(completed_from) and completed_from in prior,"successful group requires an earlier planned step")
            deps.add(completed_from)
            obj_expr={"group_from":completed_from,**({"subset":obj_expr["subset"]} if "subset" in obj_expr else {})}
        if "window" in d:
            w=c.choice(d["window"],p+".window","time and scope")
            shape(w,{"start","end"})
            a=schedule_instant(w["start"],c,p+".window.start",clock,events,times)
            b=schedule_instant(w["end"],c,p+".window.end",clock,events,times)
            req(a<b and all(rule("fits_window",at=t,start=a,end=b) for t in ts),"empty or violated half-open time window: "+i)
        else:
            a=b=None
        if "deadline" in d:
            cutoff=schedule_instant(d["deadline"],c,p+".deadline",clock,events,times)
            b=cutoff if b is None else min(b,cutoff)
            req((a is None or a<b) and all(t<b for t in ts),"step violates exclusive deadline: "+i)
        req(deps<=ends.keys(),"forward/unknown dependency or cycle: "+i)
        ancestors[i]=deps|set().union(*(ancestors[x] for x in deps))
        req(bool(ts) and all(rule("allowed_snapshot",target=t>=clock,fresh=t<validity) for t in ts),"step outside trusted reference or validity period")
        req(all(rule("precedes",before=ends[x],after=min(ts)) for x in deps),"time violates declared dependency or reserved retry horizon: "+i)
        retries=[]
        for t in ts:
            limit=min(validity,b if b is not None else validity,schedule_limits.get("end",validity)+1)
            r=normalize_retry(retry,t,limit) if retry is not None else None
            retries.append(r)
        slots_by_occurrence=[r["attempt_times"] if r else [t] for t,r in zip(ts,retries)]
        req(all(rule("retry_slot_separated",last=slots_by_occurrence[j][-1],next_at=ts[j+1]) for j in range(len(ts)-1)),
            "retry slots overlap the next occurrence")
        if len(ts)==1:
            times[i]=ts[0]
        ends[i]=slots_by_occurrence[-1][-1]
        # An explicit any policy depends on independently known action roles;
        # other selectors continue to ask for object identity before action roles.
        selecting_any=isinstance(obj_expr,dict) and obj_expr.get("quantifier")=="any"
        eligible=None
        selection_witness=None
        if selecting_any:
            req(ident(obj_expr.get("type")),"any selection requires an object type")
        else:
            objs=refs(obj_expr,snapshot["objects"],c,p+".object",prior)
        actor=c.choice(d.get("actor"),p+".actor.expr","actor")
        if actor is None:
            actor=c.select(p+".actor","actor",snapshot["people"],"Who is responsible for this step?")
        req(actor in snapshot["people"],"actor not in participant registry")
        verb=c.choice(d["verb"],p+".verb","action")
        to=c.choice(d.get("recipient"),p+".recipient.expr","recipient")
        req(ident(verb),"invalid verb")
        if selecting_any:
            type_name=obj_expr["type"]
            try: any_effect=snapshot["types"][type_name]["operations"][verb]["effect"]
            except (KeyError,TypeError) as e:raise ValueError("verb unavailable for selected type") from e
            req("expected_effect" not in d or d["expected_effect"]==any_effect,
                "catalog effect differs from the explicitly requested effect")
            if any_effect!="observe" and to is None:
                to=c.select(p+".recipient","recipient",[u for u in snapshot["people"] if u!=actor],"Who receives it?")
            eligible=_frozen_eligible(snapshot,type_name,actor,verb,to,linguistic)
            objs=refs(obj_expr,snapshot["objects"],c,p+".object",prior,eligible)
            selection_witness={"kind":"any","policy":obj_expr.get("policy",answers.get(p+".object.policy")),
                               "eligibility":"frozen typed grant and current snapshot custody",
                               "eligible":eligible,"selected":objs}
        elif isinstance(obj_expr,dict) and obj_expr.get("quantifier")=="exactly":
            selection_witness={"kind":"exactly","count":obj_expr["count"],"selected":objs}
        prior[i]=objs
        for oid in objs:
            o=snapshot["objects"][oid]
            try: effect=snapshot["types"][o["type"]]["operations"][verb]["effect"]
            except (KeyError,TypeError) as e:raise ValueError("verb unavailable for selected object") from e
            req("expected_effect" not in d or d["expected_effect"]==effect,
                "catalog effect differs from the explicitly requested effect")
            if linguistic:
                from .paragraph_clause_bridge_rc4 import effect_matches
                req(effect_matches(linguistic,effect),"declared effect is incompatible with the Sanskrit predicate")
            recipient=to
            if effect!="observe" and recipient is None:
                recipient=c.select(p+".recipient","recipient",[u for u in snapshot["people"] if u!=actor],"Who receives it?")
            for occurrence,(t,r,slots) in enumerate(zip(ts,retries,slots_by_occurrence),1):
                act=dict(id=i,at=t,start=a,end=b,after=sorted(deps),needs=sorted(needs),actor=actor,verb=verb,
                         object=oid,recipient=recipient,effect=effect,guard=guard,
                         occurrence=occurrence,schedule_count=len(ts),retry=r,compensate=comp,completed_from=completed_from,
                         outcome_guard=outcome_guard,linguistic=linguistic,selection=selection_witness)
                if comp:
                    undo=by_step[comp["undo"]]
                    trigger=by_step[comp["if_failed"]]
                    req(len(objs)==len(ts)==len(undo)==len(trigger)==1 and retry is None,
                        "compensation and affected steps need single actions; compensation itself is not retried")
                    req(completed_from is None,"compensation cannot depend on a dynamic group filter")
                    previous=undo[0]
                    req(not previous["compensate"] and not trigger[0]["compensate"] and
                        rule("inverse_transfer",original=previous["effect"]=="transfer", reversal=effect=="transfer",
                             same_object=previous["object"]==oid,
                             reversed_roles=(previous["recipient"],previous["actor"])==(actor,recipient)),
                        "compensation must explicitly reverse the same original transfer")
                reads,writes=footprint(act)
                for prev,prev_slots in touched:
                    p_reads,p_writes=footprint(prev)
                    if prev["id"]!=i and set(prev_slots)&set(slots) and prev["id"] not in ancestors[i] and rule(
                        "footprints_conflict",read_write=bool(reads&p_writes or writes&p_reads),write_write=bool(writes&p_writes)):
                        raise Clarify(p+".order","ordering",[],"Specify nonconflicting times or an explicit order for "+prev["id"]+" and "+i+".")
                touched.append((act,slots));plan.append(act);by_step[i].append(act)
                req(len(plan)<=256,"too many steps after schedule or quantifier expansion")
    failures=snapshot.get("failures",[])
    req(isinstance(failures,list) and len(failures)<=128,"invalid transient failure fixture")
    stamps={(a["id"],a["object"],a["occurrence"],n,t) for a,timeslots in touched for n,t in enumerate(timeslots,1)}
    checked=set()
    for failure in failures:
        req(isinstance(failure,list) and len(failure)==5 and all(ident(x) for x in failure[:2]) and
            all(type(x) is int for x in failure[2:]),"invalid timestamped transient failure")
        key=tuple(failure)
        req(key in stamps and key not in checked,"failure stamp must identify a unique planned attempt")
        checked.add(key)
    req(c.used==set(answers),"unused or conflicting clarification")
    focus_witnesses=[]
    for sid,axis in focus_contracts.items():
        anchor=by_step[sid][0]
        for other in plan:
            req(rule("exclusive_focus_allows",axis=axis,same_effect=other["effect"]==anchor["effect"],
                     same_actor=other["actor"]==anchor["actor"],same_object=other["object"]==anchor["object"]),
                "exclusive "+axis+" focus conflicts with step "+other["id"])
        focus_witnesses.append(dict(step=sid,axis=axis,actor=anchor["actor"],object=anchor["object"],
                                    verb=anchor["verb"],effect=anchor["effect"],domain="current reviewed paragraph"))
    # Reuse the RC3 catalog, object, role and grant validation on every resolved native step.
    native_steps=[]
    for x in plan:
        s={k:x[k] for k in ("actor","verb","object")}
        if x["recipient"] is not None:s["recipient"]=x["recipient"]
        native_steps.append(s)
    typed_review(dict(schema=TYPED,task=task["task"],types=snapshot["types"],objects=snapshot["objects"],
                      people=snapshot["people"],steps=native_steps,grants=snapshot["grants"],answers={}))
    plan.sort(key=lambda x:(x["at"],ids.index(x["id"]),x["object"]))
    return dict(state="ready",schema=SCHEMA,task=task["task"],source_digest=digest(task),snapshot_digest=digest(snapshot),tzdata=TZDATA_VERSION,
                answers=deepcopy(answers),clarifications=c.trace,field_witnesses=field_witnesses,steps=plan,
                **({"focus_witnesses":focus_witnesses} if focus_witnesses else {}))

def footprint(step):
    """Closed footprint for the frozen typed simulator, not an external transport."""
    reads={step["object"]};writes=set()
    if step["effect"]!="observe":
        writes.add(step["object"])
    if step.get("linguistic"):
        tool=step["linguistic"]["resolved_context"].get("instrument")
        if tool is not None:reads.add(tool)
    return reads,writes

def review(task,snapshot,answers=None):
    """No effects. A ready plan binds the paragraph, answers, and trusted snapshot."""
    try:
        return _review(task,snapshot,{} if answers is None else answers)
    except Clarify as e:
        return e.data

def approval(role,plan,actor=None):
    req(role in ("policy","actor"),"invalid proof role")
    return ["SCL RC4 paragraph approval",role,actor,plan]

def execute(task,snapshot,answers,proofs,owner_keys,authority):
    p=review(task,snapshot,answers)
    req(p["state"]=="ready","unresolved paragraph")
    shape(proofs,{"policy","actors"})
    actors={s["actor"] for s in p["steps"]}
    req(isinstance(proofs["actors"],dict) and actors==set(proofs["actors"]),"all acting participants must approve")
    req(signature_ok(authority,approval("policy",p),proofs["policy"]),"invalid policy approval")
    req(all(a in owner_keys and signature_ok(owner_keys[a],approval("actor",p,a),proofs["actors"][a]) for a in actors),"invalid participant approval")
    from .paragraph_recovery_rc4 import retry_allowed,compensation_ready
    objects=deepcopy(snapshot["objects"]); events=[]; results=defaultdict(list)
    member_results=defaultdict(list); last_writer={}; step_sizes=defaultdict(int); member_sizes=defaultdict(int)
    for x in p["steps"]:
        step_sizes[x["id"]]+=1
        member_sizes[x["id"],x["object"]]+=1
    failures={tuple(x) for x in snapshot.get("failures",[])}
    queue=[(s["at"],j,1) for j,s in enumerate(p["steps"])]
    heapq.heapify(queue)
    while queue:
        now,j,attempt=heapq.heappop(queue)
        s=p["steps"][j];comp=s["compensate"]
        oid=s["object"];actor=s["actor"];to=s["recipient"];verb=s["verb"]
        o=objects[oid];holders=o["holders"]
        required=all(rule("required_status",needs=True,complete=len(results[dep])==step_sizes[dep] and
                          all(v=="completed" for v in results[dep])) for dep in s["needs"])
        status,evidence="completed",None
        stamp=(s["id"],oid,s["occurrence"],attempt,now)
        if not required:
            status="blocked"
        elif s["guard"]=="skip":
            status="skipped"
        elif comp and (not compensation_ready(comp,results) or last_writer.get(oid)!=comp["undo"]):
            status="skipped"
        elif s["completed_from"] is not None:
            src=(s["completed_from"],oid)
            req(len(member_results[src])==member_sizes[src],"group member outcome not yet terminal")
            if not rule("include_completed_member",terminal=True,success=bool(member_results[src]) and all(
                    v=="completed" for v in member_results[src])):
                status="skipped"
        if status=="completed" and s["outcome_guard"] is not None and not _runtime_guard(s["outcome_guard"],results,step_sizes):
            status="skipped"
        if status=="completed" and s["linguistic"] is not None:
            from .paragraph_clause_bridge_rc4 import effect_context_allowed
            if not effect_context_allowed(s,snapshot,objects):
                status="denied"
        if status=="completed" and not rule("allowed_action",grant=[actor,verb,oid,to] in snapshot["grants"],holding=actor in holders,approved=True):
            status="denied"
        elif status=="completed" and stamp in failures:
            status="failed_before_effect"
        elif status=="completed":
            ops=snapshot["types"][o["type"]]["operations"][verb]
            evidence={k:deepcopy(o["state"][k]) for k in ops["evidence"]}
            o["holders"]=apply_custody(s["effect"],holders,to)
            if s["effect"]!="observe":last_writer[oid]=s["id"]
        r=s["retry"]
        again=bool(r and retry_allowed(r,attempt,status,stamp if stamp in failures else None,stamp))
        if again:
            heapq.heappush(queue,(r["attempt_times"][attempt],j,attempt+1))
        else:
            results[s["id"]].append(status)
            member_results[s["id"],oid].append(status)
        event=dict(id=s["id"],object=oid,at=now,status=status,evidence=evidence)
        if s["schedule_count"]>1 or r or comp or status=="failed_before_effect":
            event.update(occurrence=s["occurrence"],attempt=attempt,terminal=not again)
        events.append(event)
    # Only a projection and final-state digest leave the simulator, not the full input registry.
    return dict(schema=SCHEMA,plan_digest=digest(p),events=events,final_digest=digest(objects),proofs=deepcopy(proofs))

def replay(record,task,snapshot,answers,owner_keys,authority):
    try:
        return canonical(record)==canonical(execute(task,snapshot,answers,record["proofs"],owner_keys,authority))
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError):
        return False

def parse_paragraph(source):
    """Decode a native SCL paragraph block to the stable structured wire form."""
    import re
    from .language import parse, tokenize
    req(isinstance(source,str) and len(source)<=50000,"paragraph source too long")
    depth=0
    for token in tokenize(source):
        if token=="(":depth+=1
        if token==")":depth-=1
        req(0<=depth<=20,"paragraph nesting limit or malformed syntax")
    req(depth==0,"unbalanced paragraph")
    root=parse(source)
    req(isinstance(root,tuple) and len(root)>=3 and root[0]=="pariccheda" and ident(root[1]),"expected (pariccheda id ...)")
    mapping={"kartā":"actor","kriyā":"verb","kriyāphala":"expected_effect","avadhāraṇa":"exclusive_focus","karma":"object","sampradāna":"recipient","kāla":"at",
             "avadhi":"window","antima":"deadline","śarta":"guard","paścāt":"after","apekṣā":"needs","apavāda":"override",
             "kālakrama":"schedule","punarprayatna":"retry","pratikriyā":"compensate","vākyam":"clause","ājñā":"command_clause"}
    def value(x):
        if isinstance(x,str):
            if x=="satya":return True
            if x=="asatya":return False
            if re.fullmatch(r"-?\d{1,10}",x):return int(x)
            return x
        req(isinstance(x,tuple) and x,"bad paragraph expression")
        h,*a=x
        if h=="vikalpa":
            return {"choose":[value(v) for v in a]}
        if h=="sūcī":
            return [value(v) for v in a]
        if h=="deśakāla" and len(a)==2:
            return dict(local=value(a[0]),zone=value(a[1]))
        if h=="dināntara" and len(a)==3:
            return dict(calendar_days=value(a[0]),clock=value(a[1]),zone=value(a[2]))
        if h=="kālāntara" and len(a)==2:
            return dict(offset_s=value(a[0]),anchor=value(a[1]))
        if h=="ghaṭanā" and len(a)==1:return {"event":value(a[0])}
        if h=="padasamaya" and len(a)==1:return {"step":value(a[0])}
        if h=="sīmā" and len(a)==2:return dict(start=value(a[0]),end=value(a[1]))
        if h=="satyaśarta" and len(a)==2:return {"fact":value(a[0]),"is":value(a[1])}
        if h=="siddhiśarta" and len(a)==2:return {"completed_step":value(a[0]),"is":value(a[1])}
        if h=="sarvaśarta" and a:return {"all":[value(x) for x in a]}
        if h=="ekāpiśarta" and a:return {"any":[value(x) for x in a]}
        if h=="viparītaśarta" and len(a)==1:return {"not":value(a[0])}
        if h=="niyatasaṃkhyā" and len(a) in (2,3):
            return {"type":value(a[0]),"quantifier":"exactly","count":value(a[1]),
                    **({"ids":value(a[2])} if len(a)==3 else {})}
        if h=="yathāyogyam" and len(a) in (1,2):
            return {"type":value(a[0]),"quantifier":"any",**({"policy":value(a[1])} if len(a)==2 else {})}
        if h=="tad" and len(a)==1:return {"same_as":value(a[0])}
        if h=="samūha" and a:return {"group":[value(x) for x in a]}
        if h=="tatsamūha" and len(a) in (1,2):
            return {"group_from":value(a[0]),**({"subset":value(a[1])} if len(a)==2 else {})}
        if h=="siddhasamūha" and len(a) in (1,2):
            return {"completed_from":value(a[0]),**({"subset":value(a[1])} if len(a)==2 else {})}
        if h=="samūhavikalpa" and len(a)==2:
            g=value(a[0])
            req(isinstance(g,dict) and ({"group","group_from"} & g.keys()),"expected group expression")
            return {**g,"quantifier":value(a[1])}
        if h=="parimāṇa" and len(a)==2 and all(isinstance(v,str) for v in a):
            return {"kind":"quantity","value":a[0],"unit":a[1]}
        if h=="parimāṇaśarta" and len(a) in (3,4):
            return {"fact":value(a[0]),"op":value(a[1]),"threshold":value(a[2]),
                    **({"tolerance":value(a[3])} if len(a)==4 else {})}
        if h=="āvṛtti" and len(a) in (3,4):
            key="every_s" if len(a)==3 else "every_days"
            return {"start":value(a[0]),"recurrence":{"count":value(a[1]),key:value(a[2]),
                     **({"zone":value(a[3])} if len(a)==4 else {})}}
        if h=="kālasīmā" and len(a) in (2,3):
            out={"window":{"start":value(a[0]),"end":value(a[1])}}
            if len(a)==3:
                x=value(a[2])
                if x in ("earliest","latest"):out["pick"]=x
                elif isinstance(x,list):out["options"]=x
                else:out["at"]=x
            return out
        if h=="punar" and len(a)==2:
            return {"max_attempts":value(a[0]),"delay_seconds":value(a[1])}
        if h=="nivartana" and len(a)==2:
            return {"if_failed":value(a[0]),"undo":value(a[1])}
        if h=="prakāra" and len(a)==2:
            return {"type":value(a[0]),"quantifier":value(a[1])}
        raise ValueError("unsupported native paragraph form: "+str(h))
    def exceptions(forms, *, scoped=False):
        normal=[]; extra={}; excluded=[]
        for f in forms:
            if isinstance(f,tuple) and f and f[0]=="niṣedha":
                req(len(f)>=3 and ident(f[1]) and all(isinstance(v,str) and v in mapping for v in f[2:]),
                    "named exception requires a scope and inherited fields")
                excluded.append({"scope":f[1],"fields":[mapping[v] for v in f[2:]]})
            elif scoped and isinstance(f,tuple) and f and f[0]=="mātṛ":
                req(len(f)==2 and ident(f[1]) and "parent" not in extra,"invalid parent scope")
                extra["parent"]=f[1]
            elif scoped and isinstance(f,tuple) and f and f[0]=="anuvṛtti":
                req("carry" not in extra and all(isinstance(v,str) and v in mapping for v in f[1:]),"invalid selective carry")
                extra["carry"]=[mapping[v] for v in f[1:]]
            else:normal.append(f)
        if excluded:extra["except"]=excluded
        return normal,extra
    def fields(forms):
        d={}
        for f in forms:
            req(isinstance(f,tuple) and len(f)>=2 and isinstance(f[0],str) and f[0] in mapping,"unknown native paragraph field")
            field=mapping[f[0]]
            req(field not in d,"duplicate paragraph field")
            if field in ("after","needs","override"):
                d[field]=[mapping.get(v,v) if field=="override" else v for v in f[1:]]
            else:
                req(len(f)==2,"one value expected")
                d[field]=value(f[1])
        return d
    task={"schema":SCHEMA,"task":root[1],"steps":[],"scopes":[]}
    for node in root[2:]:
        req(isinstance(node,tuple) and len(node)>=3 and ident(node[1]),"invalid paragraph statement")
        if node[0]=="pada":
            normal,extra=exceptions(node[2:])
            task["steps"].append({"id":node[1],**fields(normal),**extra})
        elif node[0]=="vyāpti":
            req(isinstance(node[2],tuple) and len(node[2])==2 and node[2][0]=="lakṣya","scope needs explicit targets")
            normal,extra=exceptions(node[3:],scoped=True)
            task["scopes"].append(dict(id=node[1],targets=value(node[2][1]),set=fields(normal),**extra))
        else:
            raise ValueError("expected action or scope")
    return task

def review_proposals(source,candidates,snapshot,*,selected=None,answers=None):
    """Review a human/model supplied list of translations; never infers or executes."""
    req(isinstance(source,str) and 0<len(source)<=20000,"invalid original prose")
    req(isinstance(candidates,dict) and 1<=len(candidates)<=8 and all(ident(k) for k in candidates),
        "one to eight separately labelled paragraph proposals required")
    for task in candidates.values():
        shape(task,{"schema","task","steps","scopes"})
        req(task["schema"]==SCHEMA,"unsupported proposal schema")
    if selected is None:
        req(not answers,"select a paragraph proposal before applying its clarifications")
        return dict(state="review_proposals",source=source,prose_digest=digest(source),
                    candidates=deepcopy(candidates),question="Which proposal expresses the original instruction? Reject all if none do.")
    req(ident(selected) and selected in candidates,"explicit proposal choice required")
    bound=deepcopy(candidates[selected])
    bound["provenance"]=dict(prose_digest=digest(source),alternatives_digest=digest(candidates),selected=selected)
    return dict(paragraph=bound,review=review(bound,snapshot,answers))
