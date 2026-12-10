"""Source punctuation, quote boundaries and focus before RC4 workflow lowering."""
from copy import deepcopy
from hashlib import sha256
import json
import re
import unicodedata

from grammar.clause_tam_rc4 import analyze_clause
from .english_prose_rc4 import translate, MAX_SOURCE
from .grounded089 import canonical
from .paragraph_rc4 import digest, ident, review, rule

SCHEMA = "scl.discourse-surface.rc4/1"
_UAX = "https://www.unicode.org/reports/tr29/"
_COMMON = {".":"terminal",",":"pause",";":"separator",":":"introduction","?":"question","!":"exclamation",
           "…":"ellipsis","—":"dash","–":"dash","(":"group_open",")":"group_close",
           "[" :"group_open","]":"group_close"}
_PROFILES = {
    "en":{},
    "hi":{"।":"terminal","॥":"double_danda"},
    "sa-Deva":{"।":"terminal","॥":"double_danda","ऽ":"avagraha"},
    "ar":{"؟":"question","،":"pause","؛":"separator","۔":"terminal","٫":"decimal","٬":"digit_group"},
    "zh":{"。":"terminal","？":"question","！":"exclamation","，":"pause","；":"separator","：":"introduction","、":"list_separator"},
}
_QUOTES = {'"':'"',"'":"'",'“':'”',"‘":"’","«":"»","‹":"›","「":"」","『":"』"}
_CLOSERS = set(_QUOTES.values())-set(_QUOTES)
_ASCII = r"[A-Za-z_][A-Za-z0-9_]{0,63}"
_DATE = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-][0-9]{2}:[0-9]{2})"
_FRE = {
    "hi":re.compile(rf"(?:कृपया )?(?P<object>{_ASCII}) को (?P<when>{_DATE}) पर पढ़ें[।.]"),
    "ar":re.compile(rf"اقرأ (?P<object>{_ASCII}) عند (?P<when>{_DATE})[.۔]"),
}
_HI_FOCUS = {
    "actor":re.compile(rf"(?P<focus>केवल) (?P<actor>{_ASCII}), (?P<object>{_ASCII}) को (?P<when>{_DATE}) पर पढ़ें[।.]"),
    "object":re.compile(rf"(?P<actor>{_ASCII}), (?P<focus>केवल) (?P<object>{_ASCII}) को (?P<when>{_DATE}) पर पढ़ें[।.]"),
}
_DEVA_FOCUS = {
    "त्वम् एव पुस्तकम् पठ":("tvam pustakam paṭha","actor"),
    "पुस्तकम् एव पठ":("pustakam paṭha","object"),
}
# Finite orthographic lookup for the clause-review examples, not a transliterator.
_SANSKRIT = {"पुस्तकम् पठ":"pustakam paṭha","त्वम् पुस्तकम् पठ":"tvam pustakam paṭha",
             "यूयम् गमिष्यथ":"yūyam gamiṣyatha","गमिष्यथ":"gamiṣyatha"}
_UNRESOLVED_MARKS = {"ellipsis","dash","exclamation","group_open","group_close",
                     "double_danda","unclassified_punctuation"}
_ERRORS=(ValueError,TypeError,AttributeError,KeyError,IndexError,OverflowError,UnicodeError)

def _span(source,start,end):
    return dict(start=start,end=end,text=source[start:end])

def _wordchar(c):
    return bool(c) and (c.isalnum() or unicodedata.category(c).startswith("M"))

def _emphasis(source,supplied):
    if supplied is None:return []
    if not isinstance(supplied,list) or len(supplied)>8:
        raise ValueError("supply at most eight emphasis spans")
    out=[];end=-1
    for x in supplied:
        if not isinstance(x,dict) or set(x)!={"start","end"} or any(type(v) is not int for v in x.values()):
            raise ValueError("emphasis spans must have integer start and end")
        a,b=x["start"],x["end"]
        if not (end<=a<b<=len(source)) or not source[a:b].strip():
            raise ValueError("emphasis spans must be ordered, nonempty and nonoverlapping")
        out.append(dict(mark="supplied",content=_span(source,a,b),inference="caller-supplied emphasis, not inferred stress"))
        end=b
    return out

