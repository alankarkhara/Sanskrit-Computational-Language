from copy import deepcopy
import unittest
from core080.rc3 import review_workflow,execute_workflow,evaluate_predicate,execute_objects
from validate_verbs import base,review,approved
from validate_objects import fixture
from core080.typed_objects import message
from core080.grounded089 import Ed25519PrivateKey,pubkey,sign


class ClarificationTests(unittest.TestCase):
    def test_explicit_arguments_are_immutable(self):
        c=base()
        c["request"]="Rama translates letterB into English as edition."
        actor,auth=Ed25519PrivateKey.generate(),Ed25519PrivateKey.generate()
        for answers in ({"1.language":"Sanskrit"},{"1.output":"other"},
                        {"1.language":"Sanskrit","1.output":"other"}):
            c["answers"]=answers
            for op in (lambda:review(c),lambda:execute_workflow(c,approved(c,actor,auth),{"Rama":pubkey(actor)},pubkey(auth))):
                with self.subTest(answers=answers), self.assertRaisesRegex(ValueError,"explicit argument"):
                    op()

    def test_missing_recipient_then_document(self):
        c=base()
        r=lambda answers:review_workflow("Rama gives the letter.",c["documents"],["Sita","Rama"],answers)
        self.assertEqual(r({})["candidates"],["Sita"])
        self.assertEqual(r({"1.recipient":"Sita"})["candidates"],["letterA","letterB"])
        self.assertEqual(r({"1.recipient":"Sita","1":"letterB"})["steps"],
                         [dict(actor="Rama",verb="give",object="letterB",recipient="Sita")])

    def test_missing_actor(self):
        r=review_workflow([dict(verb="read",object="letterB")],{"letterB":"x"},["Sita","Rama"])
        self.assertEqual(r["answer_key"],"1.actor")


class PredicateTests(unittest.TestCase):
    def setUp(self):
        self.c=fixture()
        self.c["types"]["Switch"]=dict(state={"on":"boolean"},operations={"inspect":{"effect":"observe","evidence":["on"]}})
        self.c["objects"]["sw"]=dict(type="Switch",holders=["Sita"],state={"on":True})
        keys={p:Ed25519PrivateKey.generate() for p in ("Sita","Rama","authority")}
        self.owners={p:pubkey(keys[p]) for p in ("Sita","Rama")}
        self.auth=pubkey(keys["authority"])
        def run():
            msg=message(self.c)
            proofs=dict(policy=sign(keys["authority"],["policy",msg]),
                        actors={p:sign(keys[p],["actor",p,msg]) for p in self.owners})
            return execute_objects(self.c,proofs,self.owners,self.auth)
        self.run_case=run
        self.record=run()

    def query(self,q,n):
        return evaluate_predicate(self.record,self.c,self.owners,self.auth,q,after_step=n)

    def test_transfer_and_frame(self):
        for n in range(5):
            for p in self.owners:
                self.assertEqual(self.query(dict(predicate="held_by",object="sensor17",person=p),n),
                                 p==("Sita" if n<3 else "Rama"))
            self.assertTrue(self.query(dict(predicate="is_on",object="sw"),n))

    def test_denied_step_preserves_truth(self):
        self.c["grants"].pop(2)
        self.record=self.run_case()
        self.assertEqual([e["status"] for e in self.record["events"]][-2:],["denied","blocked"])
        self.assertTrue(self.query(dict(predicate="held_by",object="sensor17",person="Sita"),4))

    def test_invalid_queries_and_tamper(self):
        for q,n in [(dict(predicate="is_on",object="letterB"),0),(dict(predicate="is_on",object="sw"),5),
                    (dict(predicate="is_on",object="unknown"),0)]:
            with self.assertRaises(ValueError):
                self.query(q,n)
        self.record["events"][2]["holders_after"]=["Sita"]
        with self.assertRaisesRegex(ValueError,"unverified"):
            self.query(dict(predicate="is_on",object="sw"),0)


class RulesRegistryTests(unittest.TestCase):
    def test_rule_traceability(self):
        import importlib
        from pathlib import Path
        from core080.rc3 import operational_rules
        root=Path(__file__).resolve().parents[1]
        rules=operational_rules()["rules"]
        self.assertEqual(len(rules),len({r["id"] for r in rules}))
        for r in rules:
            with self.subTest(rule=r["id"]):
                mod,func=r["implementation"].rsplit(".",1)
                self.assertTrue(callable(getattr(importlib.import_module(mod),func)))
                self.assertIn(r["assertion"],(root/r["test"]).read_text())

    def test_standard_library_decisions(self):
        from core080.operational_rules import _standard_library,apply_rule,list_rules
        for r in list_rules()["rules"]:
            self.assertIn(r["scl_function"],_standard_library())
        for oid,to,expected in (("letterB","Rama",True),("letterA","Rama",False),("letterB","Sita",False)):
            self.assertEqual(apply_rule("delivery_binding",karma="letterB",sampradāna="Rama",
                                        receipt_object=oid,receipt_recipient=to),expected)
        for roles in ({"count":True},{},{"unknown":1}):
            with self.assertRaises(ValueError):
                apply_rule("unique_reference",**roles)

    def test_user_program_import(self):
        from core080.language import execute,SclError
        from pathlib import Path
        sample=Path(__file__).resolve().parents[1]/"core080"/"examples"/"rc3_handover.scl"
        self.assertEqual(execute(sample.read_text()),[True,False])
        for source in ("(krama (upayoga unknown))",
                       "(krama (upayoga rc3_rules) (upayoga rc3_rules))",
                       "(krama (upayoga rc3_rules) (kārya delivery_binding () Bool satya))"):
            with self.assertRaises(SclError):
                execute(source)
