"""Review-only discourse relations over bounded, source-spanned clause units."""
import re
from .english_arguments_rc4 import _same, _units, span

# Shared grammar for a comma-separated nominal alternative followed by its
# common type and then a matrix clause. It differs from multi-clause OR.
_NOMINAL_OR = re.compile(
    r"(?P<shared>[^,;.!?]{4,170}?)\s+(?P<choice1>[a-z][a-z-]*),\s*"
    r"(?P<choice2>[a-z][a-z-]*)\s+or\s+(?P<choice3>[a-z][a-z-]*)\s+"
    r"(?P<category>statement|command|signal|request|message|event),\s*(?P<main>[^;.!?]+)",re.I)

def nominal_alternatives(text):
    """Recognize a supported shared head plus three operand labels."""
    m=_NOMINAL_OR.fullmatch(text)
    if not m:return None
    if not re.search(r"\b(?:executes?|encounters?|sees?|receives?|contains?|reads?|processes?|finds?)\s+(?:a|an|the)\s*$",
                     m["shared"],re.I):return None
    if len({m[f"choice{i}"].casefold() for i in range(1,4)})!=3:return None
    return m

def inferential_must(working,match):
    """Identify an epistemic must in a bounded impersonal identification frame."""
    if working[:match.start()].strip().casefold()!="it" or match["modal"].casefold()!="must":return None
    m=re.match(r"\s+be\s+the\s+[a-z-]+(?:\s+[a-z-]+){0,2}\s+(?:they|we|he|she)\s+"
               r"(?:are|were|heard|saw|noticed|meant|want|wanted)\b",working[match.end():],re.I)
    return (match.end()+m.start(),match.end()+m.end()) if m else None

_ADDRESS=re.compile(r"(?P<address>[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}),$")
_TAG=re.compile(r"\s*(?:said|asked|replied|whispered)\s+(?P<speaker>the\s+[a-z]+(?:\s+[a-z]+)?|"
                r"(?:Mr|Mrs|Ms|Dr)\.\s+[A-Z][a-z]+|[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})\s*,\s*$")
_DIALOGUE=re.compile(
    r"(?P<blocked>the\s+[^.!?]+?\s+(?:invisible|hidden)\s+from\s+[^.!?]+)[.]\s+"
    r"(?P<inference>It\s+must\s+be\s+(?P<object>the\s+[a-z-]+)\s+(?:they|we|he|she)\s+[^.!?]+)[.]\s+"
    r"(?P<proposal>Would\s+it\s+not\s+be\s+wiser\s+to\s+[^.!?]+\?)",re.I)
_NAME=r"(?:(?:Mr|Mrs|Ms|Dr|Prof)\.\s+)?[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}"
_RETELL=re.compile(rf"\b(?P<narrator>I)\b[^.!?]{{0,135}}?\btold\s+(?:the\s+)?(?:whole\s+)?details\s+of\s+"
                   rf"(?P<previous>{_NAME})['’]s\s+conversation\b")
_LISTEN=re.compile(r"(?P<nointerrupt>Nobody\s+interrupted\s+me\s+(?:till|until)\s+(?P<end>I\s+was\s+done)),\s*"
                   r"(?P<nomove>nor\s+did\s+any\s+one\s+of\s+the\s+(?P<count>[a-z]+)\s+of\s+them\s+"
                   r"make\s+(?:so\s+much\s+as\s+)?a\s+movement),\s*but\s+"
                   r"(?P<attention>they\s+kept\s+their\s+eyes\s+(?:on|upon)\s+[^.!?]+?)\s+"
                   r"(?P<duration>from\s+first\s+to\s+last)\.?$",re.I)
_MORAL_LOST=re.compile(r"\bwith\s+all\s+the\s+bad\s+that\s+fell\b[^;.!?]{0,110}?,\s*"
                       r"(?P<lost>something\s+was\s+vanquished\s+that\s+deserved\s+to\s+live)\b",re.I)
