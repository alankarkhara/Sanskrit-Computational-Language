import unittest,itertools
from unittest.mock import patch
from rc6.panini_c5 import license_special
from rc6.clause_c5 import analyze_sanskrit,analyze_tree,analyze_english,resolve_tree
from rc6.clause import Entity
from rc6.test_c4 import CAT,CTX
from rc6.c5_catalog import build,summary
from rc6.workplace import analyze_workplace
from rc6.review import Document
from rc6.workflow import Person
def leaf(s,lang="en",**opts):
    return dict(op="leaf",source=s,language=lang,**({"options":opts} if opts else {}))
A=leaf("Maya reads the packet.")
B=leaf("Jon reviews the packet.")
def node(op,*args):return dict(op=op,args=list(args))
class C5Tests(unittest.TestCase):
    def test_special_case_truth_table(self):
        contexts=[("2.3.37",dict(unexpressed=True,event_marks_main_event=True,background_participant=True),"saptamī"),
                  ("2.3.50",dict(unexpressed=True,residual_nominal_relation=True,verbal_karaka=False),"ṣaṣṭhī")]
        for rid,valid,case in contexts:
            for vals in itertools.product([True,False,None],repeat=3):
                p=dict(zip(valid,vals));r=license_special(rid,p)
                expect="licensed" if p==valid else "unsupported" if any(v is not None and v!=valid[k] for k,v in p.items()) else "needs_evidence"
                self.assertEqual(r["status"],expect)
                self.assertEqual(r["cases"],[case] if expect=="licensed" else [])
    def test_group_scope_and_agreement(self):
        source="rāmaḥ sītā ca pustakam paṭhataḥ"
        a=analyze_sanskrit(source,CAT,**CTX)
        self.assertEqual(a["status"],"needs_clarification")
        self.assertEqual(a["evidence"]["number"]["vacana"],"dvivacana")
        for bad in ["rāmaḥ sītā ca pustakam paṭhati","rāmaḥ sītā ca pustakam paṭhatu","rāmaḥ sītā ca pustakam apaṭhan"]:
            self.assertEqual(analyze_sanskrit(bad,CAT,**CTX)["status"],"unsupported")
    def test_group_distribution_not_equated(self):
        src="rāmaḥ sītā ca pustakam paṭhataḥ"
        a=analyze_sanskrit(src,CAT,distribution="collective",**CTX)
        b=analyze_sanskrit(src,CAT,distribution="all_combinations",**CTX)
        self.assertEqual((a["status"],b["status"]),("represented","represented"))
        self.assertNotEqual(a["candidates"][0]["id"],b["candidates"][0]["id"])
        self.assertIsNone(a["candidates"][0]["meaning"]["explicit_pairs"])
        self.assertEqual(len(b["candidates"][0]["meaning"]["explicit_pairs"]),2)
    def test_two_group_roles_and_pairing(self):
        src="rāmaḥ sītā ca pustakam patram ca paṭhataḥ"
        a=analyze_sanskrit(src,CAT,distribution="paired",**CTX)
        b=analyze_sanskrit(src,CAT,distribution="all_combinations",**CTX)
        self.assertEqual(len(a["candidates"][0]["meaning"]["explicit_pairs"]),2)
        self.assertEqual(len(b["candidates"][0]["meaning"]["explicit_pairs"]),4)
        self.assertEqual(analyze_sanskrit("rāmaḥ pustakam patram ca paṭhati",CAT,distribution="paired",**CTX)["status"],"unsupported")
    def test_group_identity_ambiguity(self):
        e=CAT+[Entity("other","person",("rāma",),"fictional:o")]
        o=analyze_sanskrit("rāmaḥ sītā ca pustakam paṭhataḥ",e,distribution="collective",**CTX)
        self.assertEqual(o["status"],"needs_confirmation");self.assertEqual(len(o["candidates"]),2)
        self.assertEqual(analyze_sanskrit("rāmaḥ rāmaḥ ca pustakam paṭhataḥ",CAT,distribution="collective",**CTX)["status"],"needs_evidence")
    def test_genitive_evidence(self):
        s="rāmaḥ sītāyāḥ pustakam paṭhati"
        self.assertEqual(analyze_sanskrit(s,CAT,**CTX)["status"],"needs_clarification")
        a=analyze_sanskrit(s,CAT,genitive_relation="owner_of_object",**CTX)
        b=analyze_sanskrit(s,CAT,genitive_relation="associated_with_object",**CTX)
        self.assertEqual(a["status"],"represented")
        self.assertEqual(a["evidence"]["case_license"]["cases"],["ṣaṣṭhī"])
        self.assertEqual(a["candidates"][0]["meaning"]["nominal_relation"]["related_person"]["id"],"sita")
        self.assertNotEqual(a["candidates"][0]["id"],b["candidates"][0]["id"])
    def test_participle(self):
        a=analyze_sanskrit("rāmaḥ arjayan vasati",CAT,**CTX)
        self.assertEqual(a["status"],"represented")
        self.assertEqual(a["candidates"][0]["meaning"]["participial_relation"]["kind"],"purpose_expressed_in_text")
        b=analyze_sanskrit("rāmaḥ harim paśyan gacchati",CAT,**CTX)
        self.assertEqual(b["status"],"needs_clarification")
        c=analyze_sanskrit("yavanā śayānāḥ bhuñjate",CAT,**CTX)
        self.assertEqual(c["status"],"needs_evidence")
    def test_locative_absolute(self):
        a=analyze_sanskrit("goṣu duhyamānāsu rāmaḥ gataḥ",CAT,**CTX)
        self.assertEqual(a["status"],"needs_evidence")
        self.assertEqual(a["evidence"]["case_license"]["cases"],["saptamī"])
        self.assertEqual(a["evidence"]["readings"][0]["relation"]["actor_relationship"],"separate_event_roles_no_shared_actor_inferred")
    def test_scope_different_ids(self):
        for op in ("and","or","implies","before","because"):
            r=analyze_tree(node(op,A,B),CAT,**CTX)
            self.assertEqual(r["status"],"represented")
            self.assertEqual(r["candidates"][0]["meaning"]["op"],op)
        a=analyze_tree(dict(op="not",arg=dict(op="modal",modal="must",arg=A)),CAT,**CTX)
        b=analyze_tree(dict(op="modal",modal="must",arg=dict(op="not",arg=A)),CAT,**CTX)
        self.assertNotEqual(a["candidates"][0]["id"],b["candidates"][0]["id"])
    def test_recursive_tree_and_temporal_direction(self):
        x=node("implies",node("and",A,B),dict(op="modal",modal="may",arg=node("before",A,B)))
        a=analyze_tree(x,CAT,**CTX)
        self.assertEqual(a["status"],"represented")
        m=a["candidates"][0]["meaning"]
        self.assertEqual(m["args"][1]["args"][0]["op"],"before")
        self.assertNotEqual(analyze_tree(node("before",A,B),CAT,**CTX)["candidates"],analyze_tree(node("before",B,A),CAT,**CTX)["candidates"])
    def test_exhaustive_product_and_evidence_narrowing(self):
        # Independent finite products over explicit per-leaf candidates; no
        # repeated-label coreference assumption in this scope.
        for n,m in itertools.product(range(1,4),repeat=2):
            catalog=[Entity("maya"+str(i),"person",("Maya",),"fictional:m"+str(i)) for i in range(n)]+[Entity("jon"+str(i),"person",("Jon",),"fictional:j"+str(i)) for i in range(m)]+[Entity("packet","document",("packet",),"fictional:p")]
            t=node("and",A,B)
            a=analyze_tree(t,catalog,**CTX)
            self.assertEqual(len(a["candidates"]),n*m)
            ids={c["id"] for c in a["candidates"]}
            narrowed=analyze_tree(t,[e for e in catalog if e.key in ("maya0","jon0","packet")],**CTX)
            self.assertEqual(len(narrowed["candidates"]),1)
            self.assertTrue({c["id"] for c in narrowed["candidates"]}<=ids)
    def test_composition_not_skip_unresolved_child(self):
        x=node("and",A,leaf("Maya reads the latest packet."))
        a=analyze_tree(x,CAT,**CTX)
        self.assertEqual(a["status"],"unsupported");self.assertEqual(a["candidates"],[])
        x=node("and",A,leaf("rāmaḥ sītā ca pustakam paṭhataḥ","sa"))
        a=analyze_tree(x,CAT,**CTX)
        self.assertEqual(a["status"],"needs_clarification");self.assertEqual(a["candidates"],[])
    def test_tree_limits_fail_closed(self):
        with patch("rc6.clause_c5.MAX_CANDIDATES",1):
            e=CAT+[Entity("other","person",("Maya",),"fictional:o")]
            r=analyze_tree(node("and",A,B),e,**CTX)
            self.assertEqual(r["status"],"limit_exceeded");self.assertEqual(r["candidates"],[])
        with patch("rc6.clause_c5.MAX_DEPTH",1):
            self.assertEqual(analyze_tree(node("and",A,B),CAT,**CTX)["status"],"limit_exceeded")
        cyclic=dict(op="not");cyclic["arg"]=cyclic
        self.assertEqual(analyze_tree(cyclic,CAT,**CTX)["status"],"unsupported")
    def test_logic_rejects_request_as_proposition(self):
        self.assertEqual(analyze_tree(node("and",A,leaf("guruḥ pustakam paṭhatu","sa")),CAT,**CTX)["status"],"unsupported")
    def test_two_clause_adapter(self):
        for s,op in [("If Maya reads the packet, then Jon reviews the packet.","implies"),("Maya reads the packet before Jon reviews the packet.","before"),("Maya reads the packet because Jon reviews the packet.","because"),("Maya reads the packet or Jon reviews the packet.","or")]:
            a=analyze_english(s,CAT,**CTX)
            self.assertEqual(a["status"],"represented",s)
            self.assertEqual(a["candidates"][0]["meaning"]["op"],op)
        self.assertEqual(analyze_english("Maya reads the packet and Jon reviews the packet or Maya drafts the packet.",CAT,**CTX)["status"],"unsupported")
    def test_mixed_language_tree(self):
        r=analyze_tree(node("before",A,leaf("rāmaḥ pustakam paṭhitvā patram paṭhati","sa")),CAT,**CTX)
        self.assertEqual(r["status"],"represented")
        self.assertEqual(r["candidates"][0]["meaning"]["args"][1]["clause"]["event_relation"]["kind"],"prior_to")
    def test_protected_tree_confirmation(self):
        es=CAT+[Entity("other","document",("packet",),"fictional:o")]
        t=node("and",A,B);r=analyze_tree(t,es,**CTX)
        self.assertEqual(len(r["candidates"]),4)
        q=r["question"]["id"];selected=r["candidates"][0]["id"]
        lookup=lambda token,session,snapshot,qid:selected if (token,session,snapshot,qid)==("ok","s","x",q) else None
        self.assertEqual(resolve_tree(t,es,receipt="ok",trusted_receipt_lookup=lookup,**CTX)["status"],"confirmed")
        self.assertEqual(resolve_tree(t,es,receipt="ok",trusted_receipt_lookup=lookup,session="s",snapshot="new")["status"],"needs_confirmation")
    def test_workplace_route(self):
        p=dict(language="english",source="If Maya reads the packet, then Jon reviews the packet.",context={})
        docs=[Document("book","Packet",("packet",),provenance="d")]
        people=[Person("rama","Maya",("Maya",),"a"),Person("sita","Jon",("Jon",),"b")]
        o=analyze_workplace(p,docs,people=people,**CTX)
        self.assertEqual(o["route"],"rc6_c5_clause_review")
        self.assertFalse(o["clause_review"]["authorized"])
    def test_catalog_counts(self):
        s=summary(build())
        self.assertEqual((s["edition_ids"],s["distinct_linked_ids"],s["conservative_direct_ids"]),(3983,129,34))
        self.assertEqual(len(set(s["direct_rule_ids"])),34)
    def test_no_execution(self):
        for r in [analyze_tree(node("and",A,B),CAT,**CTX),analyze_sanskrit("rāmaḥ sītā ca pustakam paṭhataḥ",CAT,distribution="collective",**CTX),analyze_english("Maya reads the packet or Jon reviews the packet.",CAT,**CTX)]:
            self.assertFalse(r["authorized"]);self.assertFalse(r["executed"])
if __name__=="__main__":unittest.main()
