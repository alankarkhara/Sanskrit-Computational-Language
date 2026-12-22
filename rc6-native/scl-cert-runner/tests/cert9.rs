// Bounded source-directed matvartha conformance; expected stems, not just trace IDs.
use test_utils::*;
use vidyut_prakriya::args::{Taddhita as T, TaddhitaArtha::*};
#[test]
fn rule_5_2_111() {
    assert_has_artha_taddhita("kARqa", TadAsyaAstiAsmin, T::Iran, &["kARqIra"]);
    assert_has_artha_taddhita("aRqa", TadAsyaAstiAsmin, T::Irac, &["aRqIra"]);
    assert_has_artha_taddhita("aRqa", TadAsyaAstiAsmin, T::Iran, &[]);
}
#[test]
fn rule_5_2_116() {
    assert_has_artha_taddhita("vrIhi", TadAsyaAstiAsmin, T::ini, &["vrIhin"]);
    assert_has_artha_taddhita("vrIhi", TadAsyaAstiAsmin, T::Wan, &["vrIhika"]);
    assert_has_artha_taddhita("mAyA", TadAsyaAstiAsmin, T::ini, &["mAyin"]);
    assert_has_artha_taddhita("mAyA", TadAsyaAstiAsmin, T::Wan, &["mAyika"]);
    assert_has_artha_taddhita("mAlA", TadAsyaAstiAsmin, T::Wan, &[]);
    assert_has_artha_taddhita("mAlA", TadAsyaAstiAsmin, T::matup, &["mAlAvat"]);
}
#[test]
fn rule_5_2_118() {
    assert_has_artha_taddhita("ekaSata", TadAsyaAstiAsmin, T::WaY, &["EkaSatika"]);
    assert_has_artha_taddhita("ekasahasra", TadAsyaAstiAsmin, T::WaY, &["Ekasahasrika"]);
    assert_has_artha_taddhita("goSata", TadAsyaAstiAsmin, T::WaY, &["gOSatika"]);
    assert_has_artha_taddhita("ekaSata", TadAsyaAstiAsmin, T::matup, &[]);
    assert_has_artha_taddhita("ekaviMSati", TadAsyaAstiAsmin, T::WaY, &[]);
}
#[test]
fn rule_5_2_119() {
    assert_has_artha_taddhita("nizkaSata", TadAsyaAstiAsmin, T::WaY, &["nEzkaSatika"]);
    assert_has_artha_taddhita("nizkasahasra", TadAsyaAstiAsmin, T::WaY, &["nEzkasahasrika"]);
    assert_has_artha_taddhita("suvarRanizkaSata", TadAsyaAstiAsmin, T::WaY, &[]);
}
#[test]
fn rule_5_2_127() {
    assert_has_artha_taddhita("arSas", TadAsyaAstiAsmin, T::ac, &["arSasa"]);
    assert_has_artha_taddhita("uras", TadAsyaAstiAsmin, T::ac, &["urasa"]);
    assert_has_artha_taddhita("uras", TadAsyaAstiAsmin, T::matup, &["urasvat"]);
}
#[test]
fn rule_5_2_131() {
    assert_has_artha_taddhita("suKa", TadAsyaAstiAsmin, T::ini, &["suKin"]);
    assert_has_artha_taddhita("duHKa", TadAsyaAstiAsmin, T::ini, &["duHKin"]);
    assert_has_artha_taddhita("suKa", TadAsyaAstiAsmin, T::matup, &[]);
    assert_has_artha_taddhita("suKa", TadAsyaAstiAsmin, T::Wan, &[]);
}
#[test]
fn rule_5_2_136() {
    assert_has_artha_taddhita("utsAha", TadAsyaAstiAsmin, T::ini, &["utsAhin"]);
    assert_has_artha_taddhita("utsAha", TadAsyaAstiAsmin, T::matup, &["utsAhavat"]);
    assert_has_artha_taddhita("utsAha", TadAsyaAstiAsmin, T::Wan, &[]);
}
#[test]
fn rule_5_2_139() {
    assert_has_artha_taddhita("tundi", TadAsyaAstiAsmin, T::Ba, &["tundiBa"]);
    assert_has_artha_taddhita("vali", TadAsyaAstiAsmin, T::Ba, &["valiBa"]);
    assert_has_artha_taddhita("vawi", TadAsyaAstiAsmin, T::Ba, &["vawiBa"]);
    assert_has_artha_taddhita("danta", TadAsyaAstiAsmin, T::Ba, &[]);
}
#[test]
fn rule_5_2_124() {
    assert_has_artha_taddhita("vAc", TadAsyaAstiAsmin, T::gmini, &["vAggmin"]);
    assert_has_artha_taddhita("danta", TadAsyaAstiAsmin, T::gmini, &[]);
}
#[test]
fn rule_5_2_113() {
    assert_has_artha_taddhita("danta", MatvarthaName, T::valac, &["dantAvala"]);
    assert_has_artha_taddhita("SiKA", MatvarthaName, T::valac, &["SiKAvala"]);
    assert_has_artha_taddhita("danta", MatvarthaName, T::ini, &[]);
}
#[test]
fn rule_5_2_128() {
    assert_has_artha_taddhita("kuzWa", MatvarthaDisease, T::ini, &["kuzWin"]);
    assert_has_artha_taddhita("kilAsa", MatvarthaDisease, T::ini, &["kilAsin"]);
    assert_has_artha_taddhita("kuzWa", MatvarthaDisease, T::Wan, &[]);
}
#[test]
fn rule_5_2_129() {
    assert_has_artha_taddhita("vAta", MatvarthaDisease, T::ini, &["vAtakin"]);
    assert_has_artha_taddhita("atisAra", MatvarthaDisease, T::ini, &["atisArakin"]);
    assert_has_artha_taddhita("vAta", TadAsyaAstiAsmin, T::matup, &["vAtavat"]);
}
#[test]
fn rule_5_2_132() {
    assert_has_artha_taddhita("brAhmaRaDarma", TadAsyaAstiAsmin, T::ini, &["brAhmaRaDarmin"]);
    assert_has_artha_taddhita("brAhmaRaSIla", TadAsyaAstiAsmin, T::ini, &["brAhmaRaSIlin"]);
    assert_has_artha_taddhita("brAhmaRavarRa", TadAsyaAstiAsmin, T::Wan, &[]);
}
#[test]
fn rule_5_2_133() {
    assert_has_artha_taddhita("hasta", MatvarthaSpecies, T::ini, &["hastin"]);
    assert_has_artha_taddhita("hasta", MatvarthaSpecies, T::matup, &[]);
    assert_has_artha_taddhita("hasta", TadAsyaAstiAsmin, T::matup, &["hastavat"]);
}
#[test]
fn rule_5_2_134() {
    assert_has_artha_taddhita("varRa", MatvarthaStudent, T::ini, &["varRin"]);
    assert_has_artha_taddhita("varRa", MatvarthaStudent, T::matup, &[]);
}
#[test]
fn rule_5_2_135() {
    assert_has_artha_taddhita("puzkara", MatvarthaPlace, T::ini, &["puzkarin"]);
    assert_has_artha_taddhita("padma", MatvarthaPlace, T::ini, &["padmin"]);
    assert_has_artha_taddhita("padma", MatvarthaPlace, T::Wan, &[]);
}
#[test]
fn rule_5_2_137() {
    assert_has_artha_taddhita("soma", MatvarthaName, T::ini, &["somin"]);
    assert_has_artha_taddhita("homa", MatvarthaName, T::ini, &["homin"]);
    assert_has_artha_taddhita("soma", TadAsyaAstiAsmin, T::matup, &["somavat"]);
}
#[test]
fn rule_5_2_126() {
    assert_has_artha_taddhita("sva", MatvarthaSovereignty, T::Amin, &["svAmin"]);
    assert_has_artha_taddhita("sva", TadAsyaAstiAsmin, T::matup, &["svavat"]);
}
#[test]
fn rule_5_2_125() {
    assert_has_artha_taddhita("vAc", MatvarthaReproachfulSpeech, T::Alac, &["vAcAla"]);
    assert_has_artha_taddhita("vAc", MatvarthaReproachfulSpeech, T::Awac, &["vAcAwa"]);
    assert_has_artha_taddhita("vAc", TadAsyaAstiAsmin, T::Alac, &[]);
}
