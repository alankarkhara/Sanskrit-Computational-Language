"""RC6-C1 finite controlled clause review. No execution or authorization.

Pāṇinian-inspired role names are SCL mappings, not claims of new sutra implementations.
The explicit input is a closed structured grammar; the English front end is a bounded adapter.
"""
from dataclasses import dataclass, asdict
from copy import deepcopy
from datetime import datetime
from itertools import product
import re
from rc6.review import fingerprint, label_safe, norm

PROFILE = "rc6-clause-c1"
MAX_CANDIDATES = 4096
ROLES = ("karta", "karman", "sampradana", "karana", "apadana", "adhikarana")
# SCL signatures, not exhaustive verb valencies of Sanskrit.
# Each verb sense declares a class and exact permitted role types.
PREDICATES = {
    "review": ("action", {"karta":"person", "karman":"document"}),
    "read": ("action", {"karta":"person", "karman":"document"}),
    "draft": ("action", {"karta":"person", "karman":"document"}),
    "update": ("action", {"karta":"person", "karman":"document"}),
    "email": ("action", {"karta":"person", "karman":"document", "sampradana":"person"}),
    "share": ("action", {"karta":"person", "karman":"document", "sampradana":"person"}),
    "transfer": ("action", {"karta":"person", "karman":"document", "sampradana":"person"}),
    "move": ("action", {"karta":"person", "karman":"document", "apadana":"location", "adhikarana":"location"}),
    "write_with": ("action", {"karta":"person", "karman":"document", "karana":"instrument"}),
    "confidential": ("state", {"karman":"document"}),
    "available": ("state", {"karman":"document"}),
    "own": ("relation", {"karta":"person", "karman":"document"}),
    "located": ("relation", {"karman":"document", "adhikarana":"location"}),
}
LEXICON = {key:(key,) for key in PREDICATES}
LEXICON["send"] = ("email", "share", "transfer")
TYPES = frozenset(t for _, sig in PREDICATES.values() for t in sig.values())
FIELDS = frozenset(("speech_act","predicate","roles","polarity","modality","quantifiers","time","guard"))
@dataclass(frozen=True)
class Entity:
    key: str
    kind: str
    aliases: tuple[str,...]
    provenance: str

def _result(source, status, *, reason=None, candidates=(), question=None):
    return dict(profile=PROFILE, source=source, status=status, reason=reason,
                candidates=list(candidates), question=question, authorized=False, executed=False)

def _timestamp(value):
    if not isinstance(value,str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)",value):
        return False
    try:
        return datetime.fromisoformat(value.replace("Z","+00:00")).utcoffset() is not None
    except ValueError:
        return False

def _validate_frame(frame):
    if not isinstance(frame,dict) or set(frame)!=FIELDS:
        return "closed_clause_fields"
    if frame["speech_act"] not in ("assert","request","question") or frame["polarity"] not in ("positive","negative"):
        return "speech_act_or_polarity"
    if frame["modality"] not in ("actual","must","may","can"):
        return "modality"
    if not isinstance(frame["predicate"],str) or frame["predicate"] not in LEXICON:
        return "unknown_predicate"
    if not isinstance(frame["roles"],dict) or not all(k in ROLES and label_safe(v) for k,v in frame["roles"].items()):
        return "roles"
    qs=frame["quantifiers"]
    if not isinstance(qs,list) or len(qs)>6:
        return "quantifiers"
    qvars=set()
    for q in qs:
        if not isinstance(q,dict) or set(q)!={"kind","variable","type"} or q["kind"] not in ("forall","exists") or q["type"] not in TYPES:
            return "quantifier"
        if not isinstance(q["variable"],str) or not re.fullmatch(r"\$[a-z][a-z0-9_]*",q["variable"]) or q["variable"] in qvars:
            return "quantifier_variable"
        qvars.add(q["variable"])
    if {v for v in frame["roles"].values() if v.startswith("$")} != qvars:
        return "unbound_or_unused_variable"
    tm=frame["time"]
    if tm is not None and (not isinstance(tm,dict) or set(tm)!={"kind","value"} or tm["kind"] not in ("before","at","after") or not _timestamp(tm["value"])):
        return "time"
    gd=frame["guard"]
    if gd is not None and (not isinstance(gd,dict) or set(gd)!={"fact","when"} or not label_safe(gd["fact"]) or gd["when"] not in ("true","false")):
        return "guard"
    return None