def inspect(source,profile,*,emphasis=None):
    """Recognize selected punctuation without inferring meaning or changing bytes."""
    if not isinstance(source,str) or not 1<=len(source)<=MAX_SOURCE:
        raise ValueError("expected 1 to 4096 original characters")
    if not isinstance(profile,str) or profile not in _PROFILES:
        raise ValueError("select a punctuation profile: en, hi, sa-Deva, ar, or zh")
    if any(unicodedata.category(c).startswith("C") and c not in "\t\n\r" for c in source):
        raise ValueError("unsupported control or invisible formatting character; original source was not normalized")
    table={**_COMMON,**_PROFILES[profile]}
    accent=_emphasis(source,emphasis)
    marks=[];quotes=[];stack=[];style=None;i=0
    while i<len(source):
        c=source[i]; prev=source[i-1] if i else "";after=source[i+1] if i+1<len(source) else ""
        if c in ("'","’") and _wordchar(prev) and _wordchar(after):
            marks.append(dict(kind="word_apostrophe",span=_span(source,i,i+1),quoted=bool(stack)))
            i+=1;continue
        if stack and stack[-1][0]==c:
            _,a=stack.pop()
            quotes.append(dict(source_span=_span(source,a,i+1),content=_span(source,a+1,i),kind="quoted_content"))
            i+=1;continue
        if c in _QUOTES:
            stack.append((_QUOTES[c],i)); i+=1;continue
        if c in _CLOSERS:
            raise ValueError("unbalanced or mismatched quote")
        if c=="*" and not stack:
            # Restrict inline emphasis syntax to one or two consecutive stars.
            marker="**" if source.startswith("**",i) else "*"
            if source.startswith("***",i):raise ValueError("unsupported nested emphasis delimiter")
            if style is None:style=(marker,i)
            elif style[0]!=marker:raise ValueError("mismatched emphasis delimiter")
            else:
                a=style[1];b=i+len(marker)
                if not source[a+len(marker):i].strip():raise ValueError("empty emphasis span")
                accent.append(dict(mark=marker,source_span=_span(source,a,b),content=_span(source,a+len(marker),i),
                                   inference="visible emphasis; not inferred exclusivity"))
                style=None
            i+=len(marker);continue
        kind=table.get(c)
        if c=="." and prev.isdecimal() and after.isdecimal():
            kind="decimal"
        elif c=="." and re.search(r"\b[ap](?:\.m)?$",source[max(0,i-4):i],re.I) and (after.lower()=="m" or (i>=3 and source[i-2]==".")):
            kind="possible_abbreviation"
        if kind is None and unicodedata.category(c).startswith("P") and c not in ("_","-","/","+"):
            kind="unclassified_punctuation"
        if kind:
            marks.append(dict(kind=kind,span=_span(source,i,i+1),quoted=bool(stack)))
        i+=1
    if stack:raise ValueError("unclosed quotation; nothing was extracted for execution")
    if style:raise ValueError("unclosed emphasis; nothing was extracted for execution")
    return dict(profile=profile,marks=marks,quotes=sorted(quotes,key=lambda q:q["source_span"]["start"]),
                emphasis=sorted(accent,key=lambda a:a["content"]["start"]),
                boundary="punctuation candidates, not a complete sentence segmenter or inference of prosody",
                unicode_reference=_UAX)

def _focus_hint(source,profile,surface):
    if profile!="en":return []
    # Surface-role hints only. The audited paragraph parser is authoritative
    # for admission, participant identity and the exclusivity checker.
    pats=[("actor",rf"\b(?:have )?only (?P<target>{_ASCII}) (?:(?:should|is to) )?read\b"),
          ("object",rf"\bread only (?:the )?(?P<target>{_ASCII})\b")]
    found=[]
    for axis,pattern in pats:
        from grammar.clause_roles_rc4 import _ROLE_DEF
        from grammar.panini import SOURCE
        rid="kartā" if axis=="actor" else "karma"
        num,term=_ROLE_DEF[rid]
        for m in re.finditer(pattern,source,re.I|re.ASCII):
            span=_span(source,*m.span("target"))
            if any(q["source_span"]["start"]<=span["start"]<q["source_span"]["end"] for q in surface["quotes"]):
                continue
            found.append(dict(axis=axis,span=span,native=f"(avadhāraṇa {axis})",
                historical={"sutra":num,"role":rid,"source":SOURCE,"iast":term},
                extension="SCL exclusive-focus hint only; not an authorization or historical exclusivity rule"))
    return found

