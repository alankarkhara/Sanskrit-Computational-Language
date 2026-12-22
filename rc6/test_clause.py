import itertools
import unittest
from rc6.clause import Entity, analyze_frame, analyze_english, resolve_frame, parse_english, parse_scl, render_scl, analyze_scl
from rc6.review import Document
from rc6.workflow import Person
from rc6.workplace import analyze_workplace

E=[Entity("maya","person",("Maya",),"dir:maya"),
   Entity("jon","person",("Jon",),"dir:jon"),
   Entity("v1","document",("packet",),"file:v1"),
   Entity("loc1","location",("office",),"loc:1"),
   Entity("loc2","location",("archive",),"loc:2"),
   Entity("pen","instrument",("pen",),"asset:pen")]
CTX=dict(session="test-session",snapshot="snapshot-1")
def frame(predicate,roles,**kwargs):
    out=dict(speech_act="assert",predicate=predicate,roles=roles,polarity="positive",
             modality="actual",quantifiers=[],time=None,guard=None)
    return dict(out,**kwargs)

class ClauseTests(unittest.TestCase):
    def test_action(self):
        out=analyze_english("Maya reviews the packet.",E,**CTX)
        self.assertEqual(out["status"],"represented")
        self.assertEqual(out["candidates"][0]["meaning"]["predicate_kind"],"action")
    def test_states_and_relations(self):
        for text,kind in [("The packet is not confidential.","state"),("Maya owns the packet.","relation")]:
            out=analyze_english(text,E,**CTX)
            self.assertEqual(out["candidates"][0]["meaning"]["predicate_kind"],kind)
            if kind=="state": self.assertEqual(out["candidates"][0]["meaning"]["polarity"],"negative")
    def test_modal_negation(self):
        m=analyze_english("Maya must not review the packet.",E,**CTX)["candidates"][0]["meaning"]
        self.assertEqual((m["modality"],m["polarity"]),("must","negative"))
    def test_all_roles(self):
        for pred,roles in [("move",dict(karta="Maya",karman="packet",apadana="office",adhikarana="archive")),
                           ("write_with",dict(karta="Maya",karman="packet",karana="pen")),
                           ("email",dict(karta="Maya",karman="packet",sampradana="Jon"))]:
            out=analyze_frame(frame(pred,roles),E,**CTX)
            self.assertEqual(out["status"],"represented")
            self.assertEqual(set(out["candidates"][0]["meaning"]["roles"]),set(roles))
    def test_send_is_ambiguous(self):
        out=analyze_english("Maya sends the packet to Jon.",E,**CTX)
        self.assertEqual(out["status"],"needs_confirmation")
        self.assertEqual({c["meaning"]["predicate"] for c in out["candidates"]},{"email","share","transfer"})
    def test_unresolved_reference_and_wrong_type(self):
        self.assertEqual(analyze_english("Maya reviews the packet.",E[:2],**CTX)["status"],"needs_evidence")
        self.assertEqual(analyze_frame(frame("review",dict(karta="Maya")),E,**CTX)["status"],"inconsistent")
    def test_untrusted_context(self):
        self.assertEqual(analyze_english("Maya reviews the packet.",E+[E[0]],**CTX)["status"],"needs_evidence")
    def test_quantifier_order_and_types(self):
        q=[dict(kind="forall",variable="$x",type="person"),dict(kind="exists",variable="$y",type="document")]
        f=frame("review",dict(karta="$x",karman="$y"),quantifiers=q)
        a=analyze_frame(f,E,**CTX)["candidates"][0]
        b=analyze_frame(dict(f,quantifiers=q[::-1]),E,**CTX)["candidates"][0]
        self.assertNotEqual(a["id"],b["id"])
        self.assertEqual(analyze_frame(dict(f,roles=dict(karta="$y",karman="$x")),E,**CTX)["status"],"inconsistent")
        self.assertEqual(analyze_frame(dict(f,quantifiers=[]),E,**CTX)["status"],"unsupported")
    def test_time_and_guard(self):
        f=frame("review",dict(karta="Maya",karman="packet"),time=dict(kind="before",value="2026-12-22T12:00:00-08:00"),guard=dict(fact="approval-123",when="true"))
        out=analyze_frame(f,E,**CTX)
        self.assertEqual(out["candidates"][0]["meaning"]["guard"],f["guard"])
        self.assertFalse(out["authorized"])
        self.assertEqual(analyze_frame(dict(f,time=dict(kind="before",value="tomorrow")),E,**CTX)["status"],"unsupported")
    def test_fallback_negative_cases(self):
        for text in ("Maya reviews the packet and shares it.","Maya reviews the latest packet.","Maya reviews the packet with Jon.","Maya reviews the packet. Extra.","She reviews the packet.","Maya reviews the packet tomorrow.","Every person reviews the packet.","Maya reviews the packet before 3pm.","Maya may not review the packet.","Maya can not review the packet."):
            self.assertIsNone(parse_english(text),text)
    def test_closed_fields(self):
        f=frame("review",dict(karta="Maya",karman="packet"))
        for bad in (dict(f,unexpected=True),dict(f,quantifiers=[{}]),dict(f,modality=[]),dict(f,predicate="execute")):
            self.assertEqual(analyze_frame(bad,E,**CTX)["status"],"unsupported")
    def test_order_invariance_and_receipt_binding(self):
        f=frame("send",dict(karta="Maya",karman="packet",sampradana="Jon"))
        a=analyze_frame(f,E,**CTX)
        self.assertEqual(a,analyze_frame(f,E[::-1],**CTX))
        q=a["question"]["id"]; selected=a["candidates"][1]["id"]
        def lookup(receipt,session,snapshot,qid):
            return selected if (receipt,session,snapshot,qid)==("valid",CTX["session"],CTX["snapshot"],q) else None
        out=resolve_frame(f,E,receipt="valid",trusted_receipt_lookup=lookup,**CTX)
        self.assertEqual(out["status"],"confirmed")
        self.assertEqual(out["candidates"],[a["candidates"][1]])
        self.assertFalse(out["authorized"])
        for ctx in (dict(CTX,snapshot="changed"),dict(CTX,session="changed")):
            self.assertEqual(resolve_frame(f,E,receipt="valid",trusted_receipt_lookup=lookup,**ctx)["status"],"needs_confirmation")
        self.assertEqual(resolve_frame(f,E,receipt=selected,trusted_receipt_lookup=lookup,**CTX)["status"],"needs_confirmation")
    def test_exhaustive_cartesian_product(self):
        # Independent expected set over all finite catalog cardinalities 0..3.
        for a,b,c in itertools.product(range(4),repeat=3):
            catalog=[Entity("a"+str(i),"person",("A",),"a") for i in range(a)]+[Entity("b"+str(i),"document",("B",),"b") for i in range(b)]+[Entity("c"+str(i),"person",("C",),"c") for i in range(c)]
            f=frame("send",dict(karta="A",karman="B",sampradana="C"))
            result=analyze_frame(f,catalog,**CTX)
            actual={(m["meaning"]["predicate"],m["meaning"]["roles"]["karta"]["id"],m["meaning"]["roles"]["karman"]["id"],m["meaning"]["roles"]["sampradana"]["id"]) for m in result["candidates"]}
            expected=set(itertools.product(("email","share","transfer"),("a"+str(i) for i in range(a)),("b"+str(i) for i in range(b)),("c"+str(i) for i in range(c))))
            self.assertEqual(expected,actual)
            self.assertEqual(len(actual),len(result["candidates"]))
            self.assertFalse(result["executed"])
    def test_resource_limit_never_truncates(self):
        catalog=[Entity(str(i),"person",("A","C"),"x") for i in range(40)]+[Entity("b"+str(i),"document",("B",),"y") for i in range(4)]
        o=analyze_frame(frame("send",dict(karta="A",karman="B",sampradana="C")),catalog,**CTX)
        self.assertEqual(o["status"],"unsupported")
        self.assertEqual(o["candidates"],[])
    def test_input_mutation_cannot_change_resolved_meaning(self):
        f=frame("review",dict(karta="Maya",karman="packet"),guard=dict(fact="approval-123",when="true"))
        o=analyze_frame(f,E,**CTX)
        f["guard"]["when"]="false"
        self.assertEqual(o["candidates"][0]["meaning"]["guard"]["when"],"true")
    def test_scl_iast_role_tagged_roundtrip(self):
        f=frame("email",dict(karta="Maya",karman="packet",sampradana="Jon"),speech_act="request",modality="must")
        source=render_scl(f)
        self.assertIn("kartā=",source)
        self.assertEqual(parse_scl(source),f)
        self.assertEqual(analyze_scl(source,E,**CTX)["candidates"],analyze_frame(f,E,**CTX)["candidates"])
        self.assertIsNone(parse_scl(source+" extra"))
        self.assertIsNone(parse_scl(source.replace('kartā="Maya"','kartā="Maya"; kartā="Jon"')))
    def test_workplace_integration(self):
        p=dict(language="english",source="Maya reviews the packet.",context={})
        o=analyze_workplace(p,[Document("v1","Packet",("packet",),provenance="file:v1")],people=[Person("maya","Maya",("Maya",),"dir:maya")],**CTX)
        self.assertEqual(o["route"],"rc6_clause_review")
        self.assertFalse(o["clause_review"]["authorized"])

if __name__=="__main__": unittest.main()
