"""Pāṇinian role and scope contrasts with explicit non-admission controls."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from grammar.causal_roles_rc4 import analyze_cause, verify_report as verify_cause
from grammar.compound_rc4 import analyze as compound, verify_report as verify_compound
from grammar.consonant_boundary_rc4 import derive_palatalization
from grammar.reverse_sandhi_rc4 import analyze as reverse, verify_report as verify_reverse


def run():
    evidence = {"dvandva":[],"krt_genitive":[],"lexical_negation":[],"palatalization":[]}
    for source,kind,count in (
        ("plakṣanyagrodhau","individual_members",2),
        ("devadattayajñadattābhyām","individual_members",2),
        ("dhavakhadirapalāśāḥ","individual_members",3),
        ("vāktvacam","collective_unit",2),
    ):
        r=compound(source)
        row,=r["readings"]
        assert verify_compound(r) and row["family"]=="dvandva"
        assert row["relation"]==kind and len(row["member_lemmas"])==count
        assert row["shared_approval"]=="not_inferred"
        evidence["dvandva"].append(r)
    for source,kind in (
        ("bhavataḥ śāyikā","agent_genitive"),("āsikā bhavataḥ","agent_genitive"),
        ("apāṃ sraṣṭā","object_genitive"),("purām bhettā","object_genitive"),
        ("vajrasya bhartā","object_genitive"),("śastreṇa bhettā","instrumental_not_genitive"),
        ("rāmasya pustakam","nominal_relation_not_krt"),
    ):
        r=analyze_cause(source)
        row,=r["readings"]
        assert verify_cause(r) and row["relation"]["kind"]==kind
        assert {w["sutra"] for w in row["rule_witnesses"]}==({"2.3.65"} if kind.endswith("_genitive") and kind!="instrumental_not_genitive" else set())
        evidence["krt_genitive"].append(r)
    for source,prefix in (("abrāhmaṇaḥ","a"),("anucitaḥ","an"),("apramāṇitaṃ","a")):
        r=compound(source)
        row,=r["readings"]
        assert verify_compound(r) and row["negation"]["marker"]==prefix
        assert row["negation"]["clause_negation_inferred"] is False
        evidence["lexical_negation"].append(r)
    for source,polarity in (
        ("rāmaḥ apramāṇitaṃ patraṃ paṭhati","asserted_in_text"),
        ("rāmaḥ apramāṇitaṃ patraṃ na paṭhati","negated_in_text"),
    ):
        r=analyze_cause(source)
        row,=r["readings"]
        assert verify_cause(r) and row["relation"]["action_polarity"]==polarity
        assert row["relation"]["document_property"]["value"]=="negated_in_text"
        evidence["lexical_negation"].append(r)
    for source,a,b in (("tacca","tat","ca"),("agniciccinoti","agnicit","cinoti"),
                       ("vṛkṣaścinoti","vṛkṣas","cinoti")):
        r=reverse(source,[a,b])
        row,=r["readings"]
        assert verify_reverse(r) and row["parts"]==[a,b] and row["witness"]["rule"]=="8.4.40"
        evidence["palatalization"].append(r)
    for r in (item for rows in evidence.values() for item in rows):
        assert r["state"]=="review_only" and not r["executable_candidates"] and not r.get("authority_inferred")
    return evidence


class CoordinationScopeTests(unittest.TestCase):
    def test_release_profiles(self):
        self.assertEqual({k:len(v) for k,v in run().items()},
                         {"dvandva":4,"krt_genitive":7,"lexical_negation":5,"palatalization":3})

    def test_group_case_competitors_and_no_collective_grant(self):
        row,=compound("devadattayajñadattābhyām")["readings"]
        self.assertEqual({m["case"] for m in row["morphology"]},{"tṛtīyā","caturthī","pañcamī"})
        self.assertEqual(row["member_lemmas"],["devadatta","yajñadatta"])
        self.assertEqual(row["members_as_separate_effect_targets"],"not_inferred")
        self.assertEqual(compound("devadattayajñadattaḥ")["readings"],[])
        self.assertEqual(compound("vāktvacau")["readings"],[])

    def test_genitive_source_syncretism_and_unknown_valency(self):
        text="  śāyikā   bhavataḥ "
        r=analyze_cause(text)
        row,=r["readings"]
        dep=row["bindings"]["agent_genitive"]
        self.assertEqual(dep["lexical_case_candidates"],["pañcamī","ṣaṣṭhī"])
        self.assertEqual(dep["span"]["text"],text[dep["span"]["start"]:dep["span"]["end"]])
        changed=deepcopy(r)
        changed["readings"][0]["relation"]["kind"]="object_genitive"
        self.assertFalse(verify_cause(changed))
        for source in ("rāmasya bhartā","bhavataḥ sraṣṭā","apāṃ śāyikā"):
            with self.subTest(source=source),self.assertRaises(ValueError):
                analyze_cause(source)

    def test_clause_negation_is_independent_and_unresolved_matches_fail(self):
        r=analyze_cause("sītā pustakam apramāṇitam paṭhati")
        row,=r["readings"]
        self.assertIsNone(row["clause_negation_span"])
        self.assertEqual(row["lexical_negation_span"]["text"],"apramāṇitam")
        for source in ("na rāmaḥ apramāṇitaṃ patraṃ paṭhati","rāmaḥ apramāṇitaṃ pustake paṭhati",
                       "rāmaḥ apramāṇitaṃ patraṃ pustakam paṭhati"):
            with self.subTest(source=source),self.assertRaises(ValueError):
                analyze_cause(source)
        self.assertEqual(compound("anantaḥ")["readings"],[])

    def test_reverse_keeps_whole_and_does_not_extend_unaspirated_c_by_guess(self):
        r=reverse("tacca",["tat","ca","tacca"])
        self.assertEqual(r["status"],"unresolved")
        self.assertEqual({tuple(a["parts"]) for a in r["readings"]},{("tacca",),("tat","ca")})
        for a,b in (("tat","chāyā"),("tat","ka"),("vāk","ca")):
            with self.subTest(a=a,b=b),self.assertRaises(ValueError):
                derive_palatalization(a,b)
        self.assertEqual(reverse("tacca",["tat","ka"])["status"],"no_licensed_split")


if __name__=="__main__":
    import sys
    if len(sys.argv)==2 and sys.argv[1].endswith(".json"):
        Path(sys.argv[1]).write_text(json.dumps(run(),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    else:
        unittest.main()
