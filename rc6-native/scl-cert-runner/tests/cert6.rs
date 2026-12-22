// Independent source-anchored scope checks. Upstream fixtures remain unchanged.
use test_utils::*;
use vidyut_prakriya::args::Taddhita as T;
use vidyut_prakriya::args::TaddhitaArtha::*;

#[test]
fn ekac_ca_pracam_5_3_94_context() {
    // Kāśikā: qatarac or qatamac in their respective contexts.
    assert_has_artha_taddhita("eka", DvayorEka, T::qatarac, &["ekatara"]);
    assert_has_artha_taddhita("eka", BahunamEka, T::qatamac, &["ekatama"]);
    assert_has_artha_taddhita("eka", DvayorEka, T::qatamac, &[]);
    assert_has_artha_taddhita("eka", BahunamEka, T::qatarac, &[]);
}

#[test]
fn mrdas_tikan_5_4_39() {
    assert_has_taddhita("mfd", T::tikan, &["mfttikA"]);
    assert_has_taddhita("mft", T::tikan, &["mfttikA"]);
    assert_has_taddhita("jala", T::tikan, &[]);
}

#[test]
fn madhyan_mah_4_3_8_affix_discrepancy() {
    // Sūtra prescribes ma, not aR as the ignored upstream fixture requests.
    assert_has_artha_taddhita("maDya", TatraJata, T::ma, &["maDyama"]);
    assert_has_artha_taddhita("maDya", TatraJata, T::aR, &[]);
}

#[test]
fn directional_yat_4_2_101() {
    assert_has_taddhita("div", T::yat, &["divya"]);
    assert_has_taddhita("dyu", T::yat, &["divya"]);
    assert_has_taddhita("udac", T::yat, &["udIcya"]);
    assert_has_taddhita("pratyac", T::yat, &["pratIcya"]);
}

#[test]
fn vedic_qyarn_4_4_111_scope() {
    let t = Tester::with_chaandasa();
    t.assert_has_artha_taddhita("nadI", TatraBhava, T::qyaR, &["nAdya"]);
    t.assert_has_artha_taddhita("pATas", TatraBhava, T::qyaR, &["pATya"]);
    assert_has_artha_taddhita("nadI", TatraBhava, T::qyaR, &[]);
}
