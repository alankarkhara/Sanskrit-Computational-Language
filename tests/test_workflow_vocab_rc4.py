from copy import deepcopy
from pathlib import Path
import json,subprocess,sys,unittest
from grammar.clause_tam_rc4 import analyze_clause,verify_clause_analysis
from grammar.workflow_vocab_rc4 import vocabulary,noun_declarations,analysis_profiles
from grammar.nominal_productive_rc4 import nominal_analyses
from core080.paragraph_rc4 import parse_paragraph,review,approval,execute,replay
from core080.grounded089 import Ed25519PrivateKey,sign,pubkey

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/"rc4_examples"

class WorkflowVocabulary(unittest.TestCase):
    def setUp(self):
        self.snapshot=json.loads((EX/"snapshot_workflow.json").read_text())
        self.task=parse_paragraph((EX/"workflow_send.scl").read_text())
        self.rama=Ed25519PrivateKey.generate();self.auth=Ed25519PrivateKey.generate()
        self.owners={"Rama":pubkey(self.rama)}
        self.policy=pubkey(self.auth)
    def simulate(self):
        plan=review(self.task,self.snapshot)
        proofs={"policy":sign(self.auth,approval("policy",plan)),"actors":{"Rama":sign(self.rama,approval("actor",plan,"Rama"))}}
        return execute(self.task,self.snapshot,{},proofs,self.owners,self.policy)
    def test_curated_scope_is_complete_as_a_vocabulary_not_as_effects(self):
        out=vocabulary()
        self.assertEqual({x["operation"] for x in out["verbs"]},{"send","receive","read","write","verify","approve","decline","schedule","cancel","retry"})
        for r in out["verbs"]:
            self.assertTrue(r["sources"])
        for lemma in noun_declarations():
            self.assertIsInstance(lemma,str)
        self.assertTrue(any(x["lemma"]=="patra" for x in nominal_analyses("patram",noun_declarations())))
    def test_decision_request_report_obligation_are_separate(self):
        fixtures=[
          ("rāmaḥ patram anumodayatu","directive"),
          ("patram anumoditam","approval_report"),
          ("patram anumodayitavyam","approval_obligation"),
        ]
        for speech,force in fixtures:
            with self.subTest(speech=speech):
                seen=analyze_clause(speech)
                self.assertEqual(seen["force_classes"],[force])
                self.assertTrue(all(x["finite_verb"]["execution_class"]=="authority_language" for x in seen["analyses"]))
                self.assertTrue(verify_clause_analysis(seen))
                for field in ("command_clause","clause"):
                    self.task["steps"][0].pop("command_clause",None)
                    self.task["steps"][0].pop("clause",None)
                    self.task["steps"][0][field]=speech
                    with self.assertRaisesRegex(ValueError,"cannot create an action"):
                        review(self.task,self.snapshot)
    def test_dispatch_requires_real_signed_policy_and_custody(self):
        plan=review(self.task,self.snapshot)
        self.assertEqual(plan["steps"][0]["linguistic"]["analysis"]["finite_verb"]["workflow_concept"],"send")
        self.assertEqual(plan["steps"][0]["recipient"],"Sita")
        with self.assertRaises(ValueError):
            execute(self.task,self.snapshot,{},{"policy":"anumoditam","actors":{"Rama":"anumoditam"}},self.owners,self.policy)
        valid=self.simulate()
        self.assertEqual(valid["events"][0]["status"],"completed")
        self.assertTrue(replay(valid,self.task,self.snapshot,{},self.owners,self.policy))
        self.snapshot["grants"]=[]
        self.assertEqual(self.simulate()["events"][0]["status"],"denied")
        self.assertFalse(replay(valid,self.task,self.snapshot,{},self.owners,self.policy))
    def test_vocab_cannot_be_rebound_as_custom_predicate(self):
        ctx=self.snapshot["clause_context"]
        ctx["morphology"]={"frames":{"anumodayati":"paṭhati"}}
        ctx["predicate_effects"]={"anumodayati":["observe"]}
        with self.assertRaisesRegex(ValueError,"profile"):
            review(self.task,self.snapshot)
    def test_write_is_understood_but_not_executable(self):
        report=analyze_clause("rāmaḥ patram likhatu")
        self.assertEqual(report["force_classes"],["directive"])
        self.assertEqual(report["analyses"][0]["finite_verb"]["workflow_concept"],"write")
        self.task["steps"][0]["command_clause"]="rāmaḥ patram likhatu"
        with self.assertRaisesRegex(ValueError,"cannot create an action"):
            review(self.task,self.snapshot)
    def test_cli_is_a_registry_not_execution_service(self):
        result=subprocess.check_output([sys.executable,"-m","grammar.workflow_vocab_rc4"],cwd=ROOT,text=True)
        profile=json.loads(result)
        self.assertEqual(profile["schema"],vocabulary()["schema"])
        self.assertNotIn("events",profile)
    def test_ten_concepts_enter_bounded_clause_analysis(self):
        for concept,phrase in (
          ("send","rāmaḥ sītāyai patram preṣayati"),
          ("receive","rāmaḥ patram pratigṛhṇāti"),
          ("read","rāmaḥ patram paṭhati"),
          ("write","rāmaḥ patram likhati"),
          ("verify","rāmaḥ patram parīkṣate"),
          ("approve","rāmaḥ patram anumodayati"),
          ("decline","rāmaḥ patram pratyākhyāti"),
          ("schedule","rāmaḥ kālam niścinoti"),
          ("cancel","rāmaḥ patram pratyāharati"),
          ("retry","rāmaḥ punar yatate")):
            with self.subTest(concept=concept):
                report=analyze_clause(phrase)
                self.assertEqual([a["finite_verb"]["workflow_concept"] for a in report["analyses"]],[concept])
                self.assertTrue(verify_clause_analysis(report))
                if concept not in ("send","read"):
                    self.task["steps"][0].pop("command_clause",None)
                    self.task["steps"][0]["clause"]=phrase
                    with self.assertRaisesRegex(ValueError,"cannot create an action"):
                        review(self.task,self.snapshot)

    def test_source_checked_internal_anusvara(self):
        self.assertIn("saṃdeśa",[r["lemma"] for r in nominal_analyses("saṃdeśam",noun_declarations())])
        a=analyze_clause("rāmaḥ saṃdeśam likhati")
        self.assertEqual(a["analyses"][0]["bindings"]["karma"]["lemma"],"saṃdeśa")

    def test_future_dispatch_is_not_a_scheduled_action(self):
        text="rāmaḥ sītāyai patram preṣayiṣyati"
        self.assertEqual(analyze_clause(text)["analyses"][0]["finite_verb"]["tense"],"future")
        self.task["steps"][0]["command_clause"]=text
        with self.assertRaisesRegex(ValueError,"tense or mood"):
            review(self.task,self.snapshot)
