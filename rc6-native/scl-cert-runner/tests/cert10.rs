use test_utils::*;
use vidyut_prakriya::args::{Taddhita as T, TaddhitaArtha::*};
#[test]
fn rule_5_2_59() {
    assert_has_artha_taddhita("mitrAvaruRa", MatvarthaHymn, T::Ca, &["mitrAvaruRIya"]);
    assert_has_artha_taddhita("yajYAyajYa", MatvarthaHymn, T::Ca, &["yajYAyajYIya"]);
    assert_has_artha_taddhita("mitrAvaruRa", MatvarthaHymn, T::matup, &[]);
}
#[test]
fn rule_5_2_60() {
    assert_has_artha_taddhita("dIrGajIvita", MatvarthaChapter, T::Ca, &["dIrGajIvita","dIrGajIvitIya"]);
    assert_has_artha_taddhita("palitastamBa", MatvarthaChapter, T::Ca, &["palitastamBa","palitastamBIya"]);
}
#[test]
fn rule_5_2_66() {
    assert_has_artha_taddhita("keSa", Prasita, T::kan, &["keSaka"]);
    assert_has_artha_taddhita("keSanaKa", Prasita, T::kan, &["keSanaKaka"]);
    assert_has_artha_taddhita("Dana", Prasita, T::kan, &[]);
}
#[test]
fn rule_5_2_71() {
    assert_has_artha_taddhita("brAhmaRa", SpecificLocalName, T::kan, &["brAhmaRaka"]);
    assert_has_artha_taddhita("uzRa", SpecificLocalName, T::kan, &["uzRaka"]);
    assert_has_artha_taddhita("keSa", SpecificLocalName, T::kan, &[]);
}
#[test]
fn rule_5_2_73() {
    assert_has_artha_taddhita("aDyArUQa", ExcessQuantity, T::kan, &["aDika"]);
    assert_has_artha_taddhita("aDika", ExcessQuantity, T::kan, &[]);
}
#[test]
fn rule_5_2_74() {
    assert_has_artha_taddhita("anu", Kamita, T::kan, &["anuka"]);
    assert_has_artha_taddhita("aBi", Kamita, T::kan, &["aBika","aBIka"]);
    assert_has_artha_taddhita("pra", Kamita, T::kan, &[]);
}
#[test]
fn rule_5_2_76() {
    assert_has_artha_taddhita("ayaHSUla", Anvicchati, T::Wak, &["AyaHSUlika"]);
    assert_has_artha_taddhita("daRqAjina", Anvicchati, T::WaY, &["dARqAjinika"]);
    assert_has_artha_taddhita("daRqAjina", Anvicchati, T::Wak, &[]);
}
#[test]
fn rule_5_2_78() {
    assert_has_artha_taddhita("devadatta", GroupLeader, T::kan, &["devadattaka"]);
    assert_has_artha_taddhita("brahmadatta", GroupLeader, T::kan, &["brahmadattaka"]);
    assert_has_artha_taddhita("devadatta", GroupLeader, T::Wan, &[]);
}
#[test]
fn rule_5_2_79() {
    assert_has_artha_taddhita("SfNKala", CamelTether, T::kan, &["SfNKalaka"]);
    assert_has_artha_taddhita("rajju", CamelTether, T::kan, &[]);
}
#[test]
fn rule_5_2_81() {
    assert_has_artha_taddhita("dvitIya", NamedDisease, T::kan, &["dvitIyaka"]);
    assert_has_artha_taddhita("vizapuzpa", NamedDisease, T::kan, &["vizapuzpaka"]);
    assert_has_artha_taddhita("Dana", NamedDisease, T::kan, &[]);
}
#[test]
fn rule_5_2_82() {
    assert_has_artha_taddhita("guqApUpa", NamedStapleFood, T::kan, &["guqApUpaka"]);
    assert_has_artha_taddhita("tilApUpa", NamedStapleFood, T::kan, &["tilApUpaka"]);
    assert_has_artha_taddhita("kulmAza", NamedStapleFood, T::kan, &[]);
}
#[test]
fn rule_5_2_83() {
    assert_has_artha_taddhita("kulmAza", NamedStapleFood, T::aY, &["kOlmAza"]);
    assert_has_artha_taddhita("tilApUpa", NamedStapleFood, T::aY, &[]);
}
#[test]
fn rule_5_2_85() {
    assert_has_artha_taddhita("SrAdDa", ShraddhaEaten, T::ini, &["SrAdDin"]);
    assert_has_artha_taddhita("SrAdDa", ShraddhaEaten, T::Wan, &["SrAdDika"]);
    assert_has_artha_taddhita("odana", ShraddhaEaten, T::ini, &[]);
}
#[test]
fn rule_5_2_86() {
    assert_has_artha_taddhita("pUrva", PreviouslyPerformed, T::ini, &["pUrvin"]);
    assert_has_artha_taddhita("pUrva", PreviouslyPerformed, T::Wan, &[]);
}
#[test]
fn rule_5_2_87() {
    assert_has_artha_taddhita("kftapUrva", PreviouslyPerformed, T::ini, &["kftapUrvin"]);
    assert_has_artha_taddhita("BuktapUrva", PreviouslyPerformed, T::ini, &["BuktapUrvin"]);
    assert_has_artha_taddhita("apUrva", PreviouslyPerformed, T::ini, &[]);
}
#[test]
fn rule_5_2_88() {
    assert_has_artha_taddhita("izwa", CompletedAction, T::ini, &["izwin"]);
    assert_has_artha_taddhita("pUrta", CompletedAction, T::ini, &["pUrtin"]);
    assert_has_artha_taddhita("keSa", CompletedAction, T::ini, &[]);
}
#[test]
fn rule_5_2_90() {
    assert_has_artha_taddhita("anupada", Tracker, T::ini, &["anupadin"]);
    assert_has_artha_taddhita("pada", Tracker, T::ini, &[]);
}
#[test]
fn rule_5_2_114() {
    assert_has_artha_taddhita("SfNga", MatvarthaName, T::inac, &["SfNgiRa"]);
    assert_has_artha_taddhita("mala", MatvarthaName, T::inac, &["malina"]);
    assert_has_artha_taddhita("mala", MatvarthaName, T::Wan, &[]);
}
#[test]
fn rule_5_2_120() {
    assert_has_artha_taddhita("rUpa", MatvarthaForm, T::yap, &["rUpya"]);
    assert_has_artha_taddhita("rUpa", MatvarthaForm, T::matup, &[]);
    assert_has_artha_taddhita("rUpa", TadAsyaAstiAsmin, T::matup, &["rUpavat"]);
}
#[test]
fn rule_5_2_130() {
    let p=artha_taddhitanta("paYcan", Purana, T::qaw);
    assert_has_artha_taddhita(p, MatvarthaAge, T::ini, &["paYcamin"]);
    assert_has_artha_taddhita("paYcama", MatvarthaAge, T::ini, &[]);
}
#[test]
fn rule_5_2_138() {
    assert_has_artha_taddhita("kam", MatvarthaWaterJoy, T::ba, &["kamba"]);
    assert_has_artha_taddhita("Sam", MatvarthaWaterJoy, T::Ba, &["SamBa"]);
    assert_has_artha_taddhita("kam", MatvarthaWaterJoy, T::yus, &["kaMyu"]);
    assert_has_artha_taddhita("kam", MatvarthaWaterJoy, T::ti, &["kanti"]);
    assert_has_artha_taddhita("kam", MatvarthaWaterJoy, T::tu, &["kantu"]);
    assert_has_artha_taddhita("kam", MatvarthaWaterJoy, T::ta, &["kanta"]);
    assert_has_artha_taddhita("kam", MatvarthaWaterJoy, T::yas, &["kaMya"]);
}
#[test]
fn rule_5_2_140() {
    assert_has_artha_taddhita("aham", MatvarthaPrideAuspiciousness, T::yus, &["ahaMyu"]);
    assert_has_artha_taddhita("SuBam", MatvarthaPrideAuspiciousness, T::yus, &["SuBaMyu"]);
    assert_has_artha_taddhita("aham", TadAsyaAstiAsmin, T::yus, &[]);
}
#[test]
fn rule_5_2_13() {
    assert_has_artha_taddhita("adyaSvas", ImminentBirth, T::Ka, &["adyaSvIna"]);
    assert_has_artha_taddhita("adya", ImminentBirth, T::Ka, &[]);
}
#[test]
fn rule_5_2_14() {
    assert_has_artha_taddhita("Agu", CowPaymentService, T::Ka, &["AgavIna"]);
    assert_has_artha_taddhita("go", CowPaymentService, T::Ka, &[]);
}
#[test]
fn rule_5_2_20() {
    assert_has_artha_taddhita("SAlApraveSa", Timid, T::KaY, &["SAlIna"]);
    assert_has_artha_taddhita("kUpAvatAra", ImproperAct, T::KaY, &["kOpIna"]);
    assert_has_artha_taddhita("kUpAvatAra", Timid, T::KaY, &[]);
}
#[test]
fn rule_5_2_22() {
    assert_has_artha_taddhita("saptapada", SevenStepFriendship, T::KaY, &["sAptapadIna"]);
    assert_has_artha_taddhita("catuzpada", SevenStepFriendship, T::KaY, &[]);
}
#[test]
fn rule_5_2_23() {
    assert_has_artha_taddhita("hyogodoha", PreviousMilkGhee, T::KaY, &["hEyaNgavIna"]);
    assert_has_artha_taddhita("godoha", PreviousMilkGhee, T::KaY, &[]);
}
#[test]
fn rule_5_2_27() {
    assert_has_artha_taddhita("vi", Separateness, T::nA, &["vinA"]);
    assert_has_artha_taddhita("na", Separateness, T::nAY, &["nAnA"]);
    assert_has_artha_taddhita("vi", Separateness, T::nAY, &[]);
}
#[test]
fn rule_5_2_89() {
    let t=Tester::with_chaandasa();
    t.assert_has_artha_taddhita("paripanTa", VedicOpponent, T::ini, &["paripanTin"]);
    t.assert_has_artha_taddhita("paripari", VedicOpponent, T::ini, &["pariparin"]);
    assert_has_artha_taddhita("paripanTa", VedicOpponent, T::ini, &[]);
}
#[test]
fn rule_5_2_12() {
    assert_has_artha_taddhita("samAMsamA", AnnualConception, T::Ka, &["samAMsamIna"]);
    assert_has_artha_taddhita("samA", AnnualConception, T::Ka, &[]);
}
#[test]
fn rule_5_2_50() {
    let t=Tester::with_chaandasa();
    t.assert_has_artha_taddhita("paYcan", Purana, T::qaw, &["paYcama","paYcaTa"]);
    assert_has_artha_taddhita("paYcan", Purana, T::qaw, &["paYcama"]);
}
#[test]
fn rule_5_2_77() {
    let p=artha_taddhitanta("dvi", Purana, T::tIya);
    assert_has_artha_taddhita(p, TextAcquisitionOrdinal, T::kan, &["dvika","dvitIyaka"]);
    assert_has_artha_taddhita("dvitIya", TextAcquisitionOrdinal, T::kan, &[]);
}
#[test]
fn rule_5_2_84() {
    assert_has_artha_taddhita("Candas", VedicStudy, T::Gan, &["Srotriya"]);
    assert_has_artha_taddhita("veda", VedicStudy, T::Gan, &[]);
}
#[test]
fn rule_5_2_92() {
    assert_has_artha_taddhita("parakzetra", OtherFieldTreatment, T::Gac, &["kzetriya"]);
    assert_has_artha_taddhita("kzetra", OtherFieldTreatment, T::Gac, &[]);
}
#[test]
fn rule_5_2_93() {
    assert_has_artha_taddhita("indra", IndraSenseOrgan, T::Gac, &["indriya"]);
    assert_has_artha_taddhita("agni", IndraSenseOrgan, T::Gac, &[]);
}
#[test]
fn rule_5_2_122() {
    let t=Tester::with_chaandasa();
    t.assert_has_artha_taddhita("meKalA", TadAsyaAstiAsmin, T::vini, &["meKalAvin"]);
    t.assert_has_artha_taddhita("azwrA", TadAsyaAstiAsmin, T::vini, &["azwrAvin"]);
    assert_has_artha_taddhita("meKalA", TadAsyaAstiAsmin, T::vini, &[]);
}