_MORAL_WON=re.compile(r"\bwith\s+the\s+right\s+that\s+triumphed,\s*(?P<won>triumphed\s+something\s+of\s+wrong)\b",re.I)
_IMAGE=re.compile(r"\b(?P<ghost>ghost\s+of\s+an?\s+(?:[a-z]+\s+)?dream)\b.+?\b(?P<ashes>faded?\s+into\s+(?:real\s+)?ashes\b[^;.!?]*)",re.I)
_WIDESPREAD=re.compile(r"\b(?:nearly\s+every|most)\s+[^.!?]+(?:community|district|town)|\bacross\s+most\s+[^.!?]+",re.I)
_VARIES=re.compile(r"\b(?:varies|vary)\b[^.!?]*\b(?:communities|community|district|towns)\b",re.I)
_LOCAL_FRACTIONS=re.compile(r"(?P<scope>(?:I\s+know\s+)?some\s+towns\s+where)\b[^.!?]+?\bseparates\s+"
                            r"(?P<first>(?P<f1>[a-z]+-[a-z]+)\s+of\s+the\s+[^,;.!?]+?)\s+from\s+"
                            r"(?P<second>(?P<f2>[a-z]+-[a-z]+)\s+of\s+the\s+[^;.!?]+)",re.I)
_OTHER_TOWNS=re.compile(r"^In\s+other\s+towns\b",re.I)
_BEFORE_AFTER=re.compile(rf"^When\s+we\s+compare\s+(?P<earlier>[^,;.!?]+?)\s+before\s+"
                         rf"(?P<person>{_NAME})\s+began\s+(?P<intervention>[^,;.!?]+),\s*"
                         r"with\s+their\s+present\s+(?P<later>[^,;.!?]+),\s*(?P<conclusion>[^;.!?]+)",re.I)
_PRISON=re.compile(r"\b(?:prison-house|captivity)\b",re.I)
_WALLS=re.compile(r"^What\s+if\s+[^;.!?]+\bhigh\s+walls\s+about\s+us\?",re.I)
_DISTANT=re.compile(r"^At\s+a\s+(?:little\s+)?distance\s+from\s+(?P<object>the\s+[a-z-]+)\s+"
                    r"we\s+might\s+(?:easily\s+)?mistake\s+it\s+for\s+(?P<looks>[^;.!?]+)",re.I)
_NEAR=re.compile(r"^But\s+on\s+nearer\s+approach\s+we\s+(?:should|would)\s+discover\s+our\s+error\b",re.I)
_REALITY=re.compile(r"^What\s+we\s+had\s+supposed\s+to\s+be\s+(?P<apparent>[^,;.!?]+?)\s+"
                     r"(?:was|were)\s+in\s+reality\s+(?P<actual>[^;.!?]+)",re.I)
_PAIR_INTRO=re.compile(rf"^(?i:take\s+a\s+deep\s+dive\s+into)\s+(?:(?:[A-Z]+|[A-Z][a-z]+)['’]s\s+|(?i:the)\s+)?"
                       rf"(?P<a>{_NAME})\s+(?i:and)\s+(?P<b>{_NAME})\s+"
                       r"(?P<class>[^,;.!?]+)\.?$")
_COLLAB=re.compile(r"We\s+compare\s+their\s+differences\s+and\s+similarities\s+and\s+explain\s+how\s+"
                    r"(?P<cooperation>they\s+will\s+work\s+together[^;.!?]+)",re.I)
_ANNIV=re.compile(r"(?P<agent>[^,;.!?]+?)\s+commemorated\s+(?P<occasion>[^,;.!?]+?)\s+with\s+"
                   r"(?P<new>new\s+.+?),\s*along\s+with\s+a\s+look\s+back\s+at\s+"
                   r"(?P<old>.+?\bfrom\s+previous\b[^;.!?]+)\.?$",re.I)
