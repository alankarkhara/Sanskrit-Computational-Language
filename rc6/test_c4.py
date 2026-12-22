import unittest
from unittest.mock import patch
from rc6.sandhi_c4 import analyze as split,_boundary
from rc6.clause_c4 import analyze,resolve,compound_report
from rc6.clause_c3 import analyze_sanskrit as c3
from rc6.clause import Entity
from rc6.test_c3 import ES,CTX
CAT=ES+[Entity("letter","document",("patra",),"fictional:l")]
VOC=["pustakam","rāmaḥ","na","paṭhati"]
class C4Tests(unittest.TestCase):
    def test_multi_boundary_spaced(self):
        r=split("pustakaṃ rāmo na paṭhati",VOC)
        self.assertEqual(r["status"],"single")
        x=r["readings"][0]
        self.assertEqual(x["parts"],VOC)
        self.assertEqual(x["replay"],r["normalized_source"])
        self.assertEqual([w["rules"] for w in x["witnesses"]],[["8.3.23"],["6.1.114","6.1.87"],[]])
    def test_multi_boundary_fused(self):
        r=split("pustakaṃrāmona paṭhati",VOC)
        self.assertEqual(r["status"],"single")
        self.assertEqual(r["readings"][0]["parts"],VOC)
    def test_ambiguous_whole_and_splits(self):
        r=split("rāmātra",["rāma","rāmā","atra","rāmātra"])
        self.assertEqual(r["status"],"ambiguous")
        self.assertEqual({tuple(x["parts"]) for x in r["readings"]},{("rāma","atra"),("rāmā","atra"),("rāmātra",)})
    def test_inherited_vowel_and_consonant(self):
        for s,v,id_ in [("dadhyatra",["dadhi","atra"],"6.1.77"),("tadatra",["tat","atra"],"8.2.39"),("tacca",["tat","ca"],"8.4.40"),("rāmeva",["rāma","iva"],"6.1.87"),("rāmaiva",["rāma","eva"],"6.1.88"),("rāmaiti",["rāma","iti"],None)]:
            r=split(s,v)
            if id_ is None:self.assertEqual(r["status"],"unsupported");continue
            self.assertEqual(r["status"],"single",s)
            self.assertIn(id_,r["readings"][0]["witnesses"][0]["rules"])
    def test_replay_finite_pair_grid(self):
        vocab=["rāmaḥ","na","pustakam","paṭhati","dadhi","atra","tat","ca","rāma","iva","rāmā"]
        for a in vocab:
            for b in vocab:
                for prefix,tail,rules,mode in _boundary(a,b):
                    r=split(prefix+tail,[a,b])
                    self.assertIn([a,b],[x["parts"] for x in r["readings"]],(a,b,mode))
                    self.assertTrue(all(x["replay"]==r["normalized_source"] for x in r["readings"]))
    def test_no_arbitrary_concatenation_or_visarga_guess(self):
        self.assertEqual(split("rāmaḥpustakam",["rāmaḥ","pustakam"])["status"],"unsupported")
        self.assertEqual(split("so na",["saḥ","na"])["status"],"unsupported")
    def test_limits_fail_closed(self):
        with patch("rc6.sandhi_c4.MAX_STATES",1):
            r=split("pustakaṃ rāmo na paṭhati",VOC)
            self.assertEqual((r["status"],r["readings"]),("limit_exceeded",[]))
        with patch("rc6.sandhi_c4.MAX_PATHS",1):
            r=split("rāmātra",["rāma","rāmā","atra","rāmātra"])
            self.assertEqual((r["status"],r["readings"]),("limit_exceeded",[]))
    def test_connected_clause_preserves_tam_polarity(self):
        r=analyze("pustakaṃ rāmo na paṭhati",CAT,vocabulary=VOC,**CTX)
        self.assertEqual(r["status"],"represented")
        old=c3(" ".join(VOC),CAT,**CTX)
        self.assertEqual(r["candidates"],old["candidates"])
        self.assertEqual(r["candidates"][0]["meaning"]["polarity"],"negative")
    def test_no_selection_by_parse_success(self):
        s="pustakaṃrāmona paṭhati"
        r=analyze(s,CAT,vocabulary=VOC+["pustakaṃrāmona"],**CTX)
        self.assertEqual(r["status"],"grammar_ambiguous")
        self.assertEqual(r["candidates"],[])
    def test_compound_head_and_external_preserved(self):
        r=compound_report("pītāmbaram")
        self.assertEqual({x["referent"]["scope"] for x in r["readings"]},{"head","external"})
        o=analyze("rāmaḥ pītāmbaram paṭhati",CAT,**CTX)
        self.assertEqual(o["status"],"grammar_ambiguous")
        self.assertEqual(len(o["grammar"]["pītāmbaram"]),2)
    def test_compound_grounding_required(self):
        s="rājapuruṣaḥ pustakam paṭhati";r=compound_report("rājapuruṣaḥ")["readings"][0]
        self.assertEqual(analyze(s,CAT,**CTX)["status"],"needs_evidence")
        self.assertEqual(analyze(s,CAT,compound_bindings={r["id"]:"book"},**CTX)["status"],"needs_evidence")
        o=analyze(s,CAT,compound_bindings={r["id"]:"rama"},**CTX)
        self.assertEqual(o["status"],"represented")
        m=o["candidates"][0]["meaning"]
        self.assertEqual(m["roles"]["karta"]["id"],"rama")
        self.assertEqual(m["compound_relation"]["member_lemmas"],["rājan","puruṣa"])
        self.assertEqual(m["compound_relation"]["scope"],"head")
    def test_external_compound_grounded(self):
        r=compound_report("pītāmbaraḥ")["readings"][0]
        o=analyze("pītāmbaraḥ pustakam paṭhati",CAT,compound_bindings={r["id"]:"rama"},**CTX)
        self.assertEqual(o["status"],"represented")
        self.assertEqual(o["candidates"][0]["meaning"]["compound_relation"]["scope"],"external")
    def test_group_and_lexical_negative_not_direct_action(self):
        for s in ("devadattayajñadattau pustakam paṭhataḥ","rāmaḥ apramāṇitam paṭhati"):
            self.assertEqual(analyze(s,CAT,**CTX)["status"],"unsupported")
    def test_nonfinite_prior_and_purpose(self):
        prior=analyze("rāmaḥ pustakam paṭhitvā patram paṭhati",CAT,**CTX)
        purpose=analyze("rāmaḥ pustakam paṭhitum patram paṭhati",CAT,**CTX)
        for r in (prior,purpose):
            self.assertEqual(r["status"],"represented")
            m=r["candidates"][0]["meaning"];rel=m["event_relation"]
            self.assertEqual(rel["nonfinite"]["roles"]["karta"],m["roles"]["karta"])
            self.assertFalse(rel["causation_inferred"]);self.assertIsNone(rel["absolute_time"])
        self.assertEqual(prior["candidates"][0]["meaning"]["event_relation"]["kind"],"prior_to")
        self.assertEqual(purpose["candidates"][0]["meaning"]["event_relation"]["nonfinite_completion"],"not_asserted")
        self.assertNotEqual(prior["candidates"][0]["id"],purpose["candidates"][0]["id"])
    def test_lyap_and_writing(self):
        for word,pred in [("ādāya","take"),("likhitvā","write"),("lekhitum","write")]:
            o=analyze(f"rāmaḥ pustakam {word} patram apaṭhat",CAT,**CTX)
            self.assertEqual(o["status"],"represented")
            self.assertEqual(o["candidates"][0]["meaning"]["event_relation"]["nonfinite"]["predicate"],pred)
        self.assertEqual(analyze("rāmaḥ pustakam ādāya patram paṭhati",CAT,**CTX)["grammar"]["rule_ids"],["3.4.21","7.1.37"])
    def test_nonfinite_missing_evidence_and_unsupported_scope(self):
        self.assertEqual(analyze("rāmaḥ patram paṭhitvā pustakam paṭhati",ES,**CTX)["status"],"needs_evidence")
        for s in ["rāmaḥ pustakam paṭhitvā patram na paṭhati","rāmaḥ pustakam paṭhitvā patram paṭhatu","rāmaḥ pustakam paṭhitvā patram paṭhet","pustakam paṭhitvā patram paṭhati","rāmaḥ pustakam paṭhitvā sītā patram paṭhati"]:
            self.assertEqual(analyze(s,CAT,**CTX)["status"],"unsupported",s)
    def test_nonfinite_cross_product_and_receipt(self):
        es=CAT+[Entity("other","document",("pustaka",),"fictional:o")]
        s="rāmaḥ pustakam paṭhitvā patram sītāyai preṣayati"
        o=analyze(s,es,**CTX)
        self.assertEqual(o["status"],"needs_confirmation")
        self.assertEqual(len(o["candidates"]),6)
        key=o["candidates"][0]["id"];q=o["question"]["id"]
        lookup=lambda receipt,sess,snap,qid:key if (receipt,sess,snap,qid)==("ok","s","x",q) else None
        self.assertEqual(resolve(s,es,receipt="ok",trusted_receipt_lookup=lookup,**CTX)["status"],"confirmed")
        self.assertEqual(resolve(s,es,receipt="ok",trusted_receipt_lookup=lookup,session="s",snapshot="different")["status"],"needs_confirmation")
    def test_no_execution_for_any_branch(self):
        for s in ("rāmaḥ pustakam paṭhati","rāmaḥ pustakam paṭhitvā patram paṭhati","rājapuruṣaḥ pustakam paṭhati","rāmaḥ pītāmbaram paṭhati","unknown"):
            r=analyze(s,CAT,**CTX);self.assertFalse(r["authorized"]);self.assertFalse(r["executed"])
if __name__=="__main__":unittest.main()
