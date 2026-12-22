"""Finite independent expected-result tables for local native contracts.

Not an independent Sanskrit scholarly oracle; conditions are those of the
declared SCL subset. Positive, negative, overlap and unknown cases retained.
"""
from itertools import product
from collections import defaultdict
from rc6.panini_case import license_cases
from rc6.panini_c5 import license_special
from rc6.panini_definitions import pada,vacana
from grammar.sandhi_rc4 import derive,SandhiError
from grammar.consonant_boundary_rc4 import derive_voicing,derive_palatalization
from rc6.sandhi_c4 import analyze as segment

def run():
    rows=defaultdict(list)
    def add(rid,inp,expected,actual):
        rows[rid].append(dict(input=inp,expected=expected,actual=actual,**{"pass":expected==actual}))
    # Scope-bound designation/number operations.
    for af in ("sup","tiṅ","nominal","unknown",None):
        add("1.4.14",af,"licensed" if af in ("sup","tiṅ") else "unsupported",pada(af)["status"])
    for n,ordinary in product((-1,0,1,2,3,4,100,True,None),(True,False,None)):
        target="ekavacana" if n==1 else "dvivacana" if n==2 else "bahuvacana"
        good=type(n) is int and n>=1 and ordinary is True
        for rid in ("1.4.21","1.4.22"):
            add(rid,[n,ordinary],target if good else None,vacana(n,ordinary_counting=ordinary)["vacana"])
    roles={"karta":("2.3.18","tṛtīyā"),"karana":("2.3.18","tṛtīyā"),"karman":("2.3.2","dvitīyā"),
           "sampradana":("2.3.13","caturthī"),"apadana":("2.3.28","pañcamī"),"adhikarana":("2.3.36","saptamī")}
    for role,ex in product(roles,(None,False,True)):
        for goal,route in ([(None,None),(False,None),(True,None),(True,False),(True,True)] if role=="karman" else [(None,None)]):
            for nominal in (None,False,True):
                q=dict(role=role,expressed=ex,motion_goal=goal,route=route,nominal_only=nominal)
                rid,default=roles[role];expected=[]
                if ex is True and nominal is True and role in ("karta","karman"):expected=["prathamā"]
                elif ex is False and nominal is not True:
                    if role!="karman" or goal is False or goal is True and route is True:expected=[default]
                    elif goal is True and route is False:expected=["dvitīyā","caturthī"]
                actual=sorted(license_cases(q)["cases"]);expected=sorted(expected)
                add(rid,q,expected,actual)
                if role in ("karta","karman"):add("2.3.46",q,expected,actual)
                if role=="karman":add("2.3.12",q,expected,actual)
                add("2.3.1",q,expected,actual)
    for rid,good,case in [("2.3.37",dict(unexpressed=True,event_marks_main_event=True,background_participant=True),"saptamī"),
                          ("2.3.50",dict(unexpressed=True,residual_nominal_relation=True,verbal_karaka=False),"ṣaṣṭhī")]:
        for vals in product((True,False,None),repeat=3):
            q=dict(zip(good,vals));status="licensed" if q==good else "unsupported" if any(v is not None and v!=good[k] for k,v in q.items()) else "needs_evidence"
            a=license_special(rid,q);add(rid,q,[status,[case] if status=="licensed" else []],[a["status"],a["cases"]])
    # Independent expected vowel-letter mapping for all 12x12 ordered pairs.
    vowels=("a","ā","i","ī","u","ū","ṛ","ṝ","e","o","ai","au")
    families=({"a","ā"},{"i","ī"},{"u","ū"},{"ṛ","ṝ"})
    long=("ā","ī","ū","ṝ")
    for a,b in product(vowels,repeat=2):
        exp=None
        for f,l in zip(families,long):
            if a in f and b in f:exp=("6.1.101",l);break
        if exp is None:
            if a in ("i","ī","u","ū","ṛ","ṝ"):exp=("6.1.77",{"i":"y","ī":"y","u":"v","ū":"v","ṛ":"r","ṝ":"r"}[a]+b)
            elif a in ("a","ā") and b in ("i","ī","u","ū","ṛ","ṝ"):exp=("6.1.87",{"i":"e","ī":"e","u":"o","ū":"o","ṛ":"ar","ṝ":"ar"}[b])
            elif a in ("a","ā") and b in ("e","ai","o","au"):exp=("6.1.88","ai" if b in ("e","ai") else "au")
        try:z=derive("k"+a,b+"ta");actual=(z["rule"],z["output"])
        except SandhiError:actual=None
        expected=(exp[0],"k"+exp[1]+"ta") if exp else None
        for rid in ("6.1.77","6.1.101","6.1.87","6.1.88"):
            # JSON-stable values
            add(rid,[a,b],list(expected) if expected else None,list(actual) if actual else None)
    for a,b in product(("t","k","ṭ","p","s","m"),("a","i","u","ka","ca")):
        for rid,fn,exp in [("8.2.39",derive_voicing,{"t":"d","k":"g","ṭ":"ḍ","p":"b"}.get(a) if b in ("a","i","u") else None),
                           ("8.4.40",derive_palatalization,{"t":"c","s":"ś"}.get(a) if b=="ca" else None)]:
            try:actual=fn("a"+a,b)["output"]
            except SandhiError:actual=None
            add(rid,[a,b],"a"+exp+b if exp else None,actual)
    for rid,source,voc,expected in [
        ("8.3.23","pustakaṃ paṭhati",["pustakam","paṭhati"],True),
        ("8.3.23","pustakam paṭhati",["pustakam","paṭhati"],False),
        ("6.1.114","rāmo gacchati",["rāmaḥ","gacchati"],True),
        ("6.1.114","rāmaḥ gacchati",["rāmaḥ","gacchati"],False)]:
        r=segment(source,voc)
        actual=any(rid in w["rules"] for x in r["readings"] for w in x["witnesses"])
        add(rid,[source,voc],expected,actual)
    return dict(rows)
