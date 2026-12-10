"""Resolver invariants, adversarial witnesses and real adapter integration."""
from copy import deepcopy
from itertools import permutations
import unittest

from grammar.rule_resolution_rc4 import resolve, resolve_menu, menu_model, verify_report
from rc4_rule_resolution_demo import run


def model():
    return dict(target="one",stage=1,
        scopes={"parent":dict(parent=None,targets=["one","two"],requires={"segment_valid":True}),
                "child":dict(parent="parent",targets=["one"],requires={"local_condition":True}),
                "sibling":dict(parent="parent",targets=["two"],requires={})},
        facts={"segment_valid":dict(value=True,stage=0),"local_condition":dict(value=True,stage=0)},
        candidates={"default":dict(scope="parent",value="default",requires={}),
                    "exception":dict(scope="child",value="specific",requires={}),
                    "unrelated":dict(scope="sibling",value="default",requires={})},
        exceptions={"named":dict(by="exception",suppresses="default",reason="explicit contained exception")})


class ResolverTests(unittest.TestCase):
    def test_integrations(self):
        self.assertEqual(run()["passed"],12)

    def test_real_exception_inherited_premises_and_sibling_exit(self):
        m=model()
        r=resolve(m)
        self.assertEqual((r["status"],r["selected"]["value"]),("selected","specific"))
        self.assertEqual(r["decisions"]["exception"]["lineage"],["parent","child"])
        self.assertEqual({p["source"] for p in r["decisions"]["exception"]["premises"]},{"scope:parent","scope:child"})
        self.assertEqual(r["decisions"]["default"]["suppressed_by"][0]["exception"],"named")
        self.assertEqual(r["decisions"]["unrelated"]["decision"],"out_of_scope")
        m["target"]="two"
        r=resolve(m)
        self.assertEqual(r["selected"]["sources"],["default","unrelated"])
        self.assertEqual(r["decisions"]["exception"]["decision"],"out_of_scope")

    def test_ineligible_exception_does_not_suppress_and_order_is_not_rank(self):
        m=model()
        m["facts"]["local_condition"]["value"]=False
        r=resolve(m)
        self.assertEqual(r["selected"]["value"],"default")
        self.assertEqual(r["decisions"]["exception"]["decision"],"premise_not_met")
        m["facts"]["local_condition"]["value"]=True
        m["exceptions"]={}
        expected=resolve(m)
        self.assertEqual(expected["status"],"clarification_required")
        for ordering in permutations(m["candidates"]):
            reordered={**m,"candidates":{key:m["candidates"][key] for key in ordering}}
            self.assertEqual(resolve(reordered),expected)

    def test_pending_and_missing_are_not_guessed_or_leaked(self):
        m=model()
        m["facts"]["local_condition"].update(value="future-value",stage=2)
        r=resolve(m)
        self.assertEqual(r["status"],"needs_evidence")
        self.assertNotIn("selected",r)
        self.assertNotIn("future-value",str(r))
        del m["facts"]["local_condition"]
        self.assertIn("missing",{x["test"] for x in resolve(m)["decisions"]["exception"]["premises"]})
        m["facts"]["segment_valid"]["value"]=False
        self.assertEqual(resolve(m)["status"],"no_reading")

    def test_only_surviving_exceptions_can_suppress(self):
        m=model()
        m["candidates"]["unrelated"]=dict(scope="parent",value="third",requires={})
        m["exceptions"]["other"]=dict(by="default",suppresses="unrelated",reason="default defeats another proposal")
        r=resolve(m)
        self.assertEqual(r["status"],"clarification_required")
        self.assertEqual({item["value"] for item in r["surviving"]},{"specific","third"})

    def test_reject_cycles_bad_lineage_and_cross_sibling_edges(self):
        for fault in ("scopes_cycle","scope_widen","unknown_parent","sibling_override","edge_cycle","unknown_candidate"):
            m=model()
            if fault=="scopes_cycle":
                m["scopes"]["parent"]["parent"]="child"
            elif fault=="scope_widen":
                m["scopes"]["child"]["targets"].append("outside")
            elif fault=="unknown_parent":
                m["scopes"]["child"]["parent"]="unknown"
            elif fault=="sibling_override":
                m["exceptions"]["cross"]=dict(by="exception",suppresses="unrelated",reason="out of branch")
            elif fault=="unknown_candidate":
                m["exceptions"]["named"]["by"]="missing"
            else:
                m["candidates"]["default"]["scope"]="child"
                m["exceptions"]["cycle"]=dict(by="default",suppresses="exception",reason="cycle")
            with self.subTest(fault=fault),self.assertRaises(ValueError):
                resolve(m)

    def test_typed_semantic_equality_and_replay(self):
        r=resolve_menu([True,1,True])
        self.assertEqual(r["status"],"clarification_required")
        self.assertEqual(r["surviving"][0]["sources"],["option_000","option_002"])
        m=menu_model([1])
        original=resolve(m)
        self.assertTrue(verify_report(m,original))
        forged=deepcopy(original)
        forged["selected"]["value"]=True
        self.assertFalse(verify_report(m,forged))
        with self.assertRaises(ValueError):
            resolve_menu([{1:"not a JSON string key"}])

    def test_already_excluded_rule_never_gets_a_false_exception_reason(self):
        m=model()
        m["candidates"]["default"]["requires"]={"segment_valid":False}
        r=resolve(m)
        self.assertEqual(r["decisions"]["default"]["decision"],"premise_not_met")
        self.assertNotIn("suppressed_by",r["decisions"]["default"])


if __name__=="__main__":
    unittest.main()
