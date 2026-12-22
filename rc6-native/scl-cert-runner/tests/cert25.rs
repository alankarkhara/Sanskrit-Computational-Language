use test_utils::*;
use vidyut_prakriya::{Vyakarana,Prakriya};
use vidyut_prakriya::args::{BaseKrt as K,Gana::*,Linga::*,Vibhakti::*,Vacana::*,Lakara::*,Taddhita as D, Pada,Subanta,Pratipadika,Tinanta,Prayoga,Purusha};
fn ved()->Tester{Tester::with_chaandasa()}
fn v()->Vyakarana{Vyakarana::new()}
fn w()->Vyakarana{Vyakarana::builder().is_chandasi(true).build()}
fn exclude(ps:Vec<Prakriya>,rule:&str){assert!(!ps.is_empty());assert!(ps.iter().all(|p|p.history().iter().all(|s|s.rule().code()!=rule)));}
fn han()->Tinanta{Tinanta::builder().dhatu(d("ha\\na~",Adadi)).lakara(Lun).prayoga(Prayoga::Kartari).purusha(Purusha::Uttama).vacana(Eka).skip_at_agama(true).build().unwrap()}
fn feminine(x:&str)->Subanta{Subanta::new(Pratipadika::from(taddhitanta(nyap(x),D::kan)),Stri,Prathama,Eka)}
#[test]fn r_7_1_40(){assert_has_results(w().derive_tinantas(&han()),&["vaDIm","vaDizam"]);}
#[test]fn r_7_1_40_classical_excluded(){exclude(v().derive_tinantas(&han()),"7.1.40");}
#[test]fn r_7_1_43(){assert_has_results(w().derive_vakyas(&[Pada::from_text("yajaDvam"),Pada::from_text("enam")]),&["yajaDvEnam"]);}
#[test]fn r_7_1_43_classical(){assert_has_results(v().derive_vakyas(&[Pada::from_text("yajaDvam"),Pada::from_text("enam")]),&["yajaDvamenam"]);}
#[test]fn r_7_1_43_other_second_word(){exclude(w().derive_vakyas(&[Pada::from_text("yajaDvam"),Pada::from_text("imam")]),"7.1.43");}
#[test]fn r_7_2_34(){ved().assert_has_krdanta(&[],&d("grasu~\\",Bhvadi),K::kta,&["grasita"]);}
#[test]fn r_7_2_34_classical(){assert_has_krdanta(&[],&d("grasu~\\",Bhvadi),K::kta,&["grasta"]);}
#[test]fn r_7_2_34_other_suffix(){exclude(w().derive_krdantas(&krdanta(&[],&d("grasu~\\",Bhvadi),K::tumun)),"7.2.34");}
#[test]fn r_7_3_46(){assert_has_results(v().derive_subantas(&feminine("iByA")),&["iByikA","iByakA"]);}
#[test]fn r_7_3_47(){assert_has_results(v().derive_subantas(&feminine("ajA")),&["ajikA","ajakA"]);}
#[test]fn r_7_3_48_49(){assert_has_results(v().derive_subantas(&feminine("KawvA")),&["KawvikA","KawvakA","KawvAkA"]);}
#[test]fn feminine_short_stem_excluded(){let a=Subanta::new(taddhitanta("iBya",D::kan),Stri,Prathama,Eka);exclude(v().derive_subantas(&a),"7.3.46");}
#[test]fn feminine_other_suffix_excluded(){let a=Subanta::new(taddhitanta(nyap("KawvA"),D::ka),Stri,Prathama,Eka);for r in ["7.3.48","7.3.49"]{exclude(v().derive_subantas(&a),r);}}
#[test]fn r_7_4_15(){assert_has_results(v().derive_samasas(&bahuvrihi("bahu",nyap("KawvA"),true)),&["bahuKawvAka","bahuKawvaka","bahuKawva"]);}
#[test]fn r_7_4_15_mala(){assert_has_results(v().derive_samasas(&bahuvrihi("bahu",nyap("mAlA"),true)),&["bahumAlAka","bahumAlaka","bahumAla"]);}
#[test]fn r_7_4_15_non_nyap(){exclude(v().derive_samasas(&bahuvrihi("bahu","Kawva",true)),"7.4.15");}
#[test]fn r_7_4_36(){ved().assert_has_tip(&[],&kyac(phit("vfza")),Lat,&["vfzaRyati"]);}
#[test]fn r_7_4_36_second(){ved().assert_has_tip(&[],&kyac(phit("rizWa")),Lat,&["rizaRyati"]);}
#[test]fn r_7_4_36_classical(){assert_has_tip(&[],&kyac(phit("vfza")),Lat,&["vfzIyati"]);}
#[test]fn r_7_4_45(){ved().assert_has_krdanta(&["su"],&d("quDA\\Y",Juhotyadi),K::kta,&["suDita"]);}
#[test]fn r_7_4_45_classical(){assert_has_krdanta(&["su"],&d("quDA\\Y",Juhotyadi),K::kta,&["suhita"]);}
#[test]fn r_7_4_45_other_prefix(){exclude(w().derive_krdantas(&krdanta(&["pra"],&d("quDA\\Y",Juhotyadi),K::kta)),"7.4.45");}
#[test]fn r_7_4_74(){ved().assert_has_tip(&[],&d("zUN",Adadi),Lit,&["sasUva"]);}
#[test]fn r_7_4_74_classical(){assert_has_ta(&[],&d("zUN",Adadi),Lit,&["suzuve"]);}
#[test]fn r_7_4_74_other_lakara(){let a=Tinanta::new(d("zUN",Adadi),Prayoga::Kartari,Lat,Purusha::Prathama,Eka);exclude(w().derive_tinantas(&a),"7.4.74");}
