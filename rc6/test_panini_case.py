import itertools,unittest
from copy import deepcopy
from rc6.panini_case import license_cases,generate_nominals,verify_case_report,ROLE_DEFS
from rc6.panini_definitions import pada,vacana
from rc6.panini_catalog import load,summary
from rc6.sanskrit_clause import analyze_sanskrit
from rc6.clause import Entity

def p(role,expressed,goal=None,route=None,nominal=None):
    return dict(role=role,expressed=expressed,motion_goal=goal,route=route,nominal_only=nominal)
E=[Entity("r","person",("rāma",),"fictional:r"),
   Entity("d","document",("pustaka",),"fictional:d"),
   Entity("s","person",("sītā",),"fictional:s")]
C=dict(session="test",snapshot="test")

class C2Tests(unittest.TestCase):
    def test_definition_pada(self):
        for cls in ("sup","tiṅ"):
            self.assertEqual(pada(cls),dict(status="licensed",designation="pada",sutra="1.4.14",premise=cls))
        self.assertEqual(pada("unknown")["status"],"unsupported")
    def test_definition_vacana(self):
        for count,n in [(1,"ekavacana"),(2,"dvivacana"),(3,"bahuvacana"),(100,"bahuvacana")]:
            self.assertEqual(vacana(count,ordinary_counting=True)["vacana"],n)
        for count in (0,-1,True,1.5,None):
            self.assertEqual(vacana(count,ordinary_counting=True)["status"],"unsupported")
        self.assertEqual(vacana(3,ordinary_counting=False)["status"],"unsupported")
    def test_six_unexpressed_karakas(self):
        expected={"karta":"tṛtīyā","karman":"dvitīyā","karana":"tṛtīyā","sampradana":"caturthī","apadana":"pañcamī","adhikarana":"saptamī"}
        for r,c in expected.items():
            x=license_cases(p(r,False,False if r=="karman" else None))
            self.assertEqual(x["cases"],[c])
            self.assertEqual(x["role_definition"]["sutra"],ROLE_DEFS[r])
    def test_anabhihita_never_assigns_to_expressed_role(self):
        for r in ROLE_DEFS:
            q=license_cases(p(r,True,False if r=="karman" else None,nominal=False))
            self.assertEqual(q["cases"],[])
    def test_bounded_nominative(self):
        for r in ("karta","karman"):
            self.assertEqual(license_cases(p(r,True,False if r=="karman" else None,nominal=True))["cases"],["prathamā"])
        self.assertEqual(license_cases(p("karta",True))["status"],"needs_evidence")
    def test_motion_exception_keeps_both_cases(self):
        x=license_cases(p("karman",False,True,False))
        self.assertEqual(x["status"],"ambiguous")
        self.assertEqual(set(x["cases"]),{"dvitīyā","caturthī"})
        self.assertEqual(x["resolution"]["decisions"]["motion-default"]["decision"],"suppressed")
        self.assertEqual(x["resolution"]["decisions"]["motion-alternative"]["lineage"],["case","anabhihita","motion"])
    def test_motion_route_exclusion(self):
        x=license_cases(p("karman",False,True,True))
        self.assertEqual(x["cases"],["dvitīyā"])
        self.assertEqual(x["resolution"]["decisions"]["motion-alternative"]["decision"],"premise_not_met")
    def test_missing_premise_does_not_commit(self):
        for q in (p("karman",False),p("karman",False,True),p("karta",None),p("karman",None,True,False)):
            x=license_cases(q)
            self.assertEqual(x["status"],"needs_evidence");self.assertEqual(x["cases"],[])
    def test_out_of_domain_and_contradictory(self):
        for q in (p("karta",False,True),p("karman",False,False,True),p("karta",False,nominal=True),p("bad",False),p("karta",0)):
            self.assertEqual(license_cases(q)["status"],"unsupported")
    def test_certificate_replay_and_tamper(self):
        q=p("karman",False,True,False);x=license_cases(q)
        self.assertTrue(verify_case_report(q,x))
        bad=deepcopy(x);bad["cases"]=["caturthī"]
        self.assertFalse(verify_case_report(q,bad))
    def test_morphology_composition(self):
        q=p("karman",False,True,False)
        x=generate_nominals("vana","ekavacana",q)
        self.assertEqual({f["surface"] for f in x["forms"]},{"vanam","vanāya"})
        self.assertTrue(all(f["derivation"] for f in x["forms"]))
    def test_unknown_lemma_is_not_guessed(self):
        self.assertEqual(generate_nominals("unlisted","ekavacana",p("karta",False))["forms"],[])
    def test_active_passive_read_preserve_same_projection(self):
        a=analyze_sanskrit("rāmaḥ pustakam paṭhati",E,**C)
        b=analyze_sanskrit("rāmeṇa pustakam paṭhyate",E,**C)
        self.assertEqual((a["status"],b["status"]),("represented","represented"))
        self.assertEqual(a["clause"]["candidates"],b["clause"]["candidates"])
        self.assertNotEqual(a["cases"],b["cases"])
        self.assertEqual([(r["role"],r["observed"]) for r in b["cases"]],[("karma","prathamā"),("kartā","tṛtīyā")])
        self.assertFalse(a["authorized"]);self.assertFalse(b["executed"])
    def test_sanskrit_send_retains_lexical_and_reference_ambiguity(self):
        extra=Entity("d2","document",("pustaka",),"fictional:d2")
        a=analyze_sanskrit("rāmaḥ pustakam sītāyai preṣayati",E+[extra],**C)
        self.assertEqual(a["status"],"needs_confirmation")
        self.assertEqual(len(a["clause"]["candidates"]),6)
    def test_bridge_does_not_erase_omitted_roles_or_mood(self):
        for source in ("pustakam paṭhyate","rāmaḥ pustakam paṭhatu","rāmaḥ pustakam paṭhati extra","rāmau pustakam paṭhataḥ"):
            a=analyze_sanskrit(source,E,**C)
            self.assertEqual(a["status"],"unsupported",source);self.assertIsNone(a["clause"])
    def test_bridge_does_not_invent_entity(self):
        a=analyze_sanskrit("rāmaḥ pustakam paṭhati",E[:1],**C)
        self.assertEqual(a["status"],"needs_evidence")
    def test_catalog_distinguishes_index_from_coverage(self):
        x=summary(load())
        self.assertEqual(x["edition_ids"],3983)
        self.assertEqual(x["rc5_references"],119)
        self.assertEqual(x["distinct_source_linked_ids"],125)
        self.assertEqual(x["c2_bounded_case_operations"],7)
        self.assertEqual(x["c2_bounded_definition_operations"],3)
        self.assertEqual(x["c2_inherited_conditions"],1)
        self.assertEqual(x["fully_implemented_sutras_claimed"],0)
    def test_closed_premise_grid(self):
        # Independent expected case sets over admissible ordinary/motion conditions
        # across each of the six roles, expressed/unknown/unexpressed.
        count=0
        defaults={"karta":"tṛtīyā","karman":"dvitīyā","karana":"tṛtīyā","sampradana":"caturthī","apadana":"pañcamī","adhikarana":"saptamī"}
        for role,ex in itertools.product(defaults,(None,False,True)):
            motions=[(None,None)] if role!="karman" else [(None,None),(False,None),(True,None),(True,False),(True,True)]
            for goal,route in motions:
                for nominal in (None,False,True):
                    q=p(role,ex,goal,route,nominal);x=license_cases(q);count+=1
                    if ex is None or (ex is False and nominal is True):
                        expected=set()
                    elif ex is True:
                        expected={"prathamā"} if nominal is True and role in ("karta","karman") else set()
                    elif role=="karman" and (goal is None or (goal is True and route is None)):
                        expected=set()
                    elif role=="karman" and goal is True and route is False:
                        expected={"dvitīyā","caturthī"}
                    else:expected={defaults[role]}
                    self.assertEqual(set(x["cases"]),expected,q)
        self.assertEqual(count,90)

if __name__=="__main__":unittest.main()
