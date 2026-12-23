extern crate test_utils;
use std::sync::OnceLock;

use test_utils::*;

static S: OnceLock<Tester> = OnceLock::new();

fn get_tester() -> &'static Tester {
    S.get_or_init(|| Tester::with_svara_rules())
}

/// Asserts that the prAdi tatpurusha of `purva` and `uttara` has the given svara-marked forms.
fn assert_has_pradi_tatpurusha(s: &Tester, purva: &str, uttara: &str, expected: &[&str]) {
    use vidyut_prakriya::args::Linga::Pum;
    use vidyut_prakriya::args::SamasaType::Tatpurusha;
    use vidyut_prakriya::args::Vacana::Eka;
    use vidyut_prakriya::args::Vibhakti::Prathama;

    let samasa = samasa(
        Tatpurusha,
        vec![pada_avyaya(purva), pada(uttara, Pum, Prathama, Eka)],
    );
    s.assert_has_samasas(&samasa, expected);
}

#[test]
fn sutra_6_2_27() {
    let s = get_tester();
    s.assert_has_karmadharaya("kumAra", "pratyenas", &["ku/mArapratyenas"]);
}

#[ignore]
#[test]
fn sutra_6_2_179() {
    let s = get_tester();
    s.assert_has_bahuvrihi("antar", "vana", &["antarvaRa/"]);
}

#[ignore]
#[test]
fn sutra_6_2_180() {
    let s = get_tester();
    s.assert_has_bahuvrihi("pra", "antar", &["prAnta/r"]);
}

#[test]
fn sutra_6_2_185() {
    let s = get_tester();
    assert_has_pradi_tatpurusha(s, "aBi", "muKa", &["aBimuKa/"]);
}

#[test]
fn sutra_6_2_186() {
    let s = get_tester();
    assert_has_pradi_tatpurusha(s, "apa", "muKa", &["apamuKa/"]);
}

#[test]
fn sutra_6_2_187() {
    let s = get_tester();
    assert_has_pradi_tatpurusha(s, "apa", "sPiga", &["apasPiga/"]);
    assert_has_pradi_tatpurusha(s, "apa", "pUta", &["apapUta/"]);
    assert_has_pradi_tatpurusha(s, "apa", "vIRA", &["apavIRA/"]);
    assert_has_pradi_tatpurusha(s, "apa", "aYjas", &["apAYja/s"]);
    assert_has_pradi_tatpurusha(s, "apa", "aDvan", &["apADva/n"]);
    assert_has_pradi_tatpurusha(s, "apa", "kukzi", &["apakukzi/"]);
    assert_has_pradi_tatpurusha(s, "apa", "sIra", &["apasIra/"]);
    assert_has_pradi_tatpurusha(s, "apa", "nAman", &["apanAma/n"]);

    // TODO: apahala, etc.
}

#[test]
fn cert65_6_2_179_180_typed_compound() {
    use vidyut_prakriya::args::{Linga::Pum,SamasaType::Bahuvrihi,Vacana::Eka,Vibhakti::Prathama};
    use vidyut_prakriya::Vyakarana;
    let v=Vyakarana::builder().use_svaras(true).build();
    let a=samasa(Bahuvrihi,vec![pada_avyaya("antar"),pada("vana",Pum,Prathama,Eka)]);
    let ps=v.derive_samasas(&a);
    let forms=ps.iter().map(|p|p.text()).collect::<std::collections::BTreeSet<_>>();
    assert_eq!(forms,["antarvaRa/".to_string(),"antarvaRa/ka".to_string()].into_iter().collect());
    assert!(ps.iter().filter(|p|p.text()=="antarvaRa/ka").all(|p|p.history().iter().any(|s|s.rule().code()=="5.4.154")));
    assert!(ps.iter().all(|p|p.history().iter().any(|s|s.rule().code()=="8.4.5")));
    assert_has_pradi_tatpurusha(get_tester(),"pra","anta",&["prAnta/"]);
    assert_has_pradi_tatpurusha(get_tester(),"pari","anta",&["paryanta/"]);
}
