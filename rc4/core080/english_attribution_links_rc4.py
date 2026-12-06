"""Typed, source-aligned attribution links. This layer cannot grant authority."""
import argparse
from bisect import bisect_right
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re

from .clause_interpretation_rc4 import _quotes, span
from .english_chapter_review_rc4 import MAX_CHAPTER, review_chapter
from .english_scene_turns_rc4 import _named, _SCENE
from .english_speech_rc4 import _NAME

_ROLES=("speaker","addressee")
_PRONOUNS=frozenset("i me we us you he him she her they them it".split())
_DESC=r"(?i:the)\s+[a-z]+(?:\s+[a-z]+){0,3}"
_PRON=r"(?i:I|me|we|us|you|he|him|she|her|they|them|it)"
_PARTICIPANT=rf"(?:{_DESC}|{_PRON}|{_NAME})"
_REPORT=r"(?i:said|asked|replied|answered|murmured|whispered|cried|stated|added|shouted)"
_TRANS=r"(?i:told|warned|reminded|asked|reassured)"
_MANNER=r"(?i:softly|quietly|warmly|loudly|briefly|calmly)"
_TAIL=rf"(?:\s+{_MANNER})?"
_TO_PATTERNS=(
    rf"(?P<s>{_PARTICIPANT})\s+{_REPORT}\s+(?i:to)\s+(?P<o>{_PARTICIPANT}){_TAIL}",
    rf"{_REPORT}\s+(?P<s>{_PARTICIPANT})\s+(?i:to)\s+(?P<o>{_PARTICIPANT}){_TAIL}",
    rf"(?P<s>{_PARTICIPANT})\s+{_TRANS}\s+(?P<o>{_PARTICIPANT}){_TAIL}",
)
_PRE=tuple(re.compile(rf"^(?:(?i:then|now)\s+)?{p}\s*[:,]$") for p in _TO_PATTERNS)
_POST=tuple(re.compile(rf"^{p}\s*[,!.;]?$") for p in _TO_PATTERNS)
_BREAK=re.compile(r"\n[ \t\r]*\n")
_FRAME_STOP=re.compile(r"[!?;:\n]")
_BOUNDARY=r"(?:^|(?<=[.!?])\s+|(?<=\n)\s*)"
_DEFINE=(
    re.compile(rf"{_BOUNDARY}(?P<ref>{_DESC})\s+(?i:is|was)\s+(?P<name>{_NAME})\s*[.!]",re.M),
    re.compile(rf"{_BOUNDARY}(?P<name>{_NAME})\s+(?i:is|was)\s+(?P<ref>{_DESC})\s*[.!]",re.M),
    re.compile(rf"{_BOUNDARY}(?P<name>{_NAME}),\s*(?i:also known as)\s+(?P<ref>{_NAME})\s*,",re.M),
)
_MAX_DEFINITIONS=250


def _norm(s):
    return " ".join(re.findall(r"[^\W_]+",s.casefold()))


def _id(s):
    return f"{s['start']}:{s['end']}"


def _valid(source,p):
    return (isinstance(p,dict) and type(p.get("start")) is int and type(p.get("end")) is int
            and 0<=p["start"]<p["end"]<=len(source) and p.get("text")==source[p["start"]:p["end"]])


def _name(p):
    return _named(p) or bool(p and re.fullmatch(r"(?i:the)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}",p["text"]))


@dataclass(frozen=True)
class QuoteRole:
    role:str
    mention:dict
    witness:dict
    rule:str


@dataclass(frozen=True)
class RoleIdentity:
    mention:dict
    person:dict
    witness:dict
    rule:str
    supported:bool
    chain:tuple=()


def _inside(p,quoted,starts):
    if not quoted:return False
    j=bisect_right(starts,p["end"]-1)-1
    return j>=0 and quoted[j][1]>p["start"]


def _definitions(source,floor,a,quoted,starts):
    """Typed, explicit descriptions/aliases before the target in the same scene."""
    x=[]
    for pattern in _DEFINE:
        for m in pattern.finditer(source,floor,a):
            p=span(source,m.start("ref"),m.end("ref"))
            person=span(source,m.start("name"),m.end("name"))
            w=span(source,m.start(),m.end())
            if _inside(w,quoted,starts) or not _name(person):continue
            if _norm(p["text"]) in _PRONOUNS:continue
            if not re.fullmatch(_DESC,p["text"]) and not _name(p):continue
            x.append((p,person,w))
            if len(x)>_MAX_DEFINITIONS:
                raise ValueError("scene identity-definition budget exceeded")
    # An explicit alternative name, not arbitrary surname overlap, can
    # equate named nodes. Ambiguous mappings coexist instead of collapsing.
    return x


