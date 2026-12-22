// Explicit contextual scope checks from the sutras and Kāśikā examples.
use test_utils::*;
use vidyut_prakriya::args::Taddhita as T;
use vidyut_prakriya::args::TaddhitaArtha::*;
#[test]
fn lexical_sv_arthe_27_29() {
    assert_has_artha_taddhita("deva", Svarthe, T::tal, &["devatA"]);
    assert_has_artha_taddhita("avi", Svarthe, T::ka, &["avika"]);
    assert_has_artha_taddhita("yAva", Svarthe, T::kan, &["yAvaka"]);
}
#[test]
fn lexical_sv_arthe_33_35() {
    assert_has_artha_taddhita("kAla", Svarthe, T::kan, &["kAlaka"]);
    assert_has_artha_taddhita("vinaya", Svarthe, T::Wak, &["vEnayika"]);
    assert_has_artha_taddhita("vAc", Svarthe, T::Wak, &["vAcika"]);
}
#[test]
fn lexical_sv_arthe_39() {
    assert_has_artha_taddhita("mfd", Svarthe, T::tikan, &["mfttikA"]);
    assert_has_artha_taddhita("jala", Svarthe, T::tikan, &[]);
}
#[test]
fn qac_lexical_scope_5_4_58_through_66() {
    // Independently reproduced fixtures from upstream vyakarana_lisp_wrap unit tests.
    use vidyut_prakriya::args::{GatiKind, BaseKrt, Gana, Krdanta};
    let v=vidyut_prakriya::Vyakarana::builder().log_steps(true).build();
    let kr=d("qukf\\Y",Gana::Tanadi);
    for word in ["dvitIya","tftIya","Samba","bIja","dviguRa","samaya","sapatra","nizpatra","nizkula","suKa","priya","SUla","satya"] {
        let expected=format!("{}Akftya",word.strip_suffix('a').unwrap_or(word));
        let with_gati=kr.clone().with_gati(GatiKind::DAc,word);
        assert_has_results(v.derive_krdantas(&Krdanta::new(with_gati,BaseKrt::ktvA)), &[&expected]);
    }
    for dhatu in [d("BU",Gana::Bhvadi),d("asa~",Gana::Adadi)] {
        let d=dhatu.with_gati(GatiKind::DAc,"suKa");
        assert_has_results(v.derive_krdantas(&Krdanta::new(d,BaseKrt::ktvA)), &[]);
    }
}
