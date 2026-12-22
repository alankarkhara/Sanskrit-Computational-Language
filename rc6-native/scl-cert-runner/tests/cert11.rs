use test_utils::*;
use vidyut_prakriya::args::{Taddhita as T, TaddhitaArtha::*};
#[test]
fn rule_5_3_1_2() {
    assert!(T::tasil.is_vibhakti());
    assert!(T::tral.is_vibhakti());
    assert!(!T::astAti.is_vibhakti());
    assert_has_taddhita("kim", T::tasil, &["kutas"]);
    assert_has_taddhita("bahu", T::tral, &["bahutra"]);
    assert_has_taddhita("dvi", T::tasil, &[]);
    assert_has_taddhita("vfkza", T::tral, &[]);
}
#[test]
fn rule_5_3_8() {
    assert_has_artha_taddhita("kim", AblativeOrigin, T::tasil, &["kutas"]);
    assert_has_artha_taddhita("tad", AblativeOrigin, T::tasil, &["tatas"]);
    assert_has_artha_taddhita("dvi", AblativeOrigin, T::tasil, &[]);
}
#[test]
fn rule_5_3_14() {
    assert_has_artha_taddhita("tad", HonorificReference, T::tasil, &["tatas"]);
    assert_has_artha_taddhita("tad", HonorificReference, T::tral, &["tatra"]);
    assert_has_artha_taddhita("kim", HonorificReference, T::tral, &[]);
}
#[test]
fn rule_5_3_17() {
    assert_has_taddhita("idam", T::DunA, &["aDunA"]);
    assert_has_taddhita("tad", T::DunA, &[]);
}
#[test]
fn rule_5_3_20() {
    let t=Tester::with_chaandasa();
    t.assert_has_taddhita("idam", T::dA, &["idA"]);
    t.assert_has_taddhita("tad", T::rhil, &["tarhi"]);
    assert_has_taddhita("idam", T::dA, &[]);
}
#[test]
fn rule_5_3_21() {
    assert_has_artha_taddhita("kim", NonTodayTime, T::rhil, &["karhi"]);
    assert_has_artha_taddhita("yad", NonTodayTime, T::rhil, &["yarhi"]);
    assert_has_artha_taddhita("yad", NonTodayTime, T::dA, &["yadA"]);
    assert_has_artha_taddhita("tad", NonTodayTime, T::rhil, &["tarhi"]);
}
#[test]
fn rule_5_3_22() {
    assert_has_artha_taddhita("idam", DayReference, T::dya, &["adya"]);
    assert_has_artha_taddhita("samAna", DayReference, T::dyas, &["sadyas"]);
    assert_has_artha_taddhita("pUrva", DayReference, T::edyus, &["pUrvedyus"]);
    assert_has_artha_taddhita("anya", DayReference, T::edyus, &["anyedyus"]);
    assert_has_artha_taddhita("para", DayReference, T::edyavi, &["paredyavi"]);
}
#[test]
fn rule_5_3_26() {
    let t=Tester::with_chaandasa();
    t.assert_has_artha_taddhita("kim", VedicCause, T::TAl, &["kaTA"]);
    assert_has_artha_taddhita("kim", VedicCause, T::TAl, &[]);
}
#[test]
fn rule_5_3_31() {
    assert_has_artha_taddhita("UrDva", DirectionalReference, T::ril, &["upari"]);
    assert_has_artha_taddhita("UrDva", DirectionalReference, T::rizwAtil, &["uparizwAt"]);
    assert_has_artha_taddhita("dakziRa", DirectionalReference, T::ril, &[]);
}
#[test]
fn rule_5_3_32() {
    assert_has_artha_taddhita("apara", DirectionalReference, T::Ati, &["paScAt"]);
}
#[test]
fn rule_5_3_33() {
    let t=Tester::with_chaandasa();
    t.assert_has_artha_taddhita("apara", DirectionalReference, T::a, &["paSca"]);
    t.assert_has_artha_taddhita("apara", DirectionalReference, T::A, &["paScA"]);
    assert_has_artha_taddhita("apara", DirectionalReference, T::A, &[]);
}
#[test]
fn rule_5_3_34() {
    assert_has_artha_taddhita("uttara", DirectionalReference, T::Ati, &["uttarAt"]);
    assert_has_artha_taddhita("aDara", DirectionalReference, T::Ati, &["aDarAt"]);
    assert_has_artha_taddhita("dakziRa", DirectionalReference, T::Ati, &["dakziRAt"]);
}
#[test]
fn rule_5_3_35() {
    assert_has_artha_taddhita("uttara", DirectionNearNonAblative, T::enap, &["uttareRa"]);
    assert_has_artha_taddhita("aDara", DirectionNearNonAblative, T::enap, &["aDareRa"]);
    assert_has_artha_taddhita("dakziRa", DirectionNearNonAblative, T::enap, &["dakziRena"]);
    assert_has_artha_taddhita("uttara", DirectionFarNonAblative, T::enap, &[]);
}
#[test]
fn rule_5_3_36() {
    assert_has_artha_taddhita("dakziRa", DirectionNonAblative, T::Ac, &["dakziRA"]);
    assert_has_artha_taddhita("uttara", DirectionNonAblative, T::Ac, &[]);
}
#[test]
fn rule_5_3_37() {
    assert_has_artha_taddhita("dakziRa", DirectionFarNonAblative, T::Ahi, &["dakziRAhi"]);
    assert_has_artha_taddhita("dakziRa", DirectionFarNonAblative, T::Ac, &["dakziRA"]);
    assert_has_artha_taddhita("dakziRa", DirectionNearNonAblative, T::Ahi, &[]);
}
#[test]
fn rule_5_3_38() {
    assert_has_artha_taddhita("uttara", DirectionFarNonAblative, T::Ahi, &["uttarAhi"]);
    assert_has_artha_taddhita("uttara", DirectionFarNonAblative, T::Ac, &["uttarA"]);
}
#[test]
fn rule_5_3_39() {
    assert_has_artha_taddhita("pUrva", DirectionalReference, T::asi, &["puras"]);
    assert_has_artha_taddhita("aDara", DirectionalReference, T::asi, &["aDas"]);
    assert_has_artha_taddhita("avara", DirectionalReference, T::asi, &["avas"]);
}
#[test]
fn rule_5_3_40() {
    assert_has_artha_taddhita("pUrva", DirectionalReference, T::astAti, &["purastAt"]);
    assert_has_artha_taddhita("aDara", DirectionalReference, T::astAti, &["aDastAt"]);
}
#[test]
fn rule_5_3_41() {
    assert_has_artha_taddhita("avara", DirectionalReference, T::astAti, &["avastAt","avarastAt"]);
}
#[test]
fn rule_5_3_43() {
    assert_has_artha_taddhita("paYcan", NumberRedistribution, T::DA, &["paYcaDA"]);
    assert_has_artha_taddhita("azwan", NumberRedistribution, T::DA, &["azwaDA"]);
    assert_has_artha_taddhita("go", NumberRedistribution, T::DA, &[]);
}
#[test]
fn rule_5_3_48() {
    let p=artha_taddhitanta("dvi", Purana, T::tIya);
    assert_has_artha_taddhita(p, OrdinalFraction, T::an, &["dvitIya"]);
    assert_has_artha_taddhita("dvitIya", OrdinalFraction, T::an, &[]);
}
#[test]
fn rule_5_3_49() {
    let p=artha_taddhitanta("paYcan", Purana, T::qaw);
    assert_has_artha_taddhita(p, OrdinalFraction, T::an, &["paYcama"]);
    let p=artha_taddhitanta("paYcan", Purana, T::qaw);
    Tester::with_chaandasa().assert_has_artha_taddhita(p, OrdinalFraction, T::an, &[]);
}
#[test]
fn rule_5_3_50() {
    let p=artha_taddhitanta("azwan", Purana, T::qaw);
    assert_has_artha_taddhita(p.clone(), OrdinalFraction, T::Ya, &["Azwama"]);
    assert_has_artha_taddhita(p, OrdinalFraction, T::an, &["azwama"]);
}
#[test]
fn rule_5_3_51() {
    let p=artha_taddhitanta("zaz", Purana, T::qaw);
    assert_has_artha_taddhita(p, MeasureFraction, T::kan, &["zazWaka"]);
    let p=artha_taddhitanta("azwan", Purana, T::qaw);
    assert_has_artha_taddhita(p, AnimalPartFraction, T::an, &["azwama"]);
}
#[test]
fn rule_5_3_58() {
    assert_has_artha_taddhita("pawu", QualityDegree, T::Iyasun, &["pawIyas"]);
    assert_has_artha_taddhita("laGu", QualityDegree, T::izWan, &["laGizWa"]);
    assert_has_artha_taddhita("pAcaka", QualityDegree, T::Iyasun, &[]);
    assert_has_artha_taddhita("pAcaka", QualityDegree, T::tarap, &["pAcakatara"]);
}
#[test]
fn rule_5_3_65() {
    let p=artha_taddhitanta("sraj", TadAsyaAstiAsmin, T::vini);
    assert_has_artha_taddhita(p, QualityDegree, T::izWan, &["srajizWa"]);
    let p=artha_taddhitanta("tvac", TadAsyaAstiAsmin, T::matup);
    assert_has_artha_taddhita(p, QualityDegree, T::Iyasun, &["tvacIyas"]);
}
#[test]
fn rule_5_3_77() {
    assert_has_artha_taddhita("DAna", ConciliatoryAffection, T::ka, &["DAnaka"]);
    assert_has_artha_taddhita("tila", ConciliatoryAffection, T::ka, &["tilaka"]);
}
#[test]
fn rule_5_3_78_83() {
    assert_has_artha_taddhita("devadatta", AffectionatePersonName, T::Wac, &["devika"]);
    assert_has_artha_taddhita("yajYadatta", AffectionatePersonName, T::Wac, &["yajYika"]);
    assert_has_artha_taddhita("devadatta", AffectionatePersonName, T::ka, &["devadattaka"]);
    assert_has_artha_taddhita("datta", AffectionatePersonName, T::Wac, &[]);
}
#[test]
fn rule_5_3_79() {
    assert_has_artha_taddhita("devadatta", AffectionatePersonName, T::Gan, &["deviya"]);
    assert_has_artha_taddhita("devadatta", AffectionatePersonName, T::ilac, &["devila"]);
    assert_has_artha_taddhita("yajYadatta", AffectionatePersonName, T::ilac, &["yajYila"]);
}
#[test]
fn rule_5_3_80() {
    assert_has_artha_taddhita("upendradatta", AffectionatePersonName, T::aqac, &["upaqa"]);
    assert_has_artha_taddhita("upendradatta", AffectionatePersonName, T::vuc, &["upaka"]);
    assert_has_artha_taddhita("devadatta", AffectionatePersonName, T::vuc, &[]);
}
#[test]
fn rule_5_3_81() {
    assert_has_artha_taddhita("vyAGra", AffectionateSpeciesName, T::kan, &["vyAGraka"]);
    assert_has_artha_taddhita("siMha", AffectionateSpeciesName, T::kan, &["siMhaka"]);
    assert_has_artha_taddhita("deva", AffectionateSpeciesName, T::kan, &[]);
}
#[test]
fn rule_5_3_82() {
    assert_has_artha_taddhita("vyAGrAjina", AffectionatePersonName, T::kan, &["vyAGraka"]);
    assert_has_artha_taddhita("siMhAjina", AffectionatePersonName, T::kan, &["siMhaka"]);
    assert_has_artha_taddhita("ajina", AffectionatePersonName, T::kan, &[]);
}
#[test]
fn rule_5_3_84() {
    assert_has_artha_taddhita("Sevaladatta", AffectionatePersonName, T::Wac, &["Sevalika"]);
    assert_has_artha_taddhita("varuRadatta", AffectionatePersonName, T::ilac, &["varuRila"]);
}
#[test]
fn rule_5_3_97() {
    assert_has_artha_taddhita("aSva", NamedResemblance, T::kan, &["aSvaka"]);
    assert_has_artha_taddhita("uzwra", NamedResemblance, T::kan, &["uzwraka"]);
}
#[test]
fn rule_5_3_98() {
    assert_has_artha_taddhita("caYcA", HumanResemblanceName, T::kan, &["caYcA"]);
    assert_has_artha_taddhita("dAsI", HumanResemblanceName, T::kan, &["dAsI"]);
    assert_has_artha_taddhita("aSva", HumanResemblanceName, T::kan, &[]);
}
#[test]
fn rule_5_3_99() {
    assert_has_artha_taddhita("vAsudeva", LivelihoodNonSaleImage, T::kan, &["vAsudeva"]);
    assert_has_artha_taddhita("Siva", LivelihoodNonSaleImage, T::kan, &["Siva"]);
    assert_has_artha_taddhita("Siva", IvePratikrtau, T::kan, &["Sivaka"]);
}
#[test]
fn rule_5_3_100() {
    assert_has_artha_taddhita("devapaTa", NamedImage, T::kan, &["devapaTa"]);
    assert_has_artha_taddhita("arjuna", NamedImage, T::kan, &["arjuna"]);
    assert_has_artha_taddhita("garuqa", NamedImage, T::kan, &["garuqa"]);
}
#[test]
fn rule_5_3_104() {
    assert_has_artha_taddhita("dru", WorthyPerson, T::yat, &["dravya"]);
    assert_has_artha_taddhita("go", WorthyPerson, T::yat, &[]);
}
#[test]
fn rule_5_3_112() {
    assert_has_artha_taddhita("lohaDvaja", NonLeaderAssociation, T::Yya, &["lOhaDvajya"]);
    assert_has_artha_taddhita("cAtaka", NonLeaderAssociation, T::Yya, &["cAtakya"]);
    assert_has_artha_taddhita("devadatta", NonLeaderAssociation, T::Yya, &[]);
}
#[test]
fn rule_5_3_113() {
    assert_has_artha_taddhita("kapotapAka", NonFeminineVratyaGroup, T::Yya, &["kApotapAkya"]);
    assert_has_artha_taddhita("vrIhimat", NonFeminineVratyaGroup, T::Yya, &["vrEhimatya"]);
}