def _frame_edges(source,q,quoted):
    """Bounded adjacent frames with an overt recipient; no noun proximity."""
    a,b=q
    previous=max((y for _,y,_ in quoted if y<=a),default=0)
    following=min((x for x,_,_ in quoted if x>=b),default=len(source))
    prefixes=[]
    before=source[max(previous,a-300):a]
    points={max(previous,a-300)}
    points.update(max(previous,a-300)+m.end() for m in re.finditer(r"(?:[.!?;]\s+|\n[ \t\r]*\n)",before))
    for p in sorted(points,reverse=True):
        text=source[p:a].lstrip();p+=len(source[p:a])-len(text)
        text=text.rstrip()
        if text and not _BREAK.search(text):prefixes.append((p,text))
    tail=source[b:min(following,b+300)]
    pieces=[]
    if not re.match(r"^[ \t\r]*(?:\n[ \t\r]*\n)",tail):
        space=len(tail)-len(tail.lstrip())
        t=tail.lstrip()
        if t.startswith(","):
            stripped=t[1:].lstrip();space+=len(t)-len(stripped);t=stripped
        # Whitespace wrapping within the local tag is admissible. Do not
        # take prose beyond the first sentence or paragraph break.
        stops=list(re.finditer(r"[!?;](?=\s|$)|\.(?=\s|$)|\n[ \t\r]*\n",t))
        for m in stops:
            if re.search(r"\b(?:Mr|Mrs|Ms|Dr|Prof|St)\.$",t[:m.end()]):continue
            end=m.start() if m.group().startswith("\n") else m.end()
            pieces.append((b+space,t[:end]))
            break
        if not pieces and t.strip():pieces.append((b+space,t.strip()))
    out=[]
    for side,arm,pat in (("pre",prefixes,_PRE),("post",pieces,_POST)):
        if side=="post" and not (re.search(r'[,!?]$',source[a+1:b-1].rstrip()) or re.match(r"\s*,",tail)):
            continue
        for left,t in arm:
            if not t or _SCENE.search(t):continue
            m=next((x for p in pat if (x:=p.fullmatch(t))),None)
            if not m:continue
            w=span(source,left,left+len(t))
            for role,k in (("speaker","s"),("addressee","o")):
                p=span(source,left+m.start(k),left+m.end(k))
                if _norm(p["text"]) in _PRONOUNS or _name(p) or re.fullmatch(_DESC,p["text"]):
                    out.append(QuoteRole(role,p,w,"overt_"+side+"_reporting_frame"))
            break
    return out


def compose(source,roles,identities,blocked=()):
    """Join typed links by exact mention span, never by closest surface name."""
    if len(roles)>200 or len(identities)>850:raise ValueError("attribution graph budget exceeded")
    edges={role:{} for role in _ROLES}
    known={}
    for q in roles:
        if (q.role not in _ROLES or not all(_valid(source,x) for x in (q.mention,q.witness))
                or not q.witness["start"]<=q.mention["start"]<q.mention["end"]<=q.witness["end"]):
            raise ValueError("invalid role edge")
        edges[q.role].setdefault(_id(q.mention),q)
    for k in identities:
        if (not all(_valid(source,x) for x in (k.mention,k.person,k.witness)) or not _name(k.person)
                or not k.witness["start"]<=k.person["start"]<k.person["end"]<=k.witness["end"]):
            raise ValueError("invalid identity edge")
        previous=k.mention
        if len(k.chain)>6:raise ValueError("definition chain outside review budget")
        for step in k.chain:
            if not isinstance(step,dict) or not all(_valid(source,step.get(n)) for n in ("reference","person","evidence")):
                raise ValueError("invalid definition chain")
            r,n,w=(step[f] for f in ("reference","person","evidence"))
            if (_norm(previous["text"])!=_norm(r["text"]) or
                    not all(w["start"]<=p["start"]<p["end"]<=w["end"] for p in (r,n))):
                raise ValueError("disconnected definition chain")
            previous=n
        if k.chain and previous!=k.person:raise ValueError("definition chain terminal differs")
        known.setdefault(_id(k.mention),[]).append(k)
    results={}
    for role,mm in edges.items():
        paths=[];labels={};missing=[]
        for q in mm.values():
            linked=known.get(_id(q.mention),())
            if not any(x.supported for x in linked):missing.append(q.mention)
            for k in linked:
                path=dict(role=role,mention=q.mention,label=k.person,
                          role_evidence=q.witness,identity_evidence=k.witness,
                          role_rule=q.rule,identity_rule=k.rule,supported=k.supported,
                          definition_chain=list(k.chain))
                paths.append(path)
                if k.supported:labels.setdefault(_norm(k.person["text"]),k.person)
        if role in blocked:state="blocked"
        elif not mm:state="no_role_link"
        elif len(labels)>1:state="competing_identities"
        elif not labels:state="unresolved_identity"
        elif missing:state="partially_linked"
        else:state="supported_candidate"
        results[role]=dict(state=state,label=next(iter(labels.values())) if state=="supported_candidate" else None,
                           alternatives=list(labels.values()),role_mentions=[x.mention for x in mm.values()],
                           paths=paths,unmatched_mentions=missing,identity_verified=False)
    return results


