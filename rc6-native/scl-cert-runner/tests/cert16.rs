use test_utils::*;
use vidyut_prakriya::args::{Taddhita as T,TaddhitaArtha::*,BaseKrt as K,Gana::*,Linga::*,Vibhakti::*,Vacana::*,KrtArtha};
#[test] fn r_5_1_29(){assert_has_artha_taddhita(dvigu("tri","sahasra",false),NonNamedPurchase,T::aR,&["trisahasra","trisAhasra"]); }
#[test] fn r_5_1_30(){assert_has_artha_taddhita(dvigu("dvi","nizka",false),NonNamedPurchase,T::WaY,&["dvinizka","dvinEzkika"]); }
#[test] fn r_5_1_31(){assert_has_artha_taddhita(dvigu("dvi","bista",false),NonNamedPurchase,T::WaY,&["dvibista","dvibEstika"]); }
#[test] fn r_5_1_59(){assert_has_artha_taddhita("paYcan",ConventionalNumeral,T::ti,&["paNkti"]); }
#[test] fn r_5_1_62(){assert_has_artha_taddhita("triMSat",NamedBrahmanaMeasure,T::qaR,&["trEMSa"]); }
#[test] fn r_3_2_5a(){assert_has_upapada_krdanta("tunda",&["pari"],&d("mfjU~",Adadi),K::ka,&["tundaparimfja"]); }
#[test] fn r_3_2_5b(){assert_has_upapada_krdanta("Soka",&["apa"],&d("Ru\\da~^",Tudadi),K::ka,&["SokApanuda"]); }
#[test] fn r_3_2_15(){assert_has_results(Tester::default().derive_krdantas(&upapada_krdanta_with_vibhakti("Ka",Saptami,&[],&d("SIN",Adadi),K::ac)),&["KaSaya"]); }
#[test] fn r_3_2_50(){assert_has_upapada_krdanta("kleSa",&["apa"],&d("ha\\na~",Adadi),K::qa,&["kleSApaha"]); }
#[test] fn r_3_2_61(){assert_has_upapada_krdanta("Suci",&[],&d("za\\dx~",Bhvadi),K::kvip,&["Sucizad"]); }
#[test] fn r_3_2_131(){assert_has_artha_krdanta(&[],&d("dvi\\za~^",Adadi),KrtArtha::EnemyAgent,K::Satf,&["dvizat"]); }
#[test] fn r_3_2_132(){assert_has_artha_krdanta(&[],&d("zu\\Y",Svadi),KrtArtha::SacrificialPrincipal,K::Satf,&["sunvat"]); }
#[test] fn r_3_2_133(){assert_has_artha_krdanta(&[],&d("arha~",Bhvadi),KrtArtha::PraiseDeserving,K::Satf,&["arhat"]); }
#[test] fn r_3_2_186(){assert_has_artha_krdanta(&[],&d("pUY",Kryadi),KrtArtha::Karta,K::itra,&["pavitra"]); }
#[test] fn r_3_3_78(){assert_has_artha_krdanta(&["antar"],&d("ha\\na~",Adadi),KrtArtha::Desha,K::ap,&["antarGana"]); }
#[test] fn r_7_1_74(){assert_has_bhashita_pumska_subantas("Suci",Napumsaka,Caturthi,Eka,true,&["Sucaye","Sucine"]); }
#[ignore = "unresolved inherited samprasarana interaction"]
#[test] fn r_8_2_47(){assert_has_krdanta(&[],&d("SyE\\N",Bhvadi),K::kta,&["SIna","SIta"]); }
#[test] fn r_8_3_39(){assert_has_taddhita("sarpis",T::pASap,&["sarpizpASa"]); }
#[test] fn r_5_1_29_karshapana(){assert_has_artha_taddhita(dvigu("dvi","kArzApaRa",false),NonNamedPurchase,T::WaY,&["dvikArzApaRa","dvikArzApaRika"]); }
#[test] fn r_5_1_62_second(){assert_has_artha_taddhita("catvAriMSat",NamedBrahmanaMeasure,T::qaR,&["cAtvAriMSa"]); }
#[test] fn r_5_1_62_outside(){assert_has_artha_taddhita("viMSati",NamedBrahmanaMeasure,T::qaR,&[]);}
#[test] fn r_5_1_59_outside(){assert_has_artha_taddhita("go",ConventionalNumeral,T::ti,&[]);}
#[test] fn r_3_2_131_outside(){assert_has_artha_krdanta(&[],&d("arha~",Bhvadi),KrtArtha::EnemyAgent,K::Satf,&[]);}