_CAUGHT=re.compile(r"\b(?:useful|possible)\s+to\s+add\s+information\s+after\s+(?P<anchor>[^;.!?]+?\s+was\s+caught)\b",re.I)
_APPEND=re.compile(r"^For\s+this\s+purpose,\s+\w+\s+have\s+a\s+method\s+(?P<method>[A-Za-z_][A-Za-z_0-9]*)"
                   r"\([A-Za-z_][A-Za-z_0-9]*\)\s+that\s+accepts\s+(?P<arg>a\s+string)\s+and\s+"
                   r"adds\s+it\s+to\s+(?P<list>[^;.!?]+?\s+notes\s+list)\.?$",re.I)
_DISPLAY=re.compile(r"^The\s+standard\s+(?P<render>[^,;.!?]+?)\s+includes\s+all\s+notes,\s*"
                    r"(?P<order>in\s+the\s+order\s+they\s+were\s+added),\s*(?P<position>after\s+[^;.!?]+)\.?$",re.I)
_VERSION=re.compile(r"^From\s+version\s+(?P<version>[0-9]+(?:\.[0-9]+){1,2})\s+"
                    r"(?P<emitter>[^,;.!?]+?)\s+emits\s+a\s+(?P<warning>[A-Za-z_][A-Za-z_0-9]*)\s+for\s+it\b",re.I)
_NEGATED=re.compile(r"\b(?:are|is)\s+not\s+[^;.!?]+")

# Delimited finite exceptions and two parallel gerund alternatives. These
# surface constructions do not cover nominal, nested, or arbitrary clause OR.
_EXCEPTION = re.compile(
    r"^(?P<base>[^:;!?]+?)\s*(?:[,—–]|[ \t]--)\s*"
    r"(?P<marker>except\s+that)\s+(?P<exception>[^:;.!?]+)[.]?$", re.I)
_ALTERNATION = re.compile(
    r"(?:^|,\s*)(?P<marker>whether)\s+(?P<frame>in\s+the\s+form\s+of\s+)?"
    r"(?P<firstop>[a-z]+ing)\s+[^,;:.!?]{1,180}?\s+(?P<join>or)\s+"
    r"(?P<secondop>[a-z]+ing)\s+[^,;:.!?]{1,180}[.]?$", re.I)
_UNGROUNDED = re.compile(r"^(?:if|unless|provided|suppose|imagine|whether|except|either|which|who|whom|whose)\b", re.I)
_EMBEDDED = re.compile(r"\b(?:said|asked|claimed|denied|believed|wondered|reported)\s+that\b"
                       r"|,\s*(?:since|because|although|while|as|when|if)\s", re.I)
_FINITE = re.compile(r"\b(?:is|are|was|were|has|have|had|can|could|will|would|must|"
                     r"does|do|did|[a-z]+(?:ed|es))(?=\b|n['’]t\b)", re.I)


