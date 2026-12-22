// Bounded explicit-condition evidence. Expectations from source texts or original fixtures.
use test_utils::*;
use vidyut_prakriya::args::{Taddhita as T, TaddhitaArtha::*, BaseKrt, Gana, Krdanta, Pratipadika, Taddhitanta};
#[test]
fn kta_not_literal_5_4_4() {
    // Kāśikā on 5.4.4: bhinnaka from bhinna in the incomplete-action sense.
    let v=vidyut_prakriya::Vyakarana::builder().log_steps(true).build();
    let k=Krdanta::new(d("Bi\\di~^r", Gana::Rudhadi), BaseKrt::kta);
    let q=Taddhitanta::builder().pratipadika(Pratipadika::from(k.clone())).taddhita(T::kan).artha(AnatyantaGati).build().unwrap();
    assert_has_results(v.derive_taddhitantas(&q), &["Binnaka"]);
    // Same spelling, but no kta morphology.
    assert_has_artha_taddhita("kta", AnatyantaGati, T::kan, &[]);
    assert_has_artha_taddhita("Binna", AnatyantaGati, T::kan, &[]);
}
#[test]
fn same_ka_different_semantic_licenses() {
    // The same surface can be derived under distinct supplied semantic contexts.
    assert_has_artha_taddhita("aSva", Ajnate, T::ka, &["aSvaka"]);
    assert_has_artha_taddhita("aSva", Kutsite, T::ka, &["aSvaka"]);
    assert_has_artha_taddhita("tEla", Alpe, T::ka, &["tElaka"]);
    assert_has_artha_taddhita("Gfta", Alpe, T::ka, &["Gftaka"]);
    assert_has_artha_taddhita("putra", Anukampayam, T::ka, &["putraka"]);
    assert_has_artha_taddhita("vfkza", Hrasve, T::ka, &["vfkzaka"]);
    assert_has_artha_taddhita("kuwI", Hrasve, T::ka, &[]);
}
#[test]
fn contextual_affixes() {
    assert_has_artha_taddhita("vatsa", TasmaiHitam, T::Ca, &["vatsIya"]);
    assert_has_artha_taddhita("prAkAra", TadarthamVikrtehPrakrtau, T::Ca, &["prAkArIya"]);
    assert_has_artha_taddhita("prAkAra", TadAsyaTadAsminSyat, T::Ca, &["prAkArIya"]);
    assert_has_artha_taddhita("bali", TadarthamVikrtehPrakrtau, T::QaY, &["bAleya"]);
    assert_has_artha_taddhita("bali", TadarthamVikrtehPrakrtau, T::Ca, &[]);
    assert_has_artha_taddhita("zazwi", TenaKritam, T::Wak, &[]);
    assert_has_artha_taddhita("zazwi", TenaKritam, T::WaY, &["zAzwika"]);
    assert_has_artha_taddhita("vrIhi", TadDharatiVahatiAvahati, T::Wak, &[]);
}
#[test]
fn vedic_specific_affix_4_4_112() {
    let t=Tester::with_chaandasa();
    t.assert_has_artha_taddhita("veSanta", TatraBhava, T::aR, &["vESanta"]);
    t.assert_has_artha_taddhita("himavat", TatraBhava, T::aR, &["hEmavata"]);
}
