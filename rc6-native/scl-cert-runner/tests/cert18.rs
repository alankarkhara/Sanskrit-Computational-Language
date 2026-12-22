use test_utils::*;
use vidyut_prakriya::args::{BaseKrt as Krt,KrtArtha::*,Gana::*,Lakara::*};
#[test] fn r_7_2_22(){assert_has_artha_krdanta(&[],&d("kaza~",Bhvadi),DifficultOrDense,Krt::kta,&["kazwa"]);}
#[test] fn r_7_2_22_control(){assert_has_krdanta(&[],&d("kaza~",Bhvadi),Krt::kta,&["kazita"]);}
#[test] fn r_7_2_29(){assert_has_artha_krdanta(&[],&d("hfza~",Divadi),HairHorripilation,Krt::kta,&["hfzwa","hfzita"]);}
#[test] fn r_7_2_30(){assert_has_krdanta(&["apa"],&d("cAyf~^",Bhvadi),Krt::kta,&["apacita","apacAyita"]);}
#[test] fn r_7_2_63(){assert_has_sip(&[],&d("smf\\",Bhvadi),Lit,&["sasmarTa"]);}
#[test] fn r_7_3_61(){assert_has_artha_krdanta(&[],&d("Bu\\ja~",Rudhadi),HandInstrument,Krt::GaY,&["Buja"]);}
#[test] fn r_7_3_62(){assert_has_artha_krdanta(&["pra"],&d("ya\\ja~^",Bhvadi),RitualComponent,Krt::GaY,&["prayAja"]);}
#[test] fn r_7_3_64(){assert_has_krdanta(&["ni"],&d("uca~",Divadi),Krt::ka,&["nyoka"]);}
#[test] fn r_7_4_93(){assert_has_tip(&[],&nic(&d("qupa\\ca~^z",Bhvadi)),Lun,&["apIpacat"]);}

#[test] fn r_7_4_91(){assert_has_lat(&[],&yan_luk(&d("nftI~",Divadi)),&["narnartti","narinartti","narInartti","narnarti","narinarti","narInarti","narnftIti","narinftIti","narInftIti"]);}
#[test] fn r_7_4_92(){assert_has_lat(&[],&yan_luk(&d("qukf\\Y",Tanadi)),&["carIkarIti","carIkarti","carikarIti","carikarti","carkarIti","carkarti"]);}
#[test] fn r_7_3_61_control(){assert_has_krdanta(&[],&d("Bu\\ja~",Rudhadi),Krt::GaY,&["Boga"]);}
#[test] fn r_7_3_62_control(){assert_has_krdanta(&["pra"],&d("ya\\ja~^",Bhvadi),Krt::GaY,&["prayAga"]);}
#[test] fn r_7_3_62_anu(){assert_has_artha_krdanta(&["anu"],&d("ya\\ja~^",Bhvadi),RitualComponent,Krt::GaY,&["anuyAja"]);}
#[test] fn r_7_2_29_other(){assert_has_artha_krdanta(&[],&d("hfzu~",Bhvadi),HairHorripilation,Krt::kta,&["hfzwa","hfzita"]);}
#[test] fn r_7_2_31(){Tester::with_chaandasa().assert_has_krdanta(&[],&d("hvf\\",Bhvadi),Krt::kta,&["hruta"]);}
#[test] fn r_7_2_31_control(){assert_has_krdanta(&[],&d("hvf\\",Bhvadi),Krt::kta,&["hvfta"]);}
