import unittest,itertools
from copy import deepcopy
from rc6.morphology_c3 import *
from rc6.clause_c3 import analyze_sanskrit,analyze_english,resolve_sanskrit
from rc6.clause import Entity
from rc6.workplace import analyze_workplace
from rc6.review import Document
from rc6.workflow import Person

ES=[Entity("rama","person",("rāma","Maya"),"fictional:r"),
    Entity("teacher","person",("guru",),"fictional:g"),
    Entity("sita","person",("sītā","Jon"),"fictional:s"),
    Entity("book","document",("pustaka","packet"),"fictional:b"),
    Entity("home","location",("gṛha","office"),"fictional:h"),
    Entity("archive","location",("archive",),"fictional:a")]
CTX=dict(session="s",snapshot="x")

class C3Tests(unittest.TestCase):
    def test_nominal_examples(self):
        rows=[("agni","prathamā","bahuvacana","agnayaḥ"),("agni","caturthī","ekavacana","agnaye"),
              ("hari","tṛtīyā","ekavacana","hariṇā"),("guru","tṛtīyā","ekavacana","guruṇā"),
              ("guru","ṣaṣṭhī","bahuvacana","gurūṇām"),("guru","dvitīyā","bahuvacana","gurūn"),
              ("guru","saptamī","ekavacana","gurau"),("guru","ṣaṣṭhī","dvivacana","gurvoḥ")]
        for lemma,c,n,expected in rows:self.assertEqual(generate_nominal(lemma,c,n)["surface"],expected)
    def test_nominal_full_roundtrip(self):
        count=0
        for lemma,case,num in itertools.product(NOMINALS,CASES,NUMBERS):
            cell=generate_nominal(lemma,case,num)
            self.assertIn(cell,nominal_analyses(cell["surface"]))
            self.assertIsNone(cell["semantic_karaka"]);count+=1
        self.assertEqual(count,len(NOMINALS)*24)
    def test_nominal_syncretism_and_custom_declarations(self):
        self.assertEqual({c["vibhakti"] for c in nominal_analyses("gurū")},{"prathamā","dvitīyā","sambodhana"})
        self.assertEqual(generate_nominal("kavi","caturthī","ekavacana",{"kavi":"i_m"})["surface"],"kavaye")
        with self.assertRaises(ValueError):generate_nominal("kavi","prathamā","ekavacana")
        with self.assertRaises(ValueError):generate_nominal("guru","prathamā","ekavacana",{"guru":"a_m"})
    def test_thematic_and_passive_cells(self):
        for form,lakara,voice,person in [("paṭhāmi","laṭ","active","uttama"),("apaṭham","laṅ","active","uttama"),
                                         ("paṭhiṣyāmaḥ","lṛṭ","active","uttama"),("paṭheyam","vidhiliṅ","active","uttama"),
                                         ("paṭhāni","loṭ","active","uttama"),("paṭhyāvahe","laṭ","passive","uttama")]:
            self.assertTrue(any((v["lakāra"],v["voice"],v["puruṣa"])==(lakara,voice,person) for v in verb_analyses(form)),form)
    def test_verb_full_roundtrip(self):
        cells=list(verb_inventory())
        self.assertEqual(len(cells),225)
        for v in cells:self.assertIn(v,verb_analyses(v["surface"]))
    def test_verb_declared_not_guessed(self):
        self.assertEqual(verb_analyses("likhāmi"),[])
        d=[dict(predicate="likhati",dhātu="likh",present_stem="likha")]
        self.assertTrue(any(v["puruṣa"]=="uttama" for v in verb_analyses("likhāmi",d)))
        with self.assertRaises(ValueError): list(verb_inventory([dict(predicate="bhavati",dhātu="bhū",present_stem="bhava")]))
    def test_three_root_serial_derivation(self):
        for root,w in (("bhū","bhavati"),("nī","nayati"),("paṭh","paṭhati")):
            r=derive_present(root,lakara="laṭ",voice="active",person="prathama",number="ekavacana")
            self.assertEqual(r["surface"],w)
            self.assertEqual(r["steps"][0]["before"],[root])
            self.assertEqual("".join(r["steps"][-1]["after"]),w)
            self.assertTrue(all(a["after"]==b["before"] for a,b in zip(r["steps"],r["steps"][1:])))
        with self.assertRaises(ValueError):derive_present("gam",lakara="laṭ",voice="active",person="prathama",number="ekavacana")
        with self.assertRaises(ValueError):derive_present("bhū",lakara="laṅ",voice="active",person="prathama",number="ekavacana")
    def test_tam_remains_in_identity(self):
        values=[]
        for source,tense in [("guruḥ pustakam paṭhati","present"),("guruḥ pustakam apaṭhat","past"),("guruḥ pustakam paṭhiṣyati","future")]:
            r=analyze_sanskrit(source,ES,**CTX)
            self.assertEqual(r["status"],"represented")
            c=r["candidates"][0];self.assertEqual(c["meaning"]["grammatical_tam"]["tense"],tense);values.append(c["id"])
        self.assertEqual(len(set(values)),3)
    def test_active_passive_voice_not_erased(self):
        a=analyze_sanskrit("rāmaḥ pustakam paṭhati",ES,**CTX)
        b=analyze_sanskrit("rāmeṇa pustakam paṭhyate",ES,**CTX)
        self.assertEqual(a["candidates"][0]["meaning"]["roles"],b["candidates"][0]["meaning"]["roles"])
        self.assertNotEqual(a["candidates"][0]["id"],b["candidates"][0]["id"])
        self.assertEqual(b["tam"]["voice"],"passive")
    def test_first_and_second_person_grounding(self):
        for source,p,key in (("ahaṃ pustakam paṭhāmi","speaker","rama"),("tvam pustakam paṭhasi","addressee","sita")):
            self.assertEqual(analyze_sanskrit(source,ES,**CTX)["status"],"needs_evidence")
            x=analyze_sanskrit(source,ES,participants={p:key},**CTX)
            self.assertEqual(x["status"],"represented")
            self.assertEqual(x["candidates"][0]["meaning"]["roles"]["karta"]["id"],key)
    def test_imperative_does_not_authorize(self):
        o=analyze_sanskrit("guruḥ pustakam paṭhatu",ES,**CTX)
        self.assertEqual(o["candidates"][0]["meaning"]["speech_act"],"request")
        self.assertFalse(o["authorized"]);self.assertFalse(o["executed"])
    def test_optative_is_not_hard_obligation(self):
        o=analyze_sanskrit("guruḥ pustakam paṭhet",ES,**CTX)
        self.assertEqual(o["status"],"needs_clarification")
        self.assertEqual(o["candidates"],[])
        self.assertEqual(o["tam"]["mood"],"optative")
    def test_relation_state_nonaction(self):
        a=analyze_sanskrit("pustakam gṛhe asti",ES,**CTX)
        b=analyze_sanskrit("pustakam gṛhe na asti",ES,**CTX)
        self.assertEqual(a["candidates"][0]["meaning"]["predicate_kind"],"relation")
        self.assertEqual(b["candidates"][0]["meaning"]["polarity"],"negative")
        self.assertEqual(analyze_sanskrit("pustakam asti",ES,**CTX)["status"],"unsupported")
    def test_no_omitted_or_plural_role(self):
        for t in ("pustakam paṭhyate","gurū pustakam paṭhataḥ","rāmaḥ pustakam na paṭhatu","rāmaḥ pustakam paṭhati extra"):
            self.assertEqual(analyze_sanskrit(t,ES,**CTX)["status"],"unsupported",t)
    def test_send_protected_confirmation_full_tam(self):
        t="rāmaḥ pustakam sītāyai preṣayiṣyati"
        e=ES+[Entity("book2","document",("pustaka",),"fictional:2")]
        x=analyze_sanskrit(t,e,**CTX)
        self.assertEqual(x["status"],"needs_confirmation");self.assertEqual(len(x["candidates"]),6)
        cid=x["candidates"][0]["id"];qid=x["question"]["id"]
        lookup=lambda receipt,s,snap,q:cid if (receipt,s,snap,q)==("verified","s","x",qid) else None
        y=resolve_sanskrit(t,e,receipt="verified",trusted_receipt_lookup=lookup,**CTX)
        self.assertEqual(y["status"],"confirmed");self.assertEqual(y["candidates"],[x["candidates"][0]])
        self.assertEqual(resolve_sanskrit(t,e,receipt="verified",trusted_receipt_lookup=lookup,session="s",snapshot="different")["status"],"needs_confirmation")
    def test_english_tense_state_move(self):
        for source,pred,tense,polarity in [("Maya reviewed the packet.","review","past","positive"),
                ("Maya did not read the packet.","read","past","negative"),("Maya will draft the packet.","draft","future_marked","positive"),
                ("The packet was not confidential.","confidential","past","negative"),("The packet is in the office.","located","present","positive"),
                ("Maya moved the packet from the office to the archive.","move","past","positive")]:
            r=analyze_english(source,ES,**CTX);self.assertEqual(r["status"],"represented",source)
            m=r["candidates"][0]["meaning"];self.assertEqual((m["predicate"],m["grammatical_tam"]["tense"],m["polarity"]),(pred,tense,polarity))
    def test_english_fallback_never_broadens(self):
        for s in ("Maya read the packet.","Maya reviewed the latest packet.","Maya reviewed the packet yesterday.","Maya will send the packet to Jon then update it.","Maya reviewed the packet. Extra."):
            self.assertEqual(analyze_english(s,ES,**CTX)["status"],"unsupported",s)
    def test_workplace_new_route_backwards_compatible(self):
        packet=dict(language="english",source="Maya reviewed the packet.",context={})
        o=analyze_workplace(packet,[Document("book","Packet",("packet",),provenance="doc")],people=[Person("rama","Maya",("Maya",),"dir")],**CTX)
        self.assertEqual(o["route"],"rc6_c3_clause_review")
        self.assertFalse(o["clause_review"]["authorized"])
    def test_sanskrit_homography_and_scope_not_guessed(self):
        self.assertTrue(len(nominal_analyses("guruṇā"))>=1)
        self.assertEqual(analyze_sanskrit("rāmeṇa pustakam na paṭhyate",ES,**CTX)["candidates"][0]["meaning"]["polarity"],"negative")

if __name__=="__main__":unittest.main()
