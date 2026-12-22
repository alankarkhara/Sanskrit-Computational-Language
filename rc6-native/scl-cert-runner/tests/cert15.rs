use test_utils::*;
use vidyut_prakriya::args::{Taddhita as T, TaddhitaArtha::*,SamasaType::*,Linga::*,Vibhakti::*,Vacana::*};
fn td(a:&str,c:vidyut_prakriya::args::TaddhitaArtha,t:T,e:&[&str]){assert_has_artha_taddhita(a,c,t,e);}
#[test] fn r_5_1_28(){assert_has_artha_taddhita(dvigu("tri","go",false),NonNamedPurchase,T::WaY,&["trigava"]);}
#[test] fn r_5_1_32(){assert_has_artha_taddhita(dvigu("dvi","viMSatika",false),NonNamedPurchase,T::Ka,&["dviviMSatikIna"]);}
#[test] fn r_5_1_33(){assert_has_artha_taddhita(dvigu("dvi","KArI",false),NonNamedPurchase,T::Ikan,&["dviKArIka"]);}
#[test] fn r_5_1_34(){assert_has_artha_taddhita(dvigu("tri","paRa",false),NonNamedPurchase,T::yat,&["tripaRya"]);}
#[test] fn r_5_1_35(){assert_has_artha_taddhita(dvigu("catur","SARa",false),NonNamedPurchase,T::yat,&["catuHSARya","catuSSARya"]);}
#[test] fn r_5_1_36(){td("dviSARa",TenaKritam,T::aR,&["dvESARa"]);}
#[test] fn r_5_1_39(){td("go",TasyaNimittamSamyogotpattau,T::yat,&["gavya"]);}
#[test] fn r_5_1_48(){td("arDa",TadAsminVrddhiAyaLabhaSulkaUpada,T::Wan,&["arDika"]);}
#[test] fn r_5_1_56(){td("paYcan",SharePriceWage,T::kan,&["paYcaka"]);}
#[test] fn r_5_1_58(){td("azwan",NumberGroupStudy,T::kan,&["azwaka"]);}
#[test] fn r_5_1_60(){td("paYcan",NumberClass,T::kan,&["paYcaka"]);}
#[test] fn r_5_1_61(){Tester::with_chaandasa().assert_has_artha_taddhita("saptan",NumberClass,T::aY,&["sApta"]);}
#[test] fn r_5_1_82(){assert_has_artha_taddhita(dvigu("dvi","mAsa",false),Vayasi,T::yap,&["dvimAsya"]);}
#[test] fn r_5_1_83(){td("zaRmAsa",Vayasi,T::Rya,&["zARmAsya"]);}
#[test] fn r_5_1_84(){td("zaRmAsa",NonAgeDuration,T::Wan,&["zaRmAsika"]);}
#[test] fn r_5_1_86(){assert_has_artha_taddhita(dvigu("tri","samA",false),TenaNirvrttam,T::Ka,&["trisamIna"]);}
#[test] fn r_5_1_87(){assert_has_artha_taddhita(dvigu("tri","saMvatsara",false),TenaNirvrttam,T::Ka,&["trisaMvatsarIRa"]);}
#[test] fn r_5_1_88(){assert_has_artha_taddhita(dvigu("dvi","varza",false),TenaNirvrttam,T::Ka,&["dvivarzIRa","dvivarza"]);}
#[test] fn r_5_1_89(){assert_has_artha_taddhita(dvigu("dvi","varza",false),SentientYearDuration,T::Ka,&["dvivarza"]);}
#[test] fn r_5_1_90(){assert_has_artha_taddhita(dvigu("zazwi","rAtri",false),SixtyNightGrain,T::kan,&["zazwika"]);}
#[test] fn r_5_1_91(){Tester::with_chaandasa().assert_has_artha_taddhita("idAvatsara",TenaNirvrttam,T::Ca,&["idAvatsarIya"]);}
#[test] fn r_5_1_92(){Tester::with_chaandasa().assert_has_artha_taddhita("parivatsara",TenaNirvrttam,T::Ka,&["parivatsarIRa"]);}
#[test] fn r_5_1_93(){td("mAsa",TimeFeasibility,T::WaY,&["mAsika"]);}
#[test] fn r_5_1_94(){td("mAsa",StudyDuration,T::WaY,&["mAsika"]);}
#[test] fn r_5_1_95(){td("vAjapeya",SacrificeFee,T::WaY,&["vAjapeyika"]);}
#[test] fn r_5_1_96(){td("mAsa",GivenOrDoneAt,T::WaY,&["mAsika"]);}
#[test] fn r_5_1_97(){td("vyuzwa",GivenOrDoneAt,T::aR,&["vEyuzwa"]);}
#[test] fn r_5_1_98(){td("hasta",GivenOrDoneBy,T::yat,&["hastya"]);}
#[test] fn r_5_1_99(){td("karRavezwaka",EnhancementInstrument,T::WaY,&["kArRavezwakika"]);}
#[test] fn r_5_1_100(){td("veza",EnhancementInstrument,T::yat,&["vezya"]);}
#[test] fn r_5_1_101(){td("saMtApa",CapacityFor,T::WaY,&["sAntApika"]);}
#[test] fn r_5_1_102(){td("yoga",CapacityFor,T::yat,&["yogya"]);}
#[test] fn r_5_1_103(){td("karman",BowCapability,T::ukaY,&["kArmuka"]);}
#[test] fn r_5_1_104(){td("samaya",DueTime,T::WaY,&["sAmayika"]);}
#[test] fn r_5_1_105(){td("ftu",DueTime,T::aR,&["Artava"]);}
#[test] fn r_5_1_107(){td("kAla",DueTime,T::yat,&["kAlya"]);}
#[test] fn r_5_1_108(){td("kAla",ProlongedTime,T::WaY,&["kAlika"]);}
#[test] fn r_5_1_109(){td("indramaha",Purpose,T::WaY,&["Endramahika"]);}
#[test] fn r_5_1_110(){td("viSAKA",PurposeChurnOrStaff,T::aR,&["vESAKa"]);}
#[test] fn r_5_1_111(){td("anupravacana",Purpose,T::Ca,&["anupravacanIya"]);}
#[test] fn r_5_1_112(){assert_has_artha_taddhita(tatpurusha("vyAkaraRa","samApana",Sasthi),Purpose,T::Ca,&["vyAkaraRasamApanIya"]);}
#[test] fn r_5_1_113(){td("ekAgAra",SingleHouseThief,T::Wak,&["EkAgArika"]);}
#[test] fn r_5_1_114(){td("samAnakAla",SimultaneousOnsetEnd,T::Wak,&["AkAlika"]);}
#[test] fn r_5_1_118(){Tester::with_chaandasa().assert_has_artha_taddhita("ud",VedicVerbalPrefix,T::vati,&["udvat"]);}
#[test] fn r_5_1_120(){td("pfTu",TasyaBhava,T::tva,&["pfTutva"]);}
#[test] fn r_5_1_125(){td("stena",TasyaBhava,T::yat,&["steya"]);}
#[test] fn r_5_1_126(){td("saKi",TasyaBhava,T::ya,&["saKya"]);}
#[test] fn r_5_1_127(){td("kapi",TasyaBhava,T::Qak,&["kApeya"]);}
#[test] fn r_5_1_128(){td("purohita",TasyaBhava,T::yak,&["pOrohitya"]);}
#[test] fn r_5_1_129(){td("aSva",AbstractSpeciesAge,T::aY,&["ASva"]);}
#[test] fn r_5_1_130(){td("yuvan",TasyaBhava,T::aR,&["yOvana"]);}
#[test] fn r_5_1_131(){td("Suci",TasyaBhava,T::aR,&["SOca"]);}
#[test] fn r_5_1_132(){td("ramaRIya",TasyaBhava,T::vuY,&["rAmaRIyaka"]);}
#[test] fn r_5_1_135(){td("mitrAvaruRa",AbstractPriestOffice,T::Ca,&["mitrAvaruRIya"]);}
#[test] fn r_5_1_136(){td("brahman",AbstractPriestOffice,T::tva,&["brahmatva"]);}
#[test] fn r_5_1_54(){assert_has_artha_taddhita(dvigu("dvi","pAtra",false),SambhavatiAharatiPacati,T::Ka,&["dvipAtrIRa"]);}
#[test] fn r_5_1_55(){assert_has_artha_taddhita(dvigu("dvi","kulija",false),SambhavatiAharatiPacati,T::Ka,&["dvikulijIna"]);}
#[test] fn r_5_1_121(){
    let p=samasa(Tatpurusha,vec![pada_avyaya("naY"),pada("paWu",Pum,Prathama,Eka)]);
    assert_has_artha_taddhita(p.clone(),TasyaBhava,T::aR,&[]);
    assert_has_artha_taddhita(p,TasyaBhava,T::tva,&["apaWutva"]);
}