def _finish(base,**result):
    report={**base,**result}
    return {**report,"review_digest":digest(report)}

def _span_roles(source, match, fields):
    offset=len(source)-len(source.lstrip())
    return [dict(role=k,original=_span(source,offset+match.start(k),offset+match.end(k)),value=match[k])
            for k in fields]

def _make(source,profile,addressee,operations,emphasis):
    tax=inspect(source,profile,emphasis=emphasis)
    base=dict(schema=SCHEMA,source=source,source_sha256=sha256(source.encode()).hexdigest(),
              context=dict(profile=profile,addressee=addressee,operations=deepcopy(operations),emphasis=deepcopy(emphasis)),
              source_marks=tax,focus_hints=_focus_hint(source,profile,tax),
              policy="Pāṇinian roles and local SCL discourse rules are distinct. A reading is not a grant.",
              candidates={})
    outer=[m for m in tax["marks"] if not m["quoted"]]
    # A question mark is not automatically a command. Only the inherited
    # English whole-source grammar may recognize one of its polite forms.
    questions=[m for m in outer if m["kind"]=="question"]
    polite=profile=="en" and questions and re.search(r"\b(?:could|would) you\b",source,re.I)
    unresolved=bool(tax["emphasis"] or any(m["kind"] in _UNRESOLVED_MARKS for m in outer))
    if not rule("may_lower_discourse",quoted=bool(tax["quotes"]),
                information_question=bool(questions and not polite),unresolved=unresolved):
        if tax["quotes"]:
            return _finish(base,state="review_only",reason="quotation",
                           native_marker="uddharaṇa",message="Quoted wording is data, not an action request.")
        if questions and not polite:
            return _finish(base,state="review_only",reason="information_question",
                           native_marker="praśna",message="This question is not an instruction to execute.")
        if tax["emphasis"]:
            return _finish(base,state="clarify_source",reason="emphasis_scope",native_marker="viśeṣa",
                           message="What is emphasized here, and is it contrast or an actual restriction? State a restriction explicitly.")
        return _finish(base,state="clarify_source",reason="unresolved_punctuation",
                       message="Restate the scope or boundary explicitly; no workflow was inferred.")
    stripped=source.strip()
    hi_focus=next(((axis,m) for axis,p in _HI_FOCUS.items() if (m:=p.fullmatch(stripped))),None) if profile=="hi" else None
    deva=stripped.removesuffix("।").strip()
    if profile=="en":
        english=source
        alignment=[]
    elif hi_focus:
        axis,m=hi_focus
        english=(f"Have only {m['actor']} read {m['object']} at {m['when']}." if axis=="actor"
                 else f"Have {m['actor']} read only {m['object']} at {m['when']}.")
        alignment=_span_roles(source,m,("focus","actor","object","when"))
        base["source_focus"]=dict(axis=axis,native=f"(avadhāraṇa {axis})",basis="bounded Hindi construction; SCL policy")
    elif profile=="ar" and re.fullmatch(rf"اقرأ {_ASCII} فقط عند {_DATE}[.۔]",stripped):
        return _finish(base,state="clarify_source",reason="focus_scope",native_marker="viśeṣa",
                       message="Does فقط restrict which record is read, or what else may be done? State the restriction explicitly.")
    elif profile in _FRE and (m:=_FRE[profile].fullmatch(source.strip())):
        leading=len(source)-len(source.lstrip())
        english=f"Read {m['object']} at {m['when']}."
        alignment=_span_roles(source,m,("object","when"))
        # Record the bounded source syntax which supplies the directive force;
        # no guess about the identity of the addressee is made.
        alignment.append(dict(role="directive",original=_span(source,leading,leading+len(m[0])),value="read"))
    elif profile=="sa-Deva" and deva in _DEVA_FOCUS:
        iast,axis=_DEVA_FOCUS[deva]
        a=source.index("एव")
        return _finish(base,state="review_only",reason="sanskrit_focus_no_trusted_action",native_marker="viśeṣa",
                       source_focus=dict(axis=axis,native=f"(avadhāraṇa {axis})",span=_span(source,a,a+2),
                                         basis="fixed eva construction; focus policy is SCL-local"),
                       sanskrit_iast=iast,sanskrit_analysis=analyze_clause(iast),
                       message="Focus and grammatical roles are available for review; no named runtime action is inferred.")
    elif profile=="sa-Deva" and (iast:=_SANSKRIT.get(deva)):
        return _finish(base,state="review_only",reason="sanskrit_clause_no_trusted_action",
                       native_marker="vākya",sanskrit_iast=iast,sanskrit_analysis=analyze_clause(iast),
                       message="Bounded Sanskrit clause analysis. Grammatical person does not establish runtime identity or permission.")
    else:
        return _finish(base,state="requires_translation",reason="outside_bounded_language_grammar",
                       message="Source punctuation is recorded; this prose has no verified lowering. No workflow was emitted.")
    translated=translate(english,addressee=addressee,operations=operations)
    if polite and translated["state"]=="review_translation":
        # The inherited grammar admits '?' only for its exact polite request
        # forms. Keep that fact as audit data, not permission.
        base["native_marker"]="vinayānurodha"
    return _finish(base,state=translated["state"],reason=translated.get("code"),
                  normalized_english=english,source_alignment=alignment,lowering=translated,
                  candidates=translated["candidates"])

