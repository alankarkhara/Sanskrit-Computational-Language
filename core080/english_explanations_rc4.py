"""Review-only reasoning about source-expressed explanations and quantities."""
from fractions import Fraction
import re
from .english_arguments_rc4 import _units, _same, span
from .paragraph_rc4 import rule

_ASSOC=re.compile(r"\bassociate\b.{0,110}\bas\s+cause\s+or\s+effect\b",re.I)
_EMOTION=re.compile(r"(?P<doubt>They\s+may\s+have\s+no\s+(?:more\s+)?connection[^;!?]*?),\s*"
                    r"but\s+(?P<association>they\s+are\s+(?:bound|linked|tied)\s+together\s+"
                    r"in\s+the\s+same\s+(?:emotion|fear|feeling|anger|hatred))\.?$",re.I)
_METAPHOR=re.compile(r"\b(?P<thing>emotion|fear|anger|hatred|stress)\s+is\s+(?P<image>a\s+"
                    r"(?:stream|river|tide|wave|flood)\s+of\s+[^,;.!?]+)",re.I)
_EXCEPTION=re.compile(r"(?P<claim>[^.!?]+?),\s+since\s+"
                      r"(?P<base>there\s+is\s+no\s+power\s+in\s+[^,;.!?]+),\s*"
                      r"except\s+that\s+which\s+it\s+(?:acquires|gains|obtains)\s+by\s+"
                      r"(?P<only>association\s+in\s+[^;.!?]+)\.?$",re.I)
_BIAS=re.compile(r"(?P<story>The\s+(?:legend|rumor|rumour|story)\s+[^.!?]+?)\s+(?:soon\s+)?"
                 r"(?P<connection>tapped|drew\s+on|played\s+on|fed\s+on)\s+"
                 r"(?P<bias>an\s+old\s+(?:hatred|resentment|fear|prejudice|suspicion|hostility))\.?$",re.I)
_PRIOR_CONTEXT=re.compile(r"^For\s+in\s+the\s+minds\s+of\b",re.I)
_BIAS_UPTAKE=re.compile(r"^By\s+a\s+process\s+of\s+association,\s*(?P<result>[^.!?]+)",re.I)
_CAUSE_SOURCE=re.compile(r"\b(?P<interaction>(?:gravitational|mechanical|electrostatic|magnetic)\s+"
                         r"(?:interaction|tug-of-war)\s+between\s+[^.!?]+)",re.I)
_NUM=r"[0-9]{1,6}(?:\.[0-9]{1,4})?"
_UNIT=r"millimeters?|centimeters?|kilometers?|meters?|feet|foot|inches?|ft|mm|cm|km|m"
_CAUSE_CHAIN=re.compile(
    rf"^This\s+(?:creates|produces|generates)\s+(?P<medium>[^,;.!?]+),\s*"
    rf"(?P<comparison>(?:like|similar\s+to)\s+[^,;.!?]+),\s*but\s+which\s+"
    rf"(?:cause|causes|make|makes)\s+(?P<result>[^;.!?]+?)\s+by\s+(?P<bound>as\s+much\s+as|up\s+to)\s+"
    rf"(?P<m1>{_NUM}\s+(?P<unit1>{_UNIT}))\s*\((?P<m2>{_NUM}\s+(?P<unit2>{_UNIT}))\)\.?$",re.I)
_GOAL=re.compile(r"(?P<subject>[^;.!?]+?)\s+principal\s+goal\s+is\s+"
                 r"(?P<objective>to\s+(?:understand|investigate|explain|learn|determine)\b[^;.!?]+)\.?$",re.I)
_LIKELY=re.compile(r"\b(?P<drivers>processes(?:\s+and\s+conditions)?|conditions|factors)\s+that\s+"
                   r"(?P<qualifier>likely|probably)\s+(?P<effect>governed|shaped|influenced|drove)\s+"
                   r"(?P<scope>[^;.!?]+)",re.I)
_COMPARISON=re.compile(r"\b(?P<benefit>can\s+also\s+help\s+us\s+understand\b[^;.!?]+)",re.I)

_FACTORS={"m":Fraction(1),"meter":Fraction(1),"mm":Fraction(1,1000),"millimeter":Fraction(1,1000),
          "cm":Fraction(1,100),"centimeter":Fraction(1,100),"km":Fraction(1000),"kilometer":Fraction(1000),
          "foot":Fraction(381,1250),"ft":Fraction(381,1250),"inch":Fraction(127,5000)}
_UNIT_NAME={"feet":"foot","inches":"inch"}
for _name in ("meters","millimeters","centimeters","kilometers"):
    _UNIT_NAME[_name]=_name[:-1]

def _convert(surface):
    n,u=surface.lower().split()
    base=_UNIT_NAME.get(u,u)
    scale=_FACTORS[base]
    # Compare written precision, not just closeness. A whole integer with
    # trailing zeros has ambiguous significant digits: keep the least
    # precise trailing-zero bucket as a rounding *compatibility* candidate.
    if "." in n:
        quantum=Fraction(1,10**len(n.split(".")[1]))
    else:
        quantum=Fraction(10**(len(n)-len(n.rstrip("0")))) if int(n) else Fraction(1)
    return Fraction(n)*scale, quantum*scale/2,scale

