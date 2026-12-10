"""Strict reader of BookNLP speaker proposals; it never loads or runs a model."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re
from types import MappingProxyType
from dataclasses import dataclass

from .clause_interpretation_rc4 import span
from .english_scene_turns_rc4 import _named

_LIMIT=16*1024*1024
_TITLE=frozenset("mr mrs ms miss dr sir lady lord professor".split())
_SPECIFIC=re.compile(r"^(?i:the)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3}$")


def _norm(s):
    return " ".join(re.findall(r"[^\W_]+",s.casefold()))


@dataclass(frozen=True)
class Provider:
    source_sha256:str
    aligned:object


def _rows(path,required):
    if path.stat().st_size>_LIMIT:raise ValueError("BookNLP table exceeds review budget")
    with path.open(encoding="utf-8",newline="") as f:
        r=csv.DictReader(f,delimiter="\t",quoting=csv.QUOTE_NONE)
        if not r.fieldnames or len(set(r.fieldnames))!=len(r.fieldnames) or not set(required)<=set(r.fieldnames):
            raise ValueError("unexpected BookNLP table header")
        for row in r:
            if None in row or any(row[k] is None for k in required):
                raise ValueError("malformed BookNLP row")
            yield row


def _detect_offsets(source,rows):
    """Choose character or UTF-8 offset convention only if the whole table agrees."""
    encoded=source.encode()
    byte_to_char={0:0};cur=0
    for i,c in enumerate(source,1):
        cur+=len(c.encode());byte_to_char[cur]=i
    def project(mode):
        out={};last=0
        for h in rows:
            a,b=int(h["byte_onset"]),int(h["byte_offset"])
            if mode=="byte":
                if a not in byte_to_char or b not in byte_to_char:return None
                a,b=byte_to_char[a],byte_to_char[b]
            k=int(h["token_ID_within_document"])
            if k!=len(out) or not last<=a<b<=len(source) or source[a:b]!=h["word"]:return None
            out[k]=(a,b);last=b
        return out
    char=project("character")
    byte=project("byte")
    if not char and not byte:raise ValueError("BookNLP tokens do not align to the supplied source")
    if char and byte and char!=byte:raise ValueError("BookNLP token offset convention ambiguous")
    return char or byte


def _name_conflict(a,b):
    if a==b:return False
    x,y=a.split(),b.split()
    t1=x[0] if x[0] in _TITLE else None
    t2=y[0] if y[0] in _TITLE else None
    p=x[1:] if t1 else x; q=y[1:] if t2 else y
    if not p or not q:return True
    if t1 and t2 and t1!=t2 and p==q:return True
    if p==q:return False
    return not (len(p)==1 and p[0] in {q[0],q[-1]} or len(q)==1 and q[0] in {p[0],p[-1]})


def read_output(source,directory,stem):
    if re.fullmatch(r"[A-Za-z0-9_-]{1,64}",stem) is None:raise ValueError("invalid BookNLP stem")
    directory=Path(directory)
    rows=list(_rows(directory/(stem+".tokens"),("token_ID_within_document","word","byte_onset","byte_offset")))
    index=_detect_offsets(source,rows)
    def range_(a,b):
        left,right=int(a),int(b)
        if not (left in index and right in index and left<=right):
            raise ValueError("BookNLP token range invalid")
        return span(source,index[left][0],index[right][1])
    entities=defaultdict(list)
    for ent in _rows(directory/(stem+".entities"),("COREF","start_token","end_token","prop","cat")):
        if ent["cat"]!="PER":continue
        p=range_(ent["start_token"],ent["end_token"])
        entities[ent["COREF"]].append((p,ent["prop"]))
    aligned=defaultdict(list)
    for q in _rows(directory/(stem+".quotes"),("quote_start","quote_end","mention_start","mention_end","char_id")):
        target=range_(q["quote_start"],q["quote_end"])
        if q["char_id"] in {"","None","-1"}:continue
        if q["mention_start"] in {"","None"} or q["mention_end"] in {"","None"}:continue
        mention=range_(q["mention_start"],q["mention_end"])
        cluster=entities.get(q["char_id"],[])
        if not any(p==mention for p,_ in cluster):continue
        props=[p for p,t in cluster if t=="PROP" and (_named(p) or _SPECIFIC.fullmatch(p["text"]))]
        aliases=Counter(_norm(p["text"]) for p in props)
        if not aliases:continue
        # Count rank is for the isolated model baseline only. The hybrid
        # never accepts competing character names in the same cluster.
        key=min(aliases,key=lambda k:(-aliases[k],-len(k.split()),k))
        label=next(p for p in props if _norm(p["text"])==key)
        conflict=any(_name_conflict(x,y) for x in aliases for y in aliases)
        data=dict(label=label,mention=mention,quote=target,cluster_conflict=conflict,
                  authority_inferred=False,identity_verified=False,executable_candidates=[])
        aligned[(target["start"],target["end"])].append(data)
    return Provider(sha256(source.encode()).hexdigest(),MappingProxyType(dict(aligned)))


def proposal(source,target,provider):
    if not isinstance(provider,Provider) or provider.source_sha256!=sha256(source.encode()).hexdigest():
        raise ValueError("BookNLP data not aligned to this source")
    a,b=target
    options=provider.aligned.get((a,b),[]) or provider.aligned.get((a+1,b-1),[])
    # Validate the selected spans again, even for hand-constructed fixtures.
    if len(options)!=1:return None
    row=options[0]
    for k in ("label","mention","quote"):
        p=row[k]
        if not 0<=p["start"]<p["end"]<=len(source) or p["text"]!=source[p["start"]:p["end"]]:
            raise ValueError("BookNLP proposal span inconsistent with chapter")
    if (row["quote"]["start"],row["quote"]["end"]) not in {(a,b),(a+1,b-1)}:
        raise ValueError("BookNLP proposal is for a different quote")
    return {**row,"authority_inferred":False,"identity_verified":False,"executable_candidates":[]}
