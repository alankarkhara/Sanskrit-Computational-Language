"""Second-person thematic paradigms and fail-closed addressee handling."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unicodedata
import unittest

from grammar.clause_tam_rc4 import analyze_clause, verify_clause_analysis
from grammar.verb_tam_rc4 import verb_analyses

_SLOTS = (("tvam", "ekavacana"), ("yuvām", "dvivacana"), ("yūyam", "bahuvacana"))
_READ = (
    ("laṭ", "statement", ("paṭhasi", "paṭhathaḥ", "paṭhatha")),
    ("laṅ", "statement", ("apaṭhaḥ", "apaṭhatam", "apaṭhata")),
    ("lṛṭ", "statement", ("paṭhiṣyasi", "paṭhiṣyathaḥ", "paṭhiṣyatha")),
    ("loṭ", "directive", ("paṭha", "paṭhatam", "paṭhata")),
    ("vidhiliṅ", "potential", ("paṭheḥ", "paṭhetam", "paṭheta")),
)
_GO = (
    ("laṭ", "statement", ("gacchasi", "gacchathaḥ", "gacchatha")),
    ("laṅ", "statement", ("agacchaḥ", "agacchatam", "agacchata")),
    ("lṛṭ", "statement", ("gamiṣyasi", "gamiṣyathaḥ", "gamiṣyatha")),
    ("loṭ", "directive", ("gaccha", "gacchatam", "gacchata")),
    ("vidhiliṅ", "potential", ("gaccheḥ", "gacchetam", "gaccheta")),
)
_ROOT = Path(__file__).resolve().parents[1]


class SecondPersonRC4(unittest.TestCase):
    def test_full_overt_paradigms_and_replay(self):
        for paradigm, root, obj in ((_READ, "paṭh", "pustakam "), (_GO, "gam", "")):
            for lakara, force, surfaces in paradigm:
                for (pronoun, number), surface in zip(_SLOTS, surfaces):
                    with self.subTest(surface=surface):
                        result = analyze_clause(f"{pronoun} {obj}{surface}")
                        reading, = result["analyses"]
                        v = reading["finite_verb"]
                        self.assertEqual((v["dhātu"], v["puruṣa"], v["vacana"],
                                          v["lakāra"], v["force"], v["pada"]),
                                         (root,"madhyama",number,lakara,force,"parasmaipada"))
                        self.assertEqual(v["witnesses"][1]["puruṣa"], "madhyama")
                        self.assertEqual(reading["bindings"]["kartā"]["surface"], pronoun)
                        self.assertEqual(reading["addressee"],
                                         {"realization":"overt","vacana":number,"identity_status":"unresolved"})
                        self.assertTrue(verify_clause_analysis(result))

    def test_implicit_addressee_does_not_supply_a_runtime_actor_or_required_object(self):
        for source in ("gamiṣyatha", "grāmam gamiṣyatha", "pustakam paṭhata"):
            with self.subTest(source=source):
                reading, = analyze_clause(source)["analyses"]
                self.assertNotIn("kartā", reading["bindings"])
                self.assertEqual(reading["addressee"],
                                 {"realization":"implicit","vacana":"bahuvacana","identity_status":"unresolved"})
        for source in ("paṭha", "tvam paṭha", "gacchati"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                analyze_clause(source)

    def test_person_and_number_mismatches_fail(self):
        for source in ("tvam gamiṣyatha", "yūyam gamiṣyathaḥ", "yuvām gamiṣyasi",
                       "rāmāḥ gamiṣyatha", "tvam gacchati", "rāmaḥ gacchasi",
                       "yuvām gacchataḥ", "yūyam gacchanti"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                analyze_clause(source)

    def test_second_person_homographs_do_not_collapse(self):
        for source, number in (("yuvām phalam ānayatam", "dvivacana"),
                               ("yūyam phalam ānayata", "bahuvacana")):
            with self.subTest(source=source):
                report = analyze_clause(source)
                self.assertEqual(report["status"], "ambiguous")
                self.assertEqual(report["force_classes"], ["directive", "statement"])
                self.assertEqual({(r["finite_verb"]["puruṣa"], r["finite_verb"]["vacana"],
                                   r["finite_verb"]["lakāra"]) for r in report["analyses"]},
                                 {("madhyama",number,"laṅ"),("madhyama",number,"loṭ")})
                self.assertTrue(verify_clause_analysis(report))

    def test_declared_stems_take_the_same_endings(self):
        verb = dict(predicate="darśana", dhātu="dṛś", present_stem="paśya",
                    imperfect_stem="apaśya", future_stem="drakṣya")
        cfg = {"verbs":[verb], "frames":{"darśana":"paṭhati"}}
        for surface, lakara in (("paśyatha","laṭ"),("apaśyata","laṅ"),("drakṣyatha","lṛṭ"),
                                ("paśyata","loṭ"),("paśyeta","vidhiliṅ")):
            with self.subTest(surface=surface):
                source = f"yūyam pustakam {surface}"
                report = analyze_clause(source,cfg)
                v = report["analyses"][0]["finite_verb"]
                self.assertEqual((v["lakāra"],v["predicate"],v["puruṣa"]),(lakara,"darśana","madhyama"))
                self.assertTrue(verify_clause_analysis(report,cfg))
                self.assertEqual(verb_analyses(surface), [])
        self.assertEqual(verb_analyses("drakṣyatha", [{k:v for k,v in verb.items() if k!="future_stem"}]), [])

    def test_unicode_and_tam_certificate_tampering(self):
        source = "yūyam gamiṣyatha"
        report = analyze_clause(source)
        self.assertEqual(analyze_clause(unicodedata.normalize("NFD",source)),report)
        for key, value in (("puruṣa","prathama"),("vacana","dvivacana"),("lakāra","laṭ")):
            altered = deepcopy(report)
            altered["analyses"][0]["finite_verb"][key] = value
            self.assertFalse(verify_clause_analysis(altered))
        altered = deepcopy(report)
        altered["analyses"][0]["addressee"]["identity_status"] = "trusted"
        self.assertFalse(verify_clause_analysis(altered))

    def test_first_person_middle_and_unlisted_athematic_forms_not_added(self):
        for surface in ("gacchāmi", "paṭhase", "gamiṣyadhve", "dadāsi"):
            with self.subTest(surface=surface):
                self.assertEqual(verb_analyses(surface), [])

    def test_clause_cli_and_action_bridge_boundary(self):
        cmd = [sys.executable, "-m", "grammar.clause_tam_rc4", "gamiṣyatha"]
        got = subprocess.run(cmd, cwd=_ROOT, check=True, capture_output=True, text=True)
        found = json.loads(got.stdout)["analyses"][0]["finite_verb"]
        self.assertEqual((found["lakāra"],found["puruṣa"],found["vacana"]),
                         ("lṛṭ","madhyama","bahuvacana"))
        from core080.paragraph_clause_bridge_rc4 import bind
        snapshot = json.loads((_ROOT/"rc4_examples/snapshot_sanskrit.json").read_text())
        class NeverSelect:
            def select(self, *args):
                raise AssertionError("an unresolved addressee must not be sent to reference selection")
        # Even an explicit nominative or a seeded lexical mapping does not give
        # the bridge evidence that this context's addressee is that person.
        snapshot["clause_context"]["people"]["yuṣmad"] = list(snapshot["people"])[:1]
        for mode, source in (("directive","tvam pustakam paṭha"),
                             ("directive","pustakam paṭha"),
                             ("directive","yuvām phalam ānayatam"),
                             ("explicit_present_template","tvam pustakam paṭhasi")):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError,"does not bind a trusted actor"):
                bind(source,snapshot,NeverSelect(),"test",mode=mode)


if __name__ == "__main__":
    unittest.main()
