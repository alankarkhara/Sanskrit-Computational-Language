"""Reference, ambiguity, generation and boundary checks for the matrix."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from grammar.verb_inflection_matrix_rc4 import VerbTAMError, inspect
from core080.paragraph_rc4 import parse_paragraph, review

FIX = Path("rc4_examples/inflection_matrix.json")
NAMES = ("ekavacana", "dvivacana", "bahuvacana")
PERSON = ("uttama", "madhyama", "prathama")


class Inflections(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIX.read_text(encoding="utf-8"))

    def group(self, root, system, voice):
        rs = inspect(self.data)["readings"]
        return {(r["puruṣa"], r["vacana"]): r["surface"] for r in rs
                if (r["dhātu"], r["system"], r["voice"])==(root,system,voice)}

    def expect(self, root, system, voice, words):
        self.assertEqual(self.group(root,system,voice),
                         dict(zip([(p,n) for p in PERSON for n in NAMES],words.split())))

    def test_reference_present(self):
        self.expect("bhū","laṭ","active","bhavāmi bhavāvaḥ bhavāmaḥ bhavasi bhavathaḥ bhavatha bhavati bhavataḥ bhavanti")
        self.expect("bhū","laṭ","middle","bhave bhavāvahe bhavāmahe bhavase bhavethe bhavadhve bhavate bhavete bhavante")

    def test_reference_past_and_future(self):
        self.expect("bhū","laṅ","active","abhavam abhavāva abhavāma abhavaḥ abhavatam abhavata abhavat abhavatām abhavan")
        self.expect("bhū","lṛṭ","active","bhaviṣyāmi bhaviṣyāvaḥ bhaviṣyāmaḥ bhaviṣyasi bhaviṣyathaḥ bhaviṣyatha bhaviṣyati bhaviṣyataḥ bhaviṣyanti")
        self.expect("paṭh","lṛṅ","active","apaṭhiṣyam apaṭhiṣyāva apaṭhiṣyāma apaṭhiṣyaḥ apaṭhiṣyatam apaṭhiṣyata apaṭhiṣyat apaṭhiṣyatām apaṭhiṣyan")

    def test_reference_moods(self):
        self.expect("bhū","loṭ","middle","bhavai bhavāvahai bhavāmahai bhavasva bhavethām bhavadhvam bhavatām bhavetām bhavantām")
        self.expect("bhū","vidhiliṅ","middle","bhaveya bhavevahi bhavemahi bhavethāḥ bhaveyāthām bhavedhvam bhaveta bhaveyātām bhaveran")

    def test_passive_and_missing_future(self):
        self.expect("paṭh","laṭ","passive","paṭhye paṭhyāvahe paṭhyāmahe paṭhyase paṭhyethe paṭhyadhve paṭhyate paṭhyete paṭhyante")
        self.assertEqual(self.group("paṭh","lṛṭ","passive"),{})
        self.assertEqual(self.group("paṭh","lṛṅ","passive"),{})

    def test_periphrastic_future(self):
        self.expect("dā","luṭ","active","dātāsmi dātāsvaḥ dātāsmaḥ dātāsi dātāsthaḥ dātāstha dātā dātārau dātāraḥ")

    def test_reference_irregulars(self):
        self.expect("nī","liṭ","middle","ninye ninyivahe ninyimahe ninyiṣe ninyāthe ninyidhve ninye ninyāte ninyire")
        self.expect("bhū","luṅ","active","abhūvam abhūva abhūma abhūḥ abhūtam abhūta abhūt abhūtām abhūvan")
        self.expect("bhū","āśīrliṅ","active","bhūyāsam bhūyāsva bhūyāsma bhūyāḥ bhūyāstam bhūyāsta bhūyāt bhūyāstām bhūyāsuḥ")

    def test_syncretism_and_attested_variants_preserved(self):
        for surface, expected in {
            "bhavāni":{("loṭ","uttama"),("leṭ","uttama")},
            "bhaveta":{("vidhiliṅ","madhyama"),("vidhiliṅ","prathama")},
            "ninye":{("liṭ","uttama"),("liṭ","prathama")},
            "nināya":{("liṭ","prathama"),("liṭ","uttama")},
        }.items():
            self.assertEqual({(x["system"],x["puruṣa"]) for x in inspect(self.data,surface)["readings"]},expected)

    def test_supplied_cells_are_never_misrepresented_as_attested(self):
        self.data["verbs"][1]["exact"]=[
          dict(system="liṭ",voice="active",person="uttama",number="ekavacana",
               surface="paṭhām āsa",reference="local test declaration, not scholarly verification")]
        r=inspect(self.data,"paṭhām āsa")
        self.assertEqual(r["readings"][0]["witness"]["basis"],"user_supplied_unverified_cell")
        self.assertEqual(r["executable_candidates"],[])
        self.assertIs(r["authority_inferred"],False)

    def test_matrix_counts_and_missing_slots_are_explicit(self):
        r=inspect(self.data)
        self.assertEqual((r["entries"],r["populated_cells"]),(221,219))
        self.assertEqual(len(r["matrix"]),4*11*3)
        self.assertTrue(all(g["populated"]+len(g["missing"])==9 for g in r["matrix"]))

    def test_general_declared_thematic_middle_all_six_categories(self):
        self.data["verbs"]=[{"root":"nī","stems":{"middle":
            {"present":"naya","imperfect":"anaya","future":"neṣya","conditional":"aneṣya"}}}]
        for system in ("laṭ","laṅ","loṭ","vidhiliṅ","lṛṭ","lṛṅ"):
            self.assertEqual(len(self.group("nī",system,"middle")),9)
        self.assertEqual(self.group("nī","lṛṅ","middle")["uttama","ekavacana"],"aneṣye")

    def test_malformed_registry_fails_without_partial_results(self):
        for stems in ({"active":{"future":"bhava"}},{"passive":{"future":"neṣya"}},
                      {"middle":{"present":"bhū"}},{"invented":{"present":"bhava"}}):
            bad=deepcopy(self.data)
            bad["verbs"][0]["stems"]=stems
            with self.subTest(stems=stems),self.assertRaises(VerbTAMError):
                inspect(bad)

    def test_new_analyses_do_not_expand_the_action_path(self):
        snap=json.loads(Path("rc4_examples/snapshot_sanskrit.json").read_text())
        for clause in ("pustakam paṭhāmi", "rāmaḥ pustakam apaṭhiṣyat"):
            task=parse_paragraph(f'(pariccheda t (pada p (vākyam "{clause}") (kāla "2026-12-07T18:10:00Z")))')
            with self.subTest(clause=clause),self.assertRaises(ValueError):
                review(task,snap)


if __name__=="__main__":
    unittest.main()