def _explicit_paths(mention,definitions):
    """Follow only observed definition edges with bounded, noncyclic paths."""
    by={}
    for ref,name,witness in definitions:by.setdefault(_norm(ref["text"]),[]).append((ref,name,witness))
    paths=[]
    exhausted=False
    def visit(key,trail,seen):
        nonlocal exhausted
        if exhausted:return
        if len(paths)>=80 or len(trail)>=6:
            exhausted=True
            return
        for ref,name,witness in by.get(key,[]):
            if exhausted:return
            next_key=_norm(name["text"])
            hop=dict(reference=ref,person=name,evidence=witness)
            if next_key in seen:
                exhausted=True
                continue
            extended=(*trail,hop)
            if next_key in by:
                visit(next_key,extended,seen|{next_key})
            else:
                paths.append(RoleIdentity(mention,name,witness,"explicit_chapter_definition",True,extended))
    key=_norm(mention["text"])
    if key in by:visit(key,(),{key})
    return ([],True) if exhausted else (paths,key in by)


def _review_recommendations(original,joined):
    """Reuse named native decisions when the new graph supplies no conflict."""
    decisions={}
    for key in _ROLES:
        q=joined[key]; old=original["chapter"][key]; label=old.get("label")
        explicit_alias=bool(label and q["label"] and any(
            p["supported"] and p["definition_chain"] and _norm(p["mention"]["text"])==_norm(label["text"])
            and _norm(p["label"]["text"])==_norm(q["label"]["text"]) for p in q["paths"]))
        if label and ((not explicit_alias and any(_norm(x["text"])!=_norm(label["text"]) for x in q["alternatives"]))
                      or q["state"] in {"competing_identities","same_person_without_explicit_self_address",
                                        "identity_definition_cycle_or_budget","blocked","partially_linked"}):
            decisions[key]=dict(state="disagreement",label=None,legacy_label=label,identity_verified=False)
        elif q["label"]:
            decisions[key]=dict(state="supported_by_links",label=q["label"],identity_verified=False)
        elif label:
            decisions[key]=dict(state="native_candidate_retained",label=label,identity_verified=False)
        else:
            decisions[key]=dict(state=q["state"],label=None,identity_verified=False)
    return decisions


def _same_subject_with_recipient_suffix(source,native,roles):
    """Unpack a known whole tag, never dismiss an independent conflict."""
    if native["state"]!="ambiguous" or native.get("alternatives"):return False
    subjects=[x for x in roles if x.role=="speaker" and x.rule=="overt_post_reporting_frame"]
    recipients=[x for x in roles if x.role=="addressee" and x.rule=="overt_post_reporting_frame"]
    for s in subjects:
        for r in recipients:
            a,b=s.mention,r.mention
            if s.witness!=r.witness or not a["end"]<b["start"]:continue
            if _norm(source[a["end"]:b["start"]])!="to":continue
            evidence={_id(p) for p in native.get("evidence",[]) if _valid(source,p)}
            if evidence=={_id(a),f'{a["start"]}:{b["end"]}'}:return True
    return False


