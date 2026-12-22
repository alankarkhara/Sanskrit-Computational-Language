use test_utils::*;
use vidyut_prakriya::args::{Taddhita as T,TaddhitaArtha::*,Linga::*,Gana::*,Lakara::*,SamasaType::*,Vibhakti::*,Vacana::*};
#[test] fn r_7_3_8(){assert_has_artha_taddhita("SvaBastra",TasyaApatyam,T::iY,&["SvABastri"]); }
#[test] fn r_7_3_9(){assert_has_artha_taddhita("Svapada",TasyaIdam,T::aR,&["SvApada","SOvApada"]); }
#[test] fn r_7_3_11(){assert_has_artha_taddhita("pUrvavarzA",SeasonPartResidence,T::Wak,&["pUrvavArzika"]); }
#[test] fn r_7_3_12(){assert_has_artha_taddhita("supaYcAla",DistrictDirectionalResidence,T::vuY,&["supAYcAlaka"]); }
#[test] fn r_7_3_13(){assert_has_artha_taddhita("pUrvapaYcAla",DistrictDirectionalResidence,T::vuY,&["pUrvapAYcAlaka"]); }
#[test] fn r_7_3_14(){assert_has_artha_taddhita("aparapAwaliputra",EasternSettlementResidence,T::vuY,&["aparapAwaliputraka"]); }
#[test] fn r_7_3_16(){assert_has_artha_taddhita("trivarza",NonfutureYearDuration,T::WaY,&["trivArzika"]); }
#[test] fn r_7_3_18(){assert_has_artha_taddhita("prozWapada",TatraJata,T::aR,&["prozWapAda"]); }
#[test] fn r_7_3_24(){assert_has_artha_taddhita("suhmanagara",EasternSettlementResidence,T::aR,&["sOhmanAgara"]); }
#[test] fn r_7_3_25(){assert_has_artha_taddhita("kurujaNgala",TatraBhava,T::aR,&["kOrujaNgala","kOrujANgala"]); }
#[test] fn r_7_3_26(){assert_has_artha_taddhita("arDadroRa",HalfMeasurePurchase,T::WaY,&["arDadrORika","ArDadrORika"]); }
#[test] fn r_7_3_27(){assert_has_artha_taddhita("arDaprasTa",HalfMeasurePurchase,T::WaY,&["arDaprasTika","ArDaprasTika"]); }
#[test] fn r_7_3_28(){assert_has_artha_taddhita("pravAhaRa",TasyaApatyam,T::Qak,&["pravAhaReya","prAvAhaReya"]); }
#[test] fn r_7_3_29(){assert_has_artha_taddhita(artha_taddhitanta("pravAhaRa",TasyaApatyam,T::Qak),TasyaApatyam,T::iY,&["pravAhaReyi","prAvAhaReyi"]); }
#[test] fn r_7_3_30(){assert_has_artha_taddhita("anISvara",TasyaBhava,T::zyaY,&["anESvarya","AnESvarya"]); }
#[test] fn r_7_3_14_b(){assert_has_artha_taddhita("pUrvakanyAkubja",EasternSettlementResidence,T::aR,&["pUrvakAnyAkubja"]); }
#[test] fn r_7_3_23(){let base=samasa(Dvandva,vec![pada("indra",Pum,Prathama,Eka),pada("varuRa",Pum,Prathama,Eka)]);assert_has_artha_taddhita(base,SaAsyaDevata,T::aR,&["EndrAvaruRa"]);}
#[test] fn r_7_3_31(){assert_has_artha_taddhita("ayaTAtaTa",TasyaBhava,T::zyaY,&["AyaTAtaTya","ayATAtaTya"]);}
#[ignore = "unresolved 5.3.71 pronoun infix integration"]
#[test] fn r_7_3_45(){assert_has_sup_1s(&taddhitanta("yad",T::akac),Stri,&["yakA"]);}
#[test] fn r_7_4_56(){assert_has_tip(&[],&san(&d("danBu~",Svadi)),Lat,&["Dipsati","DIpsati","didamBizati"]);}
#[test] fn r_7_4_35(){Tester::with_chaandasa().assert_has_tip(&[],&kyac(vidyut_prakriya::args::Pratipadika::basic("mitra".try_into().unwrap())),Lat,&["mitrayati"]);}
#[test] fn r_7_4_37(){Tester::with_chaandasa().assert_has_tip(&[],&kyac(vidyut_prakriya::args::Pratipadika::basic("aSva".try_into().unwrap())),Lat,&["aSvAyati"]);}
#[test] fn r_7_3_13_negative(){assert_has_artha_taddhita("pUrvamadra",DistrictDirectionalResidence,T::vuY,&[]);}
#[test] fn r_7_3_16_negative(){assert_has_artha_taddhita("trivarza",TasyaIdam,T::aR,&["trEvarza"]);}
#[test] fn r_7_3_115(){assert_has_sup_4s(nyap("dvitIyA"),Stri,&["dvitIyAyE","dvitIyAsyE"]);}
#[test] fn r_7_4_14(){assert_has_samasas(&bahuvrihi("bahu","lakzmI",true),&["bahulakzmIka"]);}
#[ignore = "unresolved ordering with 1.2.48 and samasanta kap"]
#[test] fn r_7_4_15(){assert_has_samasas(&bahuvrihi("bahu",nyap("KawvA"),true),&["bahuKawvAka","bahuKawvaka"]);}
