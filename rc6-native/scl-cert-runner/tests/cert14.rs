use test_utils::*;
use vidyut_prakriya::args::{Taddhita as T,TaddhitaArtha::*,SamasaArtha::*,SamasaType::*,BaseKrt as K,Gana::*,Linga::*,Vibhakti::*,Vacana::*};
#[test] fn r_5_4_1(){assert_has_artha_taddhita(dvigu("dvi","pAda",false),DistributiveUnits,T::vun,&["dvipadikA"]);}
#[test] fn r_5_4_2(){assert_has_artha_taddhita(dvigu("tri","Sata",false),FineOrGrant,T::vun,&["triSatikA"]);}
#[test] fn r_5_4_8(){let p=create_krdanta("prAc",&["pra"],&d("ancu~",Bhvadi),K::kvin);assert_has_artha_taddhita(p,NonDirectionFeminine,T::Ka,&["prAcIna"]);}
#[test] fn r_5_4_42(){assert_has_artha_taddhita("bahu",QuantityKaraka,T::Sas,&["bahuSas"]);assert_has_artha_taddhita("alpa",QuantityKaraka,T::Sas,&["alpaSas"]);assert_has_artha_taddhita("go",QuantityKaraka,T::Sas,&[]);}
#[test] fn r_5_4_45(){assert_has_artha_taddhita("grAma",SourceExceptLeaveDescend,T::tasi,&["grAmatas"]);}
#[test] fn r_5_4_46(){assert_has_artha_taddhita("vftta",NonAgentConduct,T::tasi,&["vfttatas"]);}
#[test] fn r_5_4_47(){assert_has_artha_taddhita("cAritra",NonAgentLossOrFault,T::tasi,&["cAritratas"]);}
#[test] fn r_5_4_48(){assert_has_artha_taddhita("arjuna",GenitiveAllegiance,T::tasi,&["arjunatas"]);}
#[test] fn r_5_4_53(){assert_has_artha_taddhita("agni",PervasiveTransformation,T::sAti,&["agnisAt"]);}
#[test] fn r_5_4_54(){assert_has_artha_taddhita("rAjan",TransferOfControl,T::sAti,&["rAjasAt"]);}
#[test] fn r_5_4_56(){assert_has_artha_taddhita("deva",AccusativeOrLocativePerson,T::trA,&["devatrA"]);assert_has_artha_taddhita("grAma",AccusativeOrLocativePerson,T::trA,&[]);}
#[test] fn r_5_4_84(){let p=samasa(Bahuvrihi,vec![pada_avyaya("dvis"),pada("tAvat",Pum,Prathama,Eka)]).with_artha(AltarExtent).with_stri(true);assert_has_samasas(&p,&["dvistAvA"]);}
#[test] fn r_5_4_116(){assert_has_samasas(&bahuvrihi("strI","pramARI",true).with_artha(PrincipalOrdinal),&["strIpramARa"]);}
#[test] fn r_5_4_126(){assert_has_samasas(&bahuvrihi("dakziRa","Irma",true).with_artha(HunterWound),&["dakziRerman"]);}
#[test] fn r_5_4_127(){assert_has_samasas(&bahuvrihi("keSa","keSa",true).with_artha(ReciprocalAction),&["keSAkeSi"]);}
#[test] fn r_5_4_128(){assert_has_samasas(&bahuvrihi("dvi","daRqa",true).with_artha(PairedInstrument),&["dvidaRqi"]);}
#[test] fn r_5_4_139(){assert_has_samasas(&bahuvrihi("kumBa","pAda",true).with_artha(NamedFeminineFoot).with_stri(true),&["kumBapadI"]);}
#[test] fn r_5_4_143(){assert_has_samasas(&bahuvrihi("ayas","danta",true).with_artha(Samjnayam).with_stri(true),&["ayodatI"]);}
#[test] fn r_5_4_144(){assert_has_samasas(&bahuvrihi("SyAva","danta",true).with_artha(Samjnayam),&["SyAvadat","SyAvadanta"]);}
#[test] fn r_5_4_145(){assert_has_samasas(&bahuvrihi("SudDa","danta",true).with_artha(Samjnayam),&["SudDadat","SudDadanta"]);}
#[test] fn r_5_4_15(){
    use vidyut_prakriya::args::{Krdanta,KrtArtha};
    let p=Krdanta::builder().dhatu(d("ru",Bhvadi).with_prefixes(&["sam"])).krt(K::inuR).artha(KrtArtha::PervasiveAction).build().unwrap();
    assert_has_artha_taddhita(p,Svarthe,T::aR,&["sAMrAviRa"]);
}
#[test] fn r_5_4_5_block(){
    let p=create_krdanta("kfta",&[],&d("qukf\\Y",Tanadi),K::kta);
    let sm=samasa(Tatpurusha,vec![pada_avyaya("sAmi"),pada(p,Pum,Prathama,Eka)]);
    assert_has_artha_taddhita(sm,AnatyantaGati,T::kan,&[]);
}
