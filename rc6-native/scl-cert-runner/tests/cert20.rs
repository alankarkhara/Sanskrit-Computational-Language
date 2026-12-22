use test_utils::*;
use vidyut_prakriya::args::{BaseKrt as K,Gana::*,Lakara::*};
#[test]fn r_7_4_64(){Tester::with_chaandasa().assert_has_ta(&[],&yan(&d("kfza~",Tudadi)),Lat,&["karIkfzyate"]);}
#[test]fn r_7_3_97(){Tester::with_chaandasa().assert_has_tip(&[],&d("asa~",Adadi),Lan,&["AsIt","AH"]);}
#[test]fn r_7_4_89(){assert_has_krdanta(&[],&d("cara~",Bhvadi),K::ktin,&["cUrti"]);}
#[test]fn r_7_4_89_phala(){assert_has_krdanta(&["pra"],&d("Pala~",Bhvadi),K::ktin,&["praPulti"]);}
#[test]fn r_7_4_64_classical(){assert_has_ta(&[],&yan(&d("kfza~",Tudadi)),Lat,&["carIkfzyate"]);}
#[test]fn r_7_3_97_classical(){assert_has_tip(&[],&d("asa~",Adadi),Lan,&["AsIt"]);}
#[test]fn r_7_2_91(){use vidyut_prakriya::args::Linga::*;assert_has_sup_1d("yuzmad",Pum,&["yuvAm"]);assert_has_sup_3s("asmad",Pum,&["mayA"]);}
#[test]fn r_7_2_18_mind(){assert_has_artha_krdanta(&[],&d("svana~",Bhvadi),vidyut_prakriya::args::KrtArtha::Mind,K::kta,&["svAnta"]);}
#[test]fn r_7_2_18_darkness(){assert_has_artha_krdanta(&[],&d("Dvana~",Bhvadi),vidyut_prakriya::args::KrtArtha::Darkness,K::kta,&["DvAnta"]);}
#[test]fn r_7_2_21(){assert_has_artha_krdanta(&["pari"],&d("vfha~",Bhvadi),vidyut_prakriya::args::KrtArtha::Chief,K::kta,&["parivfQa"]);}
#[test]fn r_7_2_33(){use vidyut_prakriya::args::{KrtArtha,Krdanta};let a=Krdanta::builder().dhatu(d("hvf\\",Bhvadi)).krt(K::kta).artha(KrtArtha::Soma).build().unwrap();assert_has_results(Tester::with_chaandasa().derive_krdantas(&a),&["hvarita"]);}
