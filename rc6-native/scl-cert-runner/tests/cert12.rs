use test_utils::*;
use vidyut_prakriya::args::{Taddhita as T, TaddhitaArtha::*, BaseKrt as K, Gana::*, Linga::*, Vibhakti::*, Vacana::*, SamasaType, Pratipadika, Slp1String};
#[test]
fn rule_5_3_30() {
    let p=create_krdanta("prAc", &["pra"], &d("ancu~",Bhvadi), K::kvin);
    assert_has_artha_taddhita(p, DirectionalReference, T::astAti, &["prAg","prAk"]);
    assert_has_artha_taddhita("prAc", DirectionalReference, T::astAti, &[]);
}
#[test]
fn rule_5_3_59() {
    let p=create_krdanta("kartf",&[], &d("qukf\\Y",Tanadi), K::tfc);
    Tester::with_chaandasa().assert_has_artha_taddhita(p.clone(), VedicAgentDegree,T::izWan,&["karizWa"]);
    assert_has_artha_taddhita(p,VedicAgentDegree,T::izWan,&[]);
}
#[test]
fn rule_5_3_72() {
    for (base, voiced, unvoiced) in [("Dik","Dakid","Dakit"),("hiruk","hirakud","hirakut"),("pfTak","pfTakad","pfTakat")] {
        let p=Pratipadika::avyaya(Slp1String::from(base).unwrap());
        assert_has_artha_taddhita(p, Kutsite,T::akac,&[voiced,unvoiced]);
    }
    assert_has_artha_taddhita("pfTak", Kutsite,T::akac,&[]);
}
#[test]
fn rule_5_3_106() {
    let p=samasa(SamasaType::Kevala,vec![pada("kAka",Pum,Prathama,Eka),pada("tAla",Pum,Prathama,Eka)]);
    assert_has_artha_taddhita(p,CoincidentalResemblance,T::Ca,&["kAkatAlIya"]);
    assert_has_artha_taddhita("kAkatAla",CoincidentalResemblance,T::Ca,&[]);
}
#[test]
fn rule_5_3_119() {
    assert_has_artha_taddhita("lohaDvaja",NonLeaderAssociation,T::Yya,&["lOhaDvajya"]);
    assert_has_artha_taddhita("vfka",AyudhaJiviSangha,T::weRyaR,&["vArkeRya"]);
}
#[test]
fn rule_5_3_56_5_4_11() {
    use vidyut_prakriya::args::{Tinanta, Prayoga, Lakara, Purusha};
    let build=|degree| Tinanta::builder().dhatu(d("qupa\\ca~^z",Bhvadi)).prayoga(Prayoga::Kartari)
        .lakara(Lakara::Lat).purusha(Purusha::Prathama).vacana(Eka).pada(vidyut_prakriya::args::DhatuPada::Parasmaipada).verb_superlative(degree).build().unwrap();
    assert_has_results(Tester::default().derive_tinantas(&build(true)), &["pacatitamAm"]);
    assert_has_results(Tester::default().derive_tinantas(&build(false)), &["pacati"]);
}
#[test]
fn rule_5_4_9() {
    assert_has_artha_taddhita("brAhmaRajAti",ClassBearingIndividual,T::Ca,&["brAhmaRajAtIya"]);
    assert_has_artha_taddhita("brAhmaRa",ClassBearingIndividual,T::Ca,&[]);
}
#[test]
fn rule_5_4_10() {
    assert_has_artha_taddhita("pitfsTAna",EquivalentPosition,T::Ca,&["pitfsTAnIya"]);
    assert_has_artha_taddhita("go",EquivalentPosition,T::Ca,&[]);
}
#[test]
fn rule_5_4_13() {
    assert_has_artha_taddhita("anugAdin",Svarthe,T::Wak,&["AnugAdika"]);
}
#[test]
fn rule_5_4_22() {
    assert_has_artha_taddhita("modaka",AbundantSubject,T::Wak,&["mOdakika"]);
    assert_has_artha_taddhita("modaka",AbundantSubject,T::mayaw,&["modakamaya"]);
}
#[test]
fn rule_5_4_30_31_32() {
    for context in [RedGem,TemporaryRedness,DyedRed] {
        assert_has_artha_taddhita("lohita",context,T::kan,&["lohitaka"]);
        assert_has_artha_taddhita("Sukla",context,T::kan,&[]);
    }
}
#[test]
fn rule_5_4_36() {
    assert_has_artha_taddhita("karman",SpeechDirectedAction,T::aR,&["kArmaRa"]);
}
#[test]
fn rule_5_4_37() {
    assert_has_artha_taddhita("ozaDi",MedicinalSubstance,T::aR,&["OzaDa"]);
}
#[test]
fn rule_5_4_38() {
    assert_has_artha_taddhita("prajYa",Svarthe,T::aR,&["prAjYa"]);
    assert_has_artha_taddhita("banDu",Svarthe,T::aR,&["bAnDava"]);
}
#[test]
fn rule_5_4_40() {
    assert_has_artha_taddhita("mfd",Prashamsa,T::sa,&["mftsa"]);
    assert_has_artha_taddhita("mfd",Prashamsa,T::sna,&["mftsna"]);
}
#[test]
fn rule_5_4_41() {
    let t=Tester::with_chaandasa();
    t.assert_has_artha_taddhita("vfka",Prashamsa,T::til,&["vfkati"]);
    t.assert_has_artha_taddhita("jyezWa",Prashamsa,T::tAtil,&["jyezWatAti"]);
    assert_has_artha_taddhita("vfka",Prashamsa,T::til,&[]);
}
#[test]
fn rule_5_4_49() {
    assert_has_artha_taddhita("pravAhikA",DiseaseRemoval,T::tasi,&["pravAhikAtas"]);
    assert_has_artha_taddhita("kAsa",DiseaseRemoval,T::tasi,&["kAsatas"]);
}
#[test]
fn rule_2_4_62() {
    let p=artha_taddhitanta("vfka",AyudhaJiviSangha,T::weRyaR);
    assert_has_sup_1s(&p,Pum,&["vArkeRyaH"]);
    assert_has_sup_1d(&p,Pum,&["vArkeRyO"]);
    assert_has_sup_1p(&p,Pum,&["vfkAH"]);
    let p=artha_taddhitanta("lohaDvaja",NonLeaderAssociation,T::Yya);
    assert_has_sup_1p(&p,Pum,&["lohaDvajAH"]);
}
#[test]
fn rule_5_4_12() {
    use vidyut_prakriya::args::{Tinanta, Prayoga, Lakara, Purusha, DhatuPada};
    let p=Tinanta::builder().dhatu(d("qupa\\ca~^z",Bhvadi)).prayoga(Prayoga::Kartari)
        .lakara(Lakara::Lat).purusha(Purusha::Prathama).vacana(Eka).pada(DhatuPada::Parasmaipada)
        .verb_superlative(true).build().unwrap();
    assert_has_results(Tester::with_chaandasa().derive_tinantas(&p), &["pacatitamAm","pacatitamam"]);
    assert_has_results(Tester::default().derive_tinantas(&p), &["pacatitamAm"]);
}