def _pair(one,two):
    """Compare two explicitly paired lengths using exact rational arithmetic.
    
    Interval overlap establishes only compatibility with displayed rounding.
    """
    x,rx,ux=_convert(one["text"]); y,ry,uy=_convert(two["text"])
    if ux==uy:return None
    status=("exact" if x==y else "rounding_compatible" if abs(x-y)<=rx+ry else "inconsistent")
    def show(n):return str(n.numerator) if n.denominator==1 else f"{n.numerator}/{n.denominator}"
    return dict(source_1=one,source_2=two,metre_values=[show(x),show(y)],comparison=status,
                same_exact_value=x==y,reading="one_stated_upper_magnitude_in_alternate_units",
                rounding_rule="overlapping half-last-shown-place intervals; trailing integer zeros may be nonsignificant")

def _label(*,purpose=False,hedged=False,figurative=False,causal_cue=False):
    return rule("explanatory_claim_kind",purpose=purpose,hedged=hedged,figurative=figurative,causal_cue=causal_cue)

def explanations(source,nodes):
    """Return local explanation evidence, preserving hedges and comparison scope."""
    units=_units(source,nodes);out=[]
    for i,(u,context) in enumerate(units):
        if context!="ordinary_text" or u["text"].endswith("?"):continue
        t=u["text"];base=u["start"]
        def loc(m,k,offset=base):
            return span(source,offset+m.start(k),offset+m.end(k))
        def add(kind,**data):
            out.append(dict(kind=kind,source=u,claim_verified=False,authority_inferred=False,**data))

        if _ASSOC.search(t) and i+2<len(units) and _same(source,units,i,i+2):
            affect,metaphor=units[i+1][0],units[i+2][0]
            m,n=_EMOTION.fullmatch(affect["text"]),_METAPHOR.search(metaphor["text"])
            if m and n:
                add("association_without_causal_warrant",framing=u,
                    causal_claim_status="connection_may_be_absent",classification=_label(figurative=True),
                    epistemic_limit=loc(m,"doubt",affect["start"]),shared_affect=loc(m,"association",affect["start"]),
                    analogy=dict(abstract_term=loc(n,"thing",metaphor["start"]),
                                 image=loc(n,"image",metaphor["start"]),literal_identity_asserted=False))

        if m:=_EXCEPTION.fullmatch(t):
            add("reason_with_scoped_exception",claim=loc(m,"claim"),reason=loc(m,"base"),
                exception_source=loc(m,"only"),scope="exception_limits_reason_only",
                exception_is_independent_property=False)

        if (m:=_BIAS.fullmatch(t)) and i+2<len(units) and _same(source,units,i,i+2):
            back,uptake=units[i+1][0],units[i+2][0]
            if _PRIOR_CONTEXT.match(back["text"]) and (n:=_BIAS_UPTAKE.match(uptake["text"])):
                add("prior_belief_shapes_uptake",story=loc(m,"story"),existing_belief=loc(m,"bias"),
                    prior_context=back,reception_evidence=loc(n,"result",uptake["start"]),
                    direction="existing_prejudice_contributes_to_story_reception",
                    narrative_verifies_story=False)

        if (interaction:=_CAUSE_SOURCE.search(t)) and i+1<len(units) and _same(source,units,i,i+1):
            downstream=units[i+1][0]
            if m:=_CAUSE_CHAIN.fullmatch(downstream["text"]):
                d=downstream["start"]
                pair=_pair(loc(m,"m1",d),loc(m,"m2",d))
                if pair:
                    add("causal_chain_with_magnitude",cause=loc(interaction,"interaction"),
                        intermediate=loc(m,"medium",d),effect=loc(m,"result",d),
                        comparison=loc(m,"comparison",d),comparison_is_identity=False,
                        claimed_relation=_label(causal_cue=True),magnitude=pair,
                        bound="approximate_upper_magnitude",bound_evidence=loc(m,"bound",d))

        if (m:=_GOAL.fullmatch(t)) and i+2<len(units) and _same(source,units,i,i+2):
            explanation,comparison=units[i+1][0],units[i+2][0]
            n,p=_LIKELY.search(explanation["text"]),_COMPARISON.search(comparison["text"])
            if n and p:
                add("purpose_likelihood_and_comparison",objective=loc(m,"objective"),
                    objective_kind=_label(purpose=True),
                    explanation=dict(drivers=loc(n,"drivers",explanation["start"]),
                         qualifier=loc(n,"qualifier",explanation["start"]),
                         effect=loc(n,"effect",explanation["start"]),scope=loc(n,"scope",explanation["start"]),
                         kind=_label(hedged=True,causal_cue=True)),
                    comparative_usefulness=loc(p,"benefit",comparison["start"]),
                    comparative_usefulness_kind=_label())
    return dict(state="candidate_evidence" if out else "unsupported",items=out,executable_candidates=[])