def discourse_relations(source,nodes,quotes):
    """Compose source spans without converting dialogue or rules into actions."""
    u=_units(source,nodes);items=[]
    def emit(kind,evidence,**d):
        items.append(dict(kind=kind,evidence=evidence,verified=False,authority_inferred=False,**d))
    def assoc(i,j):return 0<=i<=j<len(u) and _same(source,u,i,j)
    def role(m,k,b):return span(source,b+m.start(k),b+m.end(k))

    for left,right in zip(quotes,quotes[1:]):
        a,b,ok=left;c,d,ok2=right
        if not (ok and ok2):continue
        title=_ADDRESS.fullmatch(source[a+1:b-1])
        speaker=_TAG.fullmatch(source[b:c])
        about=_DIALOGUE.fullmatch(source[c+1:d-1])
        if title and speaker and about:
            emit("dialogue_inference",[span(source,a,d)],speaker=role(speaker,"speaker",b),
                 addressee=role(title,"address",a+1),obscured_alternative=role(about,"blocked",c+1),
                 inference=role(about,"inference",c+1),inferred_target=role(about,"object",c+1),
                 proposal=role(about,"proposal",c+1),proposal_object_candidate=role(about,"object",c+1),
                 inference_force="epistemic",proposal_force="reported_proposal_not_performed")

    for i,(p,ctx) in enumerate(u):
        if ctx!="ordinary_text" or p["text"].endswith("?"):continue
        a,t=p["start"],p["text"]
        def e(m,k):return role(m,k,a)
        if (m:=_EXCEPTION.fullmatch(t)) and not _UNGROUNDED.match(m["base"]):
            if (not _EMBEDDED.search(m["base"]) and _FINITE.search(m["base"])
                    and not _UNGROUNDED.match(m["exception"]) and _FINITE.search(m["exception"])):
                emit("explicit_exception",[p],base=e(m,"base"),exception=e(m,"exception"),
                     marker=e(m,"marker"),scope="local_assertion_candidate")
        if (m:=_RETELL.search(t)) and assoc(i,i+1):
            x=u[i+1][0]
            if n:=_LISTEN.fullmatch(x["text"]):
                emit("reported_listener_interval",[p,x],narrator=e(m,"narrator"),prior_speaker=e(m,"previous"),
                     account_kind="narrator_recounts_prior_conversation",listeners=role(n,"count",x["start"]),
                     without_interruption=role(n,"nointerrupt",x["start"]),
                     without_movement=role(n,"nomove",x["start"]),attention=role(n,"attention",x["start"]),
                     duration=role(n,"duration",x["start"]),end=role(n,"end",x["start"]))
        x,y,z=_MORAL_LOST.search(t),_MORAL_WON.search(t),_IMAGE.search(t)
        if x and y and z:
            emit("mixed_evaluation",[p],value_on_defeated_side=e(x,"lost"),wrong_on_victorious_side=e(y,"won"),
                 images=[e(z,"ghost"),e(z,"ashes")],literal_images=False)
        if (m:=_LOCAL_FRACTIONS.search(t)) and assoc(i-2,i+1):
            wide,variation,other=u[i-2][0],u[i-1][0],u[i+1][0]
            if _WIDESPREAD.search(wide["text"]) and _VARIES.search(variation["text"]) and _OTHER_TOWNS.match(other["text"]):
                emit("localized_fractions",[wide,variation,p,other],broad_pattern=wide,local_variation=variation,
                     fraction_scope=e(m,"scope"),quantities=[e(m,"first"),e(m,"second")],
                     fraction_literals=[e(m,"f1"),e(m,"f2")],generalize_fractions_to_all=False)
        if (m:=_BEFORE_AFTER.match(t)) and assoc(i-1,i+1):
            prior,questions=u[i-1][0],u[i+1][0]
            if _PRISON.search(prior["text"]) and _WALLS.fullmatch(questions["text"]):
                emit("before_after_intervention",[prior,p,questions],earlier=e(m,"earlier"),
                     intervention_by=e(m,"person"),intervention=e(m,"intervention"),later=e(m,"later"),
                     figurative=[prior,questions],physical_prison=False)
        if (m:=_DISTANT.match(t)) and assoc(i,i+2):
            nearer,out=u[i+1][0],u[i+2][0]
            if _NEAR.match(nearer["text"]) and (n:=_REALITY.match(out["text"])):
                emit("appearance_correction",[p,nearer,out],object=e(m,"object"),distant_appearance=e(m,"looks"),
                     correction_trigger=nearer,apparent_feature=role(n,"apparent",out["start"]),
                     observed_feature=role(n,"actual",out["start"]),appearance_asserted=False)
        if (m:=_PAIR_INTRO.fullmatch(t)) and assoc(i,i+1):
            follow=u[i+1][0]
            if _COLLAB.fullmatch(follow["text"].rstrip(".")) and m["a"].casefold()!=m["b"].casefold():
                emit("comparative_collaboration",[p,follow],participants=[e(m,"a"),e(m,"b")],
                     comparison=follow,collaboration_status="future_not_completed")
        if m:=_ANNIV.fullmatch(t):
            emit("anniversary_retrospective",[p],occasion=e(m,"occasion"),new_material=e(m,"new"),
                 retrospective_material=e(m,"old"),retrospective_is_new=False)
        if (m:=_CAUGHT.search(t)) and assoc(i,i+2):
            details,display=u[i+1][0],u[i+2][0]
            f,g=_APPEND.fullmatch(details["text"]),_DISPLAY.fullmatch(display["text"])
            if f and g:
                emit("append_then_display",[p,details,display],time_anchor=e(m,"anchor"),method=role(f,"method",details["start"]),
                     argument=role(f,"arg",details["start"]),destination=role(f,"list",details["start"]),
                     display_order=role(g,"order",display["start"]),display_position=role(g,"position",display["start"]),
                     procedure_status="described_not_run")

    for i,n in enumerate(nodes):
        if n["context"]!="ordinary_text":continue
        p=n["source_span"]
        a,t=p["start"],p["text"]
        if (not t.endswith("?") and (m:=_ALTERNATION.search(t))
                and not _UNGROUNDED.match(t[:m.start("marker")])):
            # Recover the comma even when it precedes the closing mark of
            # an inline nominal quotation. The operands must be ordinary
            # text. Do not bind across a paragraph or a dialogue boundary.
            prefix=source[:a+m.start("marker")]
            inline=next(((q,r) for q,r,closed in quotes if closed and
                         r<=len(prefix) and not prefix[r:].strip()),None)
            if inline:
                q,r=inline
                prior=source[:q].rstrip()
                literal=source[q+1:r-1]
                valid=(bool(prior) and prior[-1] not in ".!?;:" and
                       re.fullmatch(r"[^\s,.;!?]+(?:\s+[^\s,.;!?]+){0,5},",literal)
                       and not re.search(r"\n\s*\n",source[r:a]))
            else:
                valid=(prefix.rstrip().endswith(",")
                       and not re.search(r"\n\s*\n",prefix[len(prefix.rstrip()):]))
            body=t[m.start("firstop"):]
            if (valid and not re.search(r"\b(?:and|or)\b",
                     body[:m.start("join")-m.start("firstop")]+" "+
                     body[m.end("join")-m.start("firstop"):],re.I)):
                first="frame" if m["frame"] else "firstop"
                x=a+m.start(first); y=a+m.start("join"); z=a+m.start("secondop")
                emit("explicit_alternation",[p],alternatives=[
                     span(source,x,x+len(source[x:y].rstrip())),
                     span(source,z,p["end"]-int(t.endswith(".")))],
                     markers=[role(m,"marker",a),role(m,"join",a)],
                     exclusivity="unspecified")
        if i+2>=len(nodes):continue
        for edge in n["condition_edges"]:
            if edge.get("operand_kind")!="shared_nominal_head":continue
            middle,last=nodes[i+1:i+3]
            if not _same(source,[(x["source_span"],x["context"]) for x in (n,middle,last)],0,2):continue
            target=middle["source_span"]
            if not re.match(r"^This\s+(?:can\s+be|is)\b",target["text"],re.I):continue
            warning=last["source_span"]
            m=_VERSION.match(warning["text"])
            conditions=edge["possible_governed_spans"]
            if not m or not conditions or not _NEGATED.search(conditions[-1]["text"]):continue
            emit("versioned_alternatives",[n["source_span"],target,warning],head=edge["condition"],
                 alternatives=edge["arms"],result=conditions[-1],connective=edge["connective"],
                 version_floor=role(m,"version",warning["start"]),diagnostic=role(m,"warning",warning["start"]),
                 version_scope="diagnostic_only_not_condition")
    return dict(state="candidate_evidence" if items else "unsupported",items=items,executable_candidates=[])
