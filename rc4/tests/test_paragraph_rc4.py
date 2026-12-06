import json,subprocess,sys,unittest
from copy import deepcopy
from itertools import product
from pathlib import Path

from core080.grounded089 import Ed25519PrivateKey,pubkey,sign
from core080.paragraph_rc4 import *
from core080.paragraph_rc4 import absolute

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/"rc4_examples"

class Paragraph(unittest.TestCase):
    def setUp(self):
        self.snap=json.loads((EX/"snapshot.json").read_text())
        self.task=parse_paragraph((EX/"scope_and_time.scl").read_text())
        self.ans=json.loads((EX/"answers.json").read_text())
        self.keys={k:Ed25519PrivateKey.generate() for k in ("pol","Sita","Rama")}
        self.owner={k:pubkey(self.keys[k]) for k in ("Sita","Rama")}
        self.auth=pubkey(self.keys["pol"])
    def plan(self):return review(self.task,self.snap,self.ans)
    def sign_plan(self,p):
        return dict(policy=sign(self.keys["pol"],approval("policy",p)),
                    actors={a:sign(self.keys[a],approval("actor",p,a)) for a in {x["actor"] for x in p["steps"]}})
    def simulate(self,proof=None):
        return execute(self.task,self.snap,self.ans,self.sign_plan(self.plan()) if proof is None else proof,self.owner,self.auth)
    def matches(self,rec):return replay(rec,self.task,self.snap,self.ans,self.owner,self.auth)
    def plain(self):
        self.task["scopes"]=[]
        self.ans={}
        a,b=self.task["steps"]
        a["object"]="noteB";a["at"]="2026-12-07T18:00:00Z";b["at"]="2026-12-07T19:00:00Z"
        return a,b
    def test_example_replay(self):
        p=self.plan()
        self.assertEqual([x["object"] for x in p["steps"]],["noteB","noteB"])
        self.assertEqual(p["steps"][1]["at"]-p["steps"][0]["at"],2700)
        r=self.simulate();self.assertTrue(self.matches(r))
        self.assertEqual([e["status"] for e in r["events"]],["completed","completed"])
        self.assertNotIn("objects",r)
    def test_scope_first_and_reference_next(self):
        for answers,k in [({},"scope.deadline"),({"scope.deadline":["send"]},"step.send.object")]:
            self.assertEqual(review(self.task,self.snap,answers)["key"],k)
    def test_scope_order_not_inferred(self):
        self.ans["scope.deadline"]=["send","readback"]
        with self.assertRaisesRegex(ValueError,"half-open"):self.plan()
    def test_scope_overlap_no_last_wins(self):
        a,b=self.plain()
        del a["actor"]
        self.task["scopes"]=[dict(id="x",targets=["send"],set={"actor":"Rama"}),
                              dict(id="y",targets=["send"],set={"actor":"Sita"})]
        self.assertEqual(self.plan()["key"],"step.send.actor.scope")
        self.ans["step.send.actor.scope"]="Sita"
        self.assertEqual(self.plan()["steps"][0]["actor"],"Sita")
    def test_explicit_exception(self):
        a,b=self.plain()
        a["override"]=["actor"]
        self.task["scopes"]=[dict(id="x",targets=["send"],set={"actor":"Rama"})]
        self.assertEqual(self.plan()["steps"][0]["actor"],"Sita")
        self.task["scopes"]=[]
        with self.assertRaisesRegex(ValueError,"requires inherited"):self.plan()
    def test_same_meaning_scope_sets(self):
        self.task["scopes"][0]["targets"]={"choose":[["send","readback"],["readback","send"]]}
        self.ans={}
        self.assertEqual(self.plan()["key"],"step.send.object")
    def test_missing_time_and_unused_answer(self):
        a,b=self.plain()
        self.ans={"step.send.at":"bad"}
        with self.assertRaisesRegex(ValueError,"unused"):self.plan()
        self.ans={}
        del a["at"]
        self.assertEqual(self.plan()["key"],"step.send.at")
    def test_dst_fold_and_gap(self):
        a,b=self.plain()
        self.task["steps"]=[a]
        for season, local, base, end in [
          ("fold","2026-11-01T01:30:00","2026-11-01T05:00:00Z","2026-11-01T12:00:00Z"),
          ("gap","2026-03-08T02:30:00","2026-03-08T06:00:00Z","2026-03-08T18:00:00Z")]:
            self.snap.update(reference=base,valid_until=end)
            a["at"]={"local":local,"zone":"America/New_York"}
            self.ans={}
            if season=="fold":
                options=self.plan()["candidates"]
                self.assertEqual(len(options),2)
                self.assertEqual(absolute(options[1])-absolute(options[0]),3600)
                self.ans["step.send.at.fold"]=options[1]
                self.assertEqual(self.plan()["steps"][0]["at"],absolute(options[1]))
            else:
                with self.assertRaisesRegex(ValueError,"nonexistent"):self.plan()
    def test_elapsed_day_not_civil_day(self):
        a,b=self.plain();self.task["steps"]=[a]
        self.snap.update(reference="2026-03-07T17:00:00Z",valid_until="2026-03-09T00:00:00Z")
        a["at"]={"calendar_days":1,"clock":"12:00:00","zone":"America/New_York"}
        civil=self.plan()["steps"][0]["at"]
        a["at"]={"offset_s":86400,"anchor":"reference"}
        elapsed=self.plan()["steps"][0]["at"]
        self.assertEqual(elapsed-civil,3600)
    def test_calendar_anchor_from_explicit_event(self):
        a,b=self.plain()
        self.snap["events"]["arrived"]="2026-12-07T17:30:00Z"
        a["at"]={"anchor":{"event":"arrived"},"offset_s":1800}
        self.assertEqual(self.plan()["steps"][0]["at"],absolute("2026-12-07T18:00:00Z"))
    def test_unknown_fact_blocks_review(self):
        self.snap["facts"]={}
        self.assertEqual(self.plan()["kind"],"state")
    def test_false_guard_skip_and_dependency(self):
        a,b=self.plain();a["guard"]={"fact":"supervisor_confirmed","is":False}
        self.assertEqual([e["status"] for e in self.simulate()["events"]],["skipped","blocked"])
    def test_failed_permission_blocks_only_needs(self):
        a,b=self.plain();self.snap["grants"]=[]
        self.assertEqual([e["status"] for e in self.simulate()["events"]],["denied","blocked"])
        del b["needs"]; b["after"]=["send"]
        self.assertEqual([e["status"] for e in self.simulate()["events"]],["denied","denied"])
    def test_overlapping_effects_and_explicit_order(self):
        a,b=self.plain();b["at"]=a["at"]
        del b["needs"]
        self.assertEqual(self.plan()["kind"],"ordering")
        b["after"]=["send"]
        self.assertEqual(self.plan()["state"],"ready")
    def test_time_and_order_exclusion_grid(self):
        for (m,w,dependency,enabled) in product((0,15,30,59),(15,30,60),(False,True),(False,True)):
            with self.subTest(m=m,w=w,dep=dependency,enabled=enabled):
                a,b=self.plain()
                start=absolute("2026-12-07T18:00:00Z")
                stamp=lambda n:datetime.fromtimestamp(start+60*n,UTC).isoformat()
                a["at"]=stamp(m);a["window"]={"start":stamp(0),"end":stamp(w)}
                b["at"]=stamp(10);b.pop("needs",None);b.pop("guard",None)
                if dependency:b["needs"]=["send"]
                if not enabled:self.snap["grants"]=[]
                else:self.snap["grants"]=[["Sita","give","noteB","Rama"],["Rama","read","noteB",None]]
                if m>=w or dependency and m>10:
                    with self.assertRaises(ValueError):self.plan()
                else:
                    obs=self.simulate()
                    exp=["completed","completed"] if enabled and m<10 else (
                      ["completed","denied"] if enabled else ["denied","blocked" if dependency else "denied"])
                    if dependency and enabled:exp=["completed","completed"]
                    if not dependency and m>10:
                        exp=list(reversed(exp))
                    self.assertEqual([e["status"] for e in obs["events"]],exp)
                    self.assertTrue(self.matches(obs))
    def test_quantifier_snapshot_and_exact_identity(self):
        a,b=self.plain();self.task["steps"]=[a]
        a["object"]={"type":"Document","quantifier":{"choose":["one","all"]}}
        self.assertEqual(self.plan()["kind"],"quantifier")
        self.ans={"step.send.object.quantifier":"all"}
        self.assertEqual([(x["object"],x["status"]) for x in self.simulate()["events"]],[("noteA","denied"),("noteB","completed")])
    def test_same_as_cannot_guess_collection_member(self):
        a,b=self.plain();a["object"]={"type":"Document","quantifier":"all"}
        with self.assertRaisesRegex(ValueError,"single object"):self.plan()
    def test_signatures_bind_plan_and_context(self):
        p=self.plan();proof=self.sign_plan(p);r=self.simulate(proof)
        self.snap["facts"]["extra"]=True
        with self.assertRaisesRegex(ValueError,"approval"):self.simulate(proof)
        self.assertFalse(self.matches(r))
    def test_replay_rejects_time_change(self):
        r=self.simulate();r["events"][1]["at"]+=1
        self.assertFalse(self.matches(r))
    def test_bad_catalog_and_signed_approval_cannot_bypass(self):
        self.snap["grants"]=[["Sita","give","noteB","Rama"]]
        self.assertEqual(self.simulate()["events"][1]["status"],"denied")
        self.snap["grants"].append(["Rama","unknown","noteA",None])
        with self.assertRaisesRegex(ValueError,"unsupported grant"):self.plan()
    def test_cli_and_json_equivalence(self):
        run=lambda args:subprocess.run([sys.executable,str(ROOT/"paragraph_rc4_cli.py"),*map(str,args)],capture_output=True,text=True,check=True)
        args=[EX/"scope_and_time.scl",EX/"snapshot.json"]
        self.assertEqual(json.loads(run(args).stdout)["state"],"clarifying")
        got=json.loads(run(args+["--answers",EX/"answers.json"]).stdout)
        self.assertEqual(got,self.plan())
    def test_forward_anchor_is_blocked(self):
        a,b=self.plain();a["at"]={"anchor":{"step":"readback"},"offset_s":1}
        with self.assertRaisesRegex(ValueError,"dependency"):self.plan()
    def test_disabled_step_has_no_evidence(self):
        a,b=self.plain();b["guard"]={"fact":"supervisor_confirmed","is":False}
        r=self.simulate()
        self.assertEqual(r["events"][1]["status"],"skipped")
        self.assertIsNone(r["events"][1]["evidence"])
    def test_prose_proposal_even_single_alternative_requires_selection(self):
        self.plain()
        text="Sita should give the letter and Rama should read it."
        proposals={"a":self.task}
        packet=review_proposals(text,proposals,self.snap)
        self.assertEqual(packet["state"],"review_proposals")
        self.assertNotIn("review",packet)
        bound=review_proposals(text,proposals,self.snap,selected="a")
        self.assertEqual(bound["review"]["state"],"ready")
        self.assertNotEqual(self.plan()["source_digest"],bound["review"]["source_digest"])
        changes=review_proposals(text+" Only after approval.",proposals,self.snap,selected="a")
        self.assertNotEqual(changes["review"]["source_digest"],bound["review"]["source_digest"])
    def test_extended_native_repeat_group_and_quantity(self):
        source='''(pariccheda extended
          (pada first (kartā Sita) (kriyā give) (karma (samūha noteB noteA)) (sampradāna Rama)
            (kāla "2026-12-07T18:00:00Z"))
          (pada again (kartā Rama) (kriyā read) (karma (tatsamūha first (sūcī noteB)))
            (kālakrama (āvṛtti "2026-12-07T19:00:00Z" 2 1800)) (paścāt first)
            (śarta (parimāṇaśarta depth ge (parimāṇa 125 cm)))))'''
        self.task=parse_paragraph(source);self.ans={}
        self.snap["facts"]["depth"]=dict(kind="quantity",value="1.25",unit="m")
        outcome=self.simulate()
        self.assertEqual([e["object"] for e in outcome["events"]],["noteA","noteB","noteB","noteB"])
        self.assertEqual([e["status"] for e in outcome["events"]],["denied","completed","completed","completed"])
        self.assertEqual(outcome["events"][-1]["at"]-outcome["events"][-2]["at"],1800)
        self.assertTrue(self.matches(outcome))
        # A group reference doesn't assert success: requiring the entire group does.
        self.task["steps"][1]["needs"]=["first"]
        self.assertEqual([e["status"] for e in self.simulate()["events"]][-2:],["blocked","blocked"])
        self.snap["facts"]["depth"]=dict(kind="quantity",value="1.25",unit="kg")
        with self.assertRaisesRegex(ValueError,"incompatible"):self.plan()

    def test_deadline_placement_asks_and_retry_must_fit_inclusive_limit(self):
        a,b=self.plain()
        del a["at"]
        a["schedule"]={"window":{"start":"2026-12-07T18:00:00Z","end":"2026-12-07T18:10:00Z"}}
        self.assertEqual(self.plan()["key"],"step.send.schedule.placement")
        self.ans["step.send.schedule.placement"]="earliest"
        a["retry"]={"max_attempts":2,"delay_seconds":600}
        self.assertEqual(self.plan()["steps"][0]["retry"]["attempt_times"][-1],absolute("2026-12-07T18:10:00Z"))
        a["retry"]["delay_seconds"]=601
        with self.assertRaisesRegex(ValueError,"retry schedule"):self.plan()

    def test_stamped_retry_one_effect_and_downstream_order(self):
        a,b=self.plain()
        a["retry"]={"max_attempts":3,"delay_seconds":60}
        self.snap["failures"]=[["send","noteB",1,1,absolute(a["at"])]]
        rec=self.simulate()
        self.assertEqual([(e["status"],e.get("terminal")) for e in rec["events"]],
                         [("failed_before_effect",False),("completed",True),("completed",None)])
        self.assertTrue(self.matches(rec))
        self.snap["grants"]=[]
        denied=self.simulate()
        self.assertEqual([e["status"] for e in denied["events"]],["denied","blocked"])
        self.snap["failures"][0][-1]+=1
        with self.assertRaisesRegex(ValueError,"stamp"):self.plan()

    def test_reserved_retry_horizon_and_schedule_anchor(self):
        a,b=self.plain()
        a["retry"]={"max_attempts":3,"delay_seconds":60}
        b.pop("at")
        b["schedule"]={"at":{"anchor":{"step":"send"},"offset_s":60}}
        with self.assertRaisesRegex(ValueError,"horizon"):self.plan()
        b["schedule"]["at"]["offset_s"]=120
        b.pop("needs")
        self.assertEqual(self.plan()["steps"][-1]["after"],["send"])

    def compensation_fixture(self):
        a,b=self.plain()
        self.snap["types"]["Document"]["operations"]["give"]["effect"]="transfer"
        # Original action transfers noteB; a separate action on noteA fails before effect.
        b.update(id="second",actor="Sita",verb="give",object="noteA",recipient="Rama")
        b.pop("needs");b.pop("guard")
        self.snap["grants"]=[["Sita","give","noteA","Rama"],["Sita","give","noteB","Rama"],["Rama","give","noteB","Sita"]]
        self.snap["failures"]=[["second","noteA",1,1,absolute(b["at"])]]
        self.task["steps"].append(dict(id="restore",actor="Rama",verb="give",object="noteB",recipient="Sita",
            at="2026-12-07T19:15:00Z",compensate={"if_failed":"second","undo":"send"}))
        self.task["steps"].append(dict(id="verify",actor="Sita",verb="read",object="noteB",
            at="2026-12-07T19:16:00Z",needs=["restore"]))
        self.snap["grants"].append(["Sita","read","noteB",None])

    def test_explicit_compensation_requires_own_authority(self):
        self.compensation_fixture()
        r=self.simulate()
        self.assertEqual([x["status"] for x in r["events"]],
                         ["completed","failed_before_effect","completed","completed"])
        self.assertTrue(self.matches(r))
        self.snap["grants"].remove(["Rama","give","noteB","Sita"])
        r=self.simulate()
        self.assertEqual([x["status"] for x in r["events"]][-2:],["denied","blocked"])
        self.snap["failures"]=[]
        r=self.simulate()
        self.assertEqual([x["status"] for x in r["events"]][-2:],["skipped","blocked"])

    def test_compensation_rejects_wrong_object_and_group_rollback(self):
        self.compensation_fixture()
        self.task["steps"][2]["object"]="noteA"
        with self.assertRaisesRegex(ValueError,"same original transfer"):self.plan()
        self.task["steps"][2]["object"]={"group":["noteA","noteB"]}
        with self.assertRaisesRegex(ValueError,"single actions"):self.plan()

    def test_failure_after_retry_suppresses_compensation(self):
        self.compensation_fixture()
        self.task["steps"][1]["retry"]={"max_attempts":2,"delay_seconds":60}
        r=self.simulate()
        self.assertEqual([x["status"] for x in r["events"]],
            ["completed","failed_before_effect","completed","skipped","blocked"])
        self.assertTrue(self.matches(r))

    def test_recurring_step_cannot_silently_select_which_occurrence_anchors(self):
        a,b=self.plain()
        at=a.pop("at")
        a["schedule"]={"start":at,"recurrence":{"count":2,"every_s":10}}
        b["at"]={"offset_s":60,"anchor":{"step":"send"}}
        with self.assertRaisesRegex(ValueError,"recurrent time-anchor"):self.plan()
    def test_group_of_successes_uses_outcomes_not_ordinals_or_text(self):
        a,b=self.plain()
        a["object"]={"group":["noteA","noteB"]}
        b["object"]={"completed_from":"send"}
        b.pop("needs");b.pop("guard")
        rec=self.simulate()
        self.assertEqual([(e["object"],e["status"]) for e in rec["events"]],
                         [("noteA","denied"),("noteB","completed"),("noteA","skipped"),("noteB","completed")])
        self.assertTrue(self.matches(rec))
        self.snap["grants"].remove(["Rama","read","noteB",None])
        self.assertEqual(self.simulate()["events"][-1]["status"],"denied")

    def test_compensation_will_not_undo_a_later_transfer(self):
        self.compensation_fixture()
        for step, actor, to, at in [("out","Rama","Sita","2026-12-07T19:01:00Z"),
                                     ("back","Sita","Rama","2026-12-07T19:02:00Z")]:
            self.task["steps"].insert(2,dict(id=step,actor=actor,verb="give",object="noteB",recipient=to,at=at))
        rec=self.simulate()
        self.assertEqual([x["status"] for x in rec["events"]][-2:],["skipped","blocked"])
        self.assertTrue(self.matches(rec))
    def sanskrit_fixture(self):
        self.task=parse_paragraph((EX/"sanskrit_nested.scl").read_text())
        self.snap=json.loads((EX/"snapshot_sanskrit.json").read_text())
        self.ans={}
    def test_sanskrit_nested_exception_and_effectful_group_of_roles(self):
        self.sanskrit_fixture()
        p=self.plan()
        self.assertEqual(p["state"],"ready")
        w=p["field_witnesses"]["read_exception"]["window"]
        self.assertEqual([x["id"] for x in w["selected_sources"]],["later_frame"])
        parent=w["candidates"][0]
        self.assertEqual(parent["source"]["id"],"reading_frame")
        self.assertEqual(parent["suppressed_by"][0]["kind"],"scope_exception")
        self.assertNotIn("window",p["field_witnesses"]["carry_fruit"])
        self.assertEqual([s["linguistic"]["resolved_context"] for s in p["steps"]],
                         [{"instrument":"lamp01","location":"House"},{"instrument":"lamp01","location":"House"},{"source":"Village"}])
        obs=self.simulate()
        self.assertEqual([e["status"] for e in obs["events"]],["completed"]*3)
        self.assertTrue(self.matches(obs))

    def test_sanskrit_instrument_grant_is_separate_and_staged_guard_skips(self):
        self.sanskrit_fixture()
        self.snap["clause_context"]["instrument_grants"]=[]
        obs=self.simulate()
        self.assertEqual([e["status"] for e in obs["events"]],["denied","denied","skipped"])
        self.assertTrue(self.matches(obs))
        mis=self.task["steps"][0];mis["actor"]="Sita"
        with self.assertRaisesRegex(ValueError,"cannot rewrite"):self.plan()

    def test_sanskrit_source_mismatch_denies_and_grant_is_unchanged(self):
        self.sanskrit_fixture()
        self.snap["clause_context"]["positions"]["fruit01"]="House"
        obs=self.simulate()
        self.assertEqual([e["status"] for e in obs["events"]],["completed","completed","denied"])
        self.assertTrue(self.matches(obs))

    def test_sanskrit_instrument_read_conflicts_with_custody_write(self):
        self.sanskrit_fixture()
        self.task["steps"].insert(0,dict(id="move_lamp",actor="Rama",verb="give",object="lamp01",
            recipient="Sita",at="2026-12-07T18:10:00Z"))
        self.assertEqual(self.plan()["key"],"step.read_main.order")
        self.task["steps"][1]["after"]=["move_lamp"]
        self.assertEqual([e["status"] for e in self.simulate()["events"]],["completed","denied","denied","skipped"])

    def test_sanskrit_rejects_operation_whose_catalog_effect_is_incompatible(self):
        self.sanskrit_fixture()
        self.snap["types"]["Book"]["operations"]["read"]["effect"]="transfer"
        with self.assertRaisesRegex(ValueError,"incompatible"):self.plan()

    def test_outcome_guard_never_reads_past_reserved_horizon(self):
        a,b=self.plain()
        a["retry"]={"max_attempts":3,"delay_seconds":60}
        b["at"]="2026-12-07T18:01:00Z";b.pop("needs")
        b["guard"]={"completed_step":"send","is":True}
        with self.assertRaisesRegex(ValueError,"horizon"):self.plan()
    def directive_fixture(self):
        self.task=parse_paragraph((EX/"sanskrit_directive.scl").read_text())
        self.snap=json.loads((EX/"snapshot_sanskrit.json").read_text())
        self.ans={}

    def test_directive_is_distinct_from_authorization(self):
        self.directive_fixture()
        p=self.plan()
        self.assertEqual(p["steps"][0]["linguistic"]["mode"],"directive")
        self.assertEqual(p["steps"][0]["linguistic"]["analysis"]["finite_verb"]["mood"],"imperative")
        with self.assertRaisesRegex(ValueError,"approval"):
            self.simulate(dict(policy="invalid",actors={"Rama":"invalid"}))
        self.assertTrue(self.matches(self.simulate()))
        self.snap["grants"]=[]
        self.assertEqual(self.simulate()["events"][0]["status"],"denied")

    def test_reports_predictions_obligation_cannot_enter_scl_action_forms(self):
        for phrase in ("rāmaḥ pustakam apaṭhat","rāmaḥ pustakam paṭhiṣyati","rāmaḥ pustakam paṭhet",
                       "rāmeṇa pustakam paṭhitavyam"):
            for field in ("clause","command_clause"):
                with self.subTest(phrase=phrase,form=field):
                    self.directive_fixture()
                    step=self.task["steps"][0]
                    del step["command_clause"]
                    step[field]=phrase
                    with self.assertRaisesRegex(ValueError,"review only"):self.plan()

    def test_mixed_force_is_not_disambiguated_by_action_context(self):
        self.directive_fixture()
        self.task["steps"][0]["command_clause"]="rāmau phalam ānayatām"
        with self.assertRaisesRegex(ValueError,"review only"):self.plan()

    def test_new_declared_lexical_predicate_needs_an_effect_profile(self):
        self.directive_fixture()
        step=self.task["steps"][0]
        step["command_clause"]="śiṣyaḥ patram paśyatu"
        ctx=self.snap["clause_context"]
        ctx["morphology"]=json.loads((EX/"sanskrit_declared_morphology.json").read_text())
        ctx["people"]["śiṣya"]=["Rama"];ctx["objects"]["patra"]=["book01"]
        ctx["predicates"]["paśyati"]="inspect"
        self.snap["types"]["Book"]["operations"]["inspect"]={"effect":"observe","evidence":["text"]}
        with self.assertRaisesRegex(ValueError,"no compatible"):self.plan()
        ctx["predicate_effects"]={"paśyati":["observe"]}
        self.assertEqual(self.simulate()["events"][0]["status"],"denied")
        self.snap["grants"].append(["Rama","inspect","book01",None])
        self.assertEqual(self.simulate()["events"][0]["status"],"completed")
    def cardinal_fixture(self):
        a,b=self.plain()
        self.task["steps"]=[a]
        self.snap["grants"]=[["Sita","give","noteB","Rama"]]
        return a

    def test_exact_count_names_only_the_selected_distinct_ids(self):
        a=self.cardinal_fixture()
        self.snap["objects"]["noteC"]=deepcopy(self.snap["objects"]["noteA"])
        a["object"]={"type":"Document","quantifier":"exactly","count":2}
        self.assertEqual(self.plan()["kind"],"cardinality")
        self.ans["step.send.object"]=["noteA","noteC"]
        p=self.plan()
        self.assertEqual(p["steps"][0]["selection"],dict(kind="exactly",count=2,selected=["noteA","noteC"]))
        record=self.simulate()
        self.assertEqual([e["status"] for e in record["events"]],["denied","denied"])
        self.assertTrue(self.matches(record))
        self.ans["step.send.object"]=["noteA"]
        with self.assertRaisesRegex(ValueError,"answer not in candidate"):self.plan()

    def test_any_requires_explicit_opt_in_and_uses_only_eligible_snapshot_ids(self):
        a=self.cardinal_fixture()
        a["object"]={"type":"Document","quantifier":"any"}
        q=self.plan()
        self.assertEqual((q["key"],q["candidates"]),("step.send.object.policy",["first_by_id"]))
        self.ans[q["key"]]="first_by_id"
        p=self.plan()
        self.assertEqual(p["steps"][0]["selection"]["eligible"],["noteB"])
        self.assertEqual(p["steps"][0]["object"],"noteB")
        self.assertEqual(self.simulate()["events"][0]["status"],"completed")
        self.snap["grants"]=[]
        with self.assertRaisesRegex(ValueError,"no independently eligible"):self.plan()

    def test_any_never_substitutes_when_custody_changes_after_review(self):
        a=self.cardinal_fixture()
        self.snap["types"]["Document"]["operations"]["give"]["effect"]="transfer"
        self.snap["grants"].append(["Sita","give","noteA","Rama"])
        self.task["steps"]=[dict(a,id="first",object="noteA",at="2026-12-07T17:30:00Z"),a]
        a["object"]={"type":"Document","quantifier":"any","policy":"first_by_id"}
        self.assertEqual(self.plan()["steps"][-1]["object"],"noteA")
        run=self.simulate()
        self.assertEqual([(e["object"],e["status"]) for e in run["events"]],[("noteA","completed"),("noteA","denied")])
        self.assertTrue(self.matches(run))

    def test_compound_truth_tables_with_unknown_facts(self):
        for form,expect in [
          ({"all":[{"fact":"known_false","is":True},{"fact":"missing","is":True}]},"skipped"),
          ({"any":[{"fact":"known_true","is":True},{"fact":"missing","is":True}]},"completed"),
          ({"not":{"fact":"missing","is":True}},"clarifying"),
          ({"all":[{"fact":"known_true","is":True},{"fact":"missing","is":True}]},"clarifying"),
          ({"all":[{"fact":"known_true","is":True},{"not":{"fact":"known_false","is":True}}]},"completed")]:
            with self.subTest(form=form):
                self.setUp();a=self.cardinal_fixture()
                self.snap["facts"]={"known_false":False,"known_true":True}
                a["guard"]=form
                if expect=="clarifying":self.assertEqual(self.plan()["kind"],"state")
                else:self.assertEqual(self.simulate()["events"][0]["status"],expect)

    def test_decisive_compound_does_not_mask_invalid_branch(self):
        a=self.cardinal_fixture()
        self.snap["facts"]={"stop":True}
        for invalid in ({"unrecognized":True},None):
            with self.subTest(invalid=invalid):
                a["guard"]={"any":[{"fact":"stop","is":True},invalid]}
                with self.assertRaises(ValueError):self.plan()

    def test_compound_can_consume_a_staged_outcome_only_when_terminal(self):
        a,b=self.plain()
        self.snap["facts"]={"permitted_to_read":True}
        b["guard"]={"all":[{"fact":"permitted_to_read","is":True},{"completed_step":"send","is":True}]}
        b.pop("needs")
        self.assertEqual([e["status"] for e in self.simulate()["events"]],["completed","completed"])
        self.snap["grants"]=[]
        self.assertEqual([e["status"] for e in self.simulate()["events"]],["denied","skipped"])