def analyze_frame(frame, entities, *, session, snapshot, source=None):
    """Exhaustive finite product for the declared grammar and supplied catalog.
    Quantifiers are retained symbolically in explicit outer-to-inner order.
    No fact truth, authority, or real-world catalog completeness is inferred.
    """
    if source is None:
        source=frame
    try:
        err=_validate_frame(frame)
    except (TypeError,ValueError):
        err="malformed_frame"
    if err or not label_safe(session) or not label_safe(snapshot):
        return _result(source,"unsupported",reason=err or "invalid_context")
    frame=deepcopy(frame)
    source=deepcopy(source)
    entities=tuple(entities)
    if any(not isinstance(e,Entity) or e.kind not in TYPES or not isinstance(e.aliases,tuple) or not e.aliases
           or not all(label_safe(v) for v in (e.key,e.provenance,*e.aliases)) for e in entities) or len({e.key for e in entities})!=len(entities):
        return _result(source,"needs_evidence",reason="invalid_catalog")
    qs={q["variable"]:q["type"] for q in frame["quantifiers"]}
    candidates=[]
    missing=False
    for sense in LEXICON[frame["predicate"]]:
        kind,sig=PREDICATES[sense]
        if set(frame["roles"])!=set(sig):
            continue
        if frame["speech_act"]=="request" and kind!="action":
            continue
        options=[]
        valid=True
        for role in sorted(sig):
            value=frame["roles"][role]
            if value.startswith("$"):
                if qs[value]!=sig[role]:
                    valid=False
                    break
                options.append([{"variable":value,"type":sig[role]}])
            else:
                choices=[{"id":e.key,"type":e.kind,"provenance":e.provenance} for e in sorted(entities,key=lambda x:x.key)
                         if e.kind==sig[role] and norm(value) in map(norm,e.aliases)]
                if not choices:
                    missing=True
                    valid=False
                    break
                options.append(choices)
        if not valid:
            continue
        count=1
        for op in options: count*=len(op)
        if len(candidates)+count>MAX_CANDIDATES:
            return _result(source,"unsupported",reason="candidate_limit_no_truncation")
        for combo in product(*options):
            meaning={k:frame[k] for k in ("speech_act","polarity","modality","quantifiers","time","guard")}
            meaning.update(predicate=sense,predicate_kind=kind,roles=dict(zip(sorted(sig),combo)))
            candidates.append({"id":fingerprint(meaning),"meaning":meaning})
    if missing:
        return _result(source,"needs_evidence",reason="unbound_reference")
    if not candidates:
        return _result(source,"inconsistent",reason="predicate_role_or_type_mismatch")
    candidates.sort(key=lambda c:c["id"])
    if len(candidates)==1:
        return _result(source,"represented",candidates=candidates)
    qid=fingerprint([PROFILE,session,snapshot,source,frame,[asdict(e) for e in sorted(entities,key=lambda e:e.key)],candidates])
    return _result(source,"needs_confirmation",candidates=candidates,question={"id":qid,"options":[c["id"] for c in candidates]})

def resolve_frame(frame, entities, *, session, snapshot, receipt, trusted_receipt_lookup, source=None):
    """Only the host-owned, requester-authenticated receipt store may narrow."""
    out=analyze_frame(frame,entities,session=session,snapshot=snapshot,source=source)
    if out["status"]!="needs_confirmation" or receipt is None:
        return out
    selected=trusted_receipt_lookup(receipt,session,snapshot,out["question"]["id"])
    for c in out["candidates"]:
        if isinstance(selected,str) and selected==c["id"]:
            return dict(out,status="confirmed",candidates=[c],question=None)
    return dict(out,reason="no_current_verified_confirmation")