def review_links(source,target,excerpt,booknlp=None):
    original=review_chapter(source,target,excerpt,booknlp)
    a,b=target
    quotes,_=_quotes(source)
    starts=[x for x,_,_ in quotes]
    scoped=(a,b,True) in quotes and not _quotes(source[a+1:b-1])[0]
    floor=0
    for h in _SCENE.finditer(source,0,a):
        if not _inside(span(source,h.start(),h.end()),quotes,starts):floor=h.end()
    definitions=_definitions(source,floor,a,quotes,starts) if scoped else []
    roles=_frame_edges(source,target,quotes) if scoped else []
    if scoped:
        for view in original["windows"]:
            for x in view.get("source_role_anchors",[]):
                roles.append(QuoteRole(x["role"],x["mention"],x["witness"],x["rule"]))
            for w in view.get("reporting_witnesses",[]):
                roles.append(QuoteRole("speaker",w["subject"],w["frame"],w["kind"]))
                if w.get("recipient"):roles.append(QuoteRole("addressee",w["recipient"],w["frame"],"reporting_recipient"))
            for p in view.get("vocatives",[]):
                roles.append(QuoteRole("addressee",p,original["quote"],"overt_vocative"))
    # Native scene decisions remain an independent reference arm.
    blocked={role for role in _ROLES if original["chapter"][role]["state"] in {"blocked_scope","ambiguous"}}
    segmented_suffix=scoped and _same_subject_with_recipient_suffix(source,original["chapter"]["speaker"],roles)
    if segmented_suffix:
        blocked.discard("speaker")
        # Keep the independently tagged subject; remove only the redundant
        # native span that included its explicit recipient.
        pairs=[(x.mention,y.mention) for x in roles for y in roles
               if x.role=="speaker" and y.role=="addressee"
               and x.rule==y.rule=="overt_post_reporting_frame" and x.witness==y.witness
               and x.mention["end"]<y.mention["start"]
               and _norm(source[x.mention["end"]:y.mention["start"]])=="to"]
        roles=[x for x in roles if not (x.rule=="native_direct_speech_role" and x.role=="speaker"
               and any((x.mention["start"],x.mention["end"])==(s["start"],t["end"]) for s,t in pairs))]
    if not scoped:blocked.update(_ROLES)
    identities=[];unresolved_definitions=set()
    for q in roles:
        p=q.mention
        # Textual definitions take precedence over the surface alias label.
        paths,has_definition=_explicit_paths(p,definitions)
        identities.extend(paths)
        if has_definition and not paths:unresolved_definitions.add(q.role)
        if not has_definition and _name(p):
            identities.append(RoleIdentity(p,p,p,"named_participant_surface",True))
        ext=original["booknlp"]
        if q.role=="speaker" and ext and ext.get("mention")==p and _name(ext.get("label")):
            identities.append(RoleIdentity(p,ext["label"],ext["label"],"booknlp_advisory",False))
    joined=compose(source,roles,identities,blocked)
    for key in unresolved_definitions-blocked:
        joined[key].update(state="identity_definition_cycle_or_budget",label=None)
    # A naked same-person collision is not a recoverable addressee.
    s,t=(joined[k]["label"] for k in _ROLES)
    explicit_self=original["chapter"]["addressee"]["state"]=="chapter_explicit_self_address"
    if s and t and _norm(s["text"])==_norm(t["text"]) and not explicit_self:
        joined["addressee"].update(state="same_person_without_explicit_self_address",label=None)
    return dict(schema="scl.attribution-links.rc4/2",state="review_only",source_sha256=sha256(source.encode()).hexdigest(),
                quote=original["quote"],role_link_count=len({(x.role,_id(x.mention)) for x in roles}),
                roles=joined,recommendation=_review_recommendations(original,joined),base=original,
                normalizations=["separate_recipient_suffix"] if segmented_suffix else [],
                authority_inferred=False,executable_candidates=[])


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--quote",nargs=2,type=int,required=True)
    parser.add_argument("--excerpt",nargs=2,type=int,required=True)
    parser.add_argument("--booknlp-directory",type=Path)
    parser.add_argument("--booknlp-stem")
    a=parser.parse_args(argv)
    if bool(a.booknlp_directory)!=bool(a.booknlp_stem):parser.error("give both BookNLP directory and stem")
    try:
        with a.source.open(encoding="utf-8",newline="") as h:source=h.read(MAX_CHAPTER+1)
        provider=None
        if a.booknlp_directory:
            from .english_booknlp_bridge_rc4 import read_output
            provider=read_output(source,a.booknlp_directory,a.booknlp_stem)
        report=review_links(source,a.quote,a.excerpt,provider)
        print(json.dumps(report,ensure_ascii=False,indent=2))
    except (OSError,ValueError) as exc:
        parser.exit(2,str(exc)+"\n")
    return 0

if __name__=="__main__":raise SystemExit(main())