def analyze(source,*,profile="en",addressee=None,operations=None,emphasis=None):
    return _make(source,profile,addressee,operations,emphasis)

def verify_report(report):
    try:
        return type(report) is dict and canonical(report)==canonical(analyze(report["source"],**report["context"]))
    except _ERRORS:return False

def review_discourse(source,snapshot,*,selected,review_digest,answers=None,**context):
    report=analyze(source,**context)
    if not ident(selected) or selected not in report["candidates"] or review_digest!=report["review_digest"]:
        raise ValueError("confirm a current, complete discourse reading before planner review")
    task=deepcopy(report["candidates"][selected]["paragraph"])
    task["provenance"]=dict(prose_digest=digest(source),alternatives_digest=review_digest,selected=selected)
    return dict(surface=report,paragraph=task,review=review(task,snapshot,answers))

def review_spoken(wav_bytes, alignment):
    """Attach audio prominence to source discourse without issuing actions."""
    from .prosody_rc4 import analyze as analyze_prosody
    acoustic=analyze_prosody(wav_bytes,alignment)
    spans=sorted(
        ({"start":r["span"]["start"],"end":r["span"]["end"]} for r in acoustic["possible_prominence"]),
        key=lambda x:x["start"])
    surface=inspect(acoustic["source_text"],"en",emphasis=spans)
    for row in surface["emphasis"]:
        row["inference"]="audio-derived candidate; emphasis scope is not established"
    return _finish(dict(schema="scl.spoken-discourse.rc4/1",source=acoustic["source_text"],
                        acoustic_evidence=acoustic,source_marks=surface),
                   state="review_only",native_marker="svarapramāṇa",candidates={},
                   question="Which contrast was intended?" if spans else "No reliable contrast inferred.",
                   boundary="Spoken prominence is not exclusivity, a speaker-identity claim, or authority.")

def verify_spoken(report,wav_bytes,alignment):
    try:
        return type(report) is dict and canonical(report)==canonical(review_spoken(wav_bytes,alignment))
    except _ERRORS:
        return False

def main(argv=None):
    import argparse
    from pathlib import Path
    from paragraph_rc4_cli import read
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("--profile",default="en")
    p.add_argument("--addressee");p.add_argument("--operations");p.add_argument("--emphasis")
    p.add_argument("--select");p.add_argument("--snapshot");p.add_argument("--review-digest");p.add_argument("--answers")
    a=p.parse_args(argv)
    try:
        if len({bool(a.select),bool(a.snapshot),bool(a.review_digest)})!=1 or (a.answers and not a.select):
            raise ValueError("use --select, --snapshot and --review-digest together")
        with a.source.open(encoding="utf-8",newline="") as f:source=f.read(MAX_SOURCE+1)
        ctx=dict(profile=a.profile,addressee=a.addressee,operations=read(a.operations) if a.operations else None,
                 emphasis=read(a.emphasis) if a.emphasis else None)
        out=(review_discourse(source,read(a.snapshot),selected=a.select,review_digest=a.review_digest,
                              answers=read(a.answers) if a.answers else None,**ctx) if a.select else analyze(source,**ctx))
    except (*_ERRORS,OSError) as e:
        p.exit(2,json.dumps({"state":"invalid","reason":str(e)},ensure_ascii=False)+"\n")
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