# Explicit case-sensitive structural words are recognized only in full clauses.
# Slot restrictions exclude coordination, anaphora, quantifiers and modifiers.
_RESERVED=r"(?:and|or|then|if|unless|when|before|after|at|to|from|with|using|in|not|now|all|each|every|some|any|the|a|an|it|he|she|they|them|his|her|their|latest|previous|newest|older|only|must|may|can|will|is|are|does|do|please|for|by|except|without|of|as|again|today|tomorrow|yesterday|here|there)"
_WORD=rf"(?!{_RESERVED}\b)[A-Za-z][A-Za-z0-9_-]*"
_N=rf"{_WORD}(?: {_WORD}){{0,3}}"
_PATTERNS=[
    (re.compile(rf"(?P<karta>{_N}) (?P<verb>reviews|reads|drafts|updates|owns) the (?P<karman>{_N})\.",re.I), "assert"),
    (re.compile(rf"(?P<karta>{_N}) (?P<verb>emails|shares|sends|transfers) the (?P<karman>{_N}) to (?P<sampradana>{_N})\.",re.I), "assert"),
    (re.compile(rf"The (?P<karman>{_N}) is (?P<neg>not )?(?P<verb>confidential|available)\.",re.I), "assert"),
    (re.compile(rf"(?P<karta>{_N}) (?P<modal>must|may|can) (?P<neg>not )?(?P<verb>review|read|draft|update) the (?P<karman>{_N})\.",re.I), "assert"),
]
_VERBS={"reviews":"review","reads":"read","drafts":"draft","updates":"update","owns":"own","emails":"email","shares":"share","sends":"send","transfers":"transfer"}
def parse_english(source):
    if not isinstance(source,str) or len(source)>4096 or not source.isascii():
        return None
    matches=[]
    for pattern,act in _PATTERNS:
        m=pattern.fullmatch(source)
        if m:
            f=m.groupdict()
            if f.get("neg") and (f.get("modal") or "").lower() in ("may","can"):
                return None  # negation/modal scope not uniquely assigned by this adapter
            v=f["verb"].lower()
            matches.append(dict(speech_act=act,predicate=_VERBS.get(v,v),roles={k:f[k] for k in ROLES if f.get(k)},polarity="negative" if f.get("neg") else "positive",
                                modality=(f.get("modal") or "actual").lower(),quantifiers=[],time=None,guard=None))
    return matches[0] if len(matches)==1 else None

def analyze_english(source, entities, *, session, snapshot):
    frame=parse_english(source)
    if frame is None:
        return _result(source,"unsupported",reason="outside_controlled_english")
    return analyze_frame(frame,entities,session=session,snapshot=snapshot,source=source)

# Opt-in IAST role-tagged surface syntax. Unlike the English adapter, scope
# is made explicit by construction. This is not a replacement for RC5 syntax.
IAST_ROLES={"kartā":"karta","karman":"karman","sampradāna":"sampradana",
            "karaṇa":"karana","apādāna":"apadana","adhikaraṇa":"adhikarana"}
def _no_duplicates(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError("duplicate key")
        out[k]=v
    return out

def parse_scl(source):
    import json
    if not isinstance(source,str) or len(source)>4096:
        return None
    m=re.match(r"SCL-C1 (assert|request|question) (actual|must|may|can) (positive|negative) ([a-z_]+) \(",source)
    if not m: return None
    speech,modality,polarity,predicate=m.groups()
    pos=m.end(); roles={}; decoder=json.JSONDecoder(object_pairs_hook=_no_duplicates)
    try:
        while True:
            role=re.match(r"(kartā|karman|sampradāna|karaṇa|apādāna|adhikaraṇa)=",source[pos:])
            if not role: return None
            key=IAST_ROLES[role[1]]
            if key in roles: return None
            pos+=role.end()
            val,pos=decoder.raw_decode(source,pos)
            if not isinstance(val,str): return None
            roles[key]=val
            if source[pos:pos+2]=="; ": pos+=2
            elif source[pos:pos+1]==")": pos+=1; break
            else: return None
        extra={}
        for key in ("quantifiers","time","guard"):
            marker=" "+key+"="
            if not source.startswith(marker,pos): return None
            val,pos=decoder.raw_decode(source,pos+len(marker))
            extra[key]=val
        if pos!=len(source): return None
        frame=dict(speech_act=speech,modality=modality,polarity=polarity,predicate=predicate,roles=roles,**extra)
        return None if _validate_frame(frame) else frame
    except (ValueError,TypeError,RecursionError):
        return None

def render_scl(frame):
    import json
    if _validate_frame(frame): raise ValueError("invalid clause frame")
    encode=lambda v:json.dumps(v,ensure_ascii=False,separators=(",",":"),sort_keys=True)
    roles="; ".join(tag+"="+encode(frame["roles"][role]) for tag,role in IAST_ROLES.items() if role in frame["roles"])
    return "SCL-C1 "+" ".join(frame[k] for k in ("speech_act","modality","polarity","predicate"))+" ("+roles+")"+"".join(" "+k+"="+encode(frame[k]) for k in ("quantifiers","time","guard"))

def analyze_scl(source, entities, *, session, snapshot):
    frame=parse_scl(source)
    if frame is None: return _result(source,"unsupported",reason="outside_scl_c1_grammar")
    return analyze_frame(frame,entities,session=session,snapshot=snapshot,source=source)
