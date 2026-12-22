use test_utils::*;
use vidyut_prakriya::args::{BaseKrt as K, Gana::*, Krdanta, Prayoga, SamasaArtha as A, SamasaType as S, Vibhakti::*, Linga::*, Vacana::*};
use vidyut_prakriya::Vyakarana;
fn v() -> Tester {Tester::with_svara_rules()}
fn ved() -> Tester {Tester::new(Vyakarana::builder().use_svaras(true).is_chandasi(true).build())}
#[test]fn r_6_2_35(){v().assert_has_samasas(&samasa(S::Dvandva,vec![pada("dvi",Pum,Prathama,Eka),pada("daSan",Pum,Prathama,Eka)]),&["dvA/daSan"])}
#[test]fn r_6_2_49(){let k=Krdanta::builder().dhatu(d("qukf\\Y",Tanadi).with_prefixes(&["pra"])).krt(K::kta).prayoga(Prayoga::Karmani).build().unwrap();assert_has_results(v().derive_krdantas(&k),&["pra/kfta"]);}
#[test]fn r_6_2_50(){v().assert_has_krdanta(&["pra"],&d("qukf\\Y",Tanadi),K::tumun,&["pra/kartum"])}
#[test]fn r_6_2_51(){let k=Krdanta::builder().dhatu(d("pA\\",Bhvadi).with_prefixes(&["pari"])).krt(K::tavE).prayoga(Prayoga::Karmani).build().unwrap();assert_has_results(ved().derive_krdantas(&k),&["pa/ripAtavE/"]);}
#[test]fn r_6_2_52(){v().assert_has_krdanta(&["pra"],&d("ancu~",Bhvadi),K::kvin,&["prA/c","prA^c"])}
#[test]fn r_6_2_53(){v().assert_has_krdanta(&["ni"],&d("ancu~",Bhvadi),K::kvin,&["nya^c"])}
#[test]fn r_6_2_55(){v().assert_has_samasas(&karmadharaya("dvisuvarRa","Dana").with_artha(A::MeasureMeaning),&["dvisuvarRa/Dana","dvisuvarRaDana/"])}
#[test]fn r_6_2_61(){v().assert_has_samasas(&tatpurusha("nitya","prahasita",Dvitiya),&["ni/tyaprahasita","nityaprahasita/"])}
#[test]fn r_6_2_110(){v().assert_has_samasas(&bahuvrihi("prakzAlita","pAda",false).with_artha(A::Samjnayam),&["pra/kzAlitapAda","prakzAlita/pAda"])}
#[test]fn r_6_2_199(){ved().assert_has_samasas(&tatpurusha("vAc","pati",Sasthi),&["vAkpa/ti"])}

#[test]fn r_6_2_105(){use vidyut_prakriya::args::{TaddhitaArtha::DistrictDirectionalResidence,Taddhita};v().assert_has_artha_taddhita("sarvapaYcAla",DistrictDirectionalResidence,Taddhita::vuY,&["sarva/pAYcAlaka"]);}
fn exclude(ps:Vec<vidyut_prakriya::Prakriya>,rule:&str){
    assert!(!ps.is_empty(),"negative fixture must derive");
    for p in ps {assert!(!p.history().iter().any(|s|s.rule().code()==rule),"unexpected {rule} in {}",p.text());}
}
#[test]fn r_6_2_49_kartari_excluded(){
    let k=krdanta(&["pra"],&d("qukf\\Y",Tanadi),K::kta);
    exclude(v().derive_krdantas(&k),"6.2.49");
}
#[test]fn r_6_2_49_intervening_prefix_excluded(){
    let k=Krdanta::builder().dhatu(d("hf\\Y",Bhvadi).with_prefixes(&["sam","ud"])).krt(K::kta).prayoga(Prayoga::Karmani).build().unwrap();
    exclude(v().derive_krdantas(&k),"6.2.49");
}
#[test]fn r_6_2_50_trc_excluded(){exclude(v().derive_krdantas(&krdanta(&["pra"],&d("qukf\\Y",Tanadi),K::tfc)),"6.2.50");}
#[test]fn r_6_2_51_classical_excluded(){let k=Krdanta::builder().dhatu(d("pA\\",Bhvadi).with_prefixes(&["pari"])).krt(K::tavE).prayoga(Prayoga::Karmani).build().unwrap();assert!(v().derive_krdantas(&k).is_empty());}
#[test]fn r_6_2_52_iganta_excluded(){exclude(v().derive_krdantas(&krdanta(&["prati"],&d("ancu~",Bhvadi),K::kvin)),"6.2.52");}
#[test]fn r_6_2_55_non_gold_excluded(){
    let w=Vyakarana::builder().use_svaras(true).build();
    exclude(w.derive_samasas(&karmadharaya("prasTa","Dana").with_artha(A::MeasureMeaning)),"6.2.55");
    exclude(w.derive_samasas(&karmadharaya("dvisuvarRa","Dana")),"6.2.55");
}
#[test]fn r_6_2_61_nonhabitual_excluded(){
    let w=Vyakarana::builder().use_svaras(true).build();
    exclude(w.derive_samasas(&tatpurusha("muhUrta","prahasita",Dvitiya)),"6.2.61");
}
#[test]fn r_6_2_105_direction(){use vidyut_prakriya::args::{TaddhitaArtha::DistrictDirectionalResidence,Taddhita};v().assert_has_artha_taddhita("pUrvapaYcAla",DistrictDirectionalResidence,Taddhita::vuY,&["pUrva/pAYcAlaka"]);}
#[test]fn r_6_2_105_non_designated_vrddhi_excluded(){
    use vidyut_prakriya::args::{TaddhitaArtha::TasyaIdam,Taddhita};
    exclude(v().derive_taddhitantas(&artha_taddhitanta("nara",TasyaIdam,Taddhita::aR)),"6.2.105");
}
#[test]fn r_6_2_199_classical_excluded(){
    exclude(Vyakarana::builder().use_svaras(true).build().derive_samasas(&tatpurusha("vAc","pati",Sasthi)),"6.2.199");
}

#[test]fn r_3_4_14_kartari_excluded(){assert!(ved().derive_krdantas(&krdanta(&["pari"],&d("pA\\",Bhvadi),K::tavE)).is_empty());}
