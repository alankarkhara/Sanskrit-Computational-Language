use test_utils::*;
use vidyut_prakriya::args::{Samasa,SamasaType::*,SamasaArtha::*,Linga::*,Vibhakti::*,Vacana::*};
fn av(a:&str,b:&str,linga:vidyut_prakriya::args::Linga)->Samasa {
    samasa(Avyayibhava,vec![pada_avyaya(a),pada(b,linga,Prathama,Eka)])
}
fn tp(a:&str,b:&str)->Samasa { tatpurusha(a,b,Sasthi) }
fn bv(a:&str,b:&str)->Samasa { bahuvrihi(a,b,true) }
fn sam(a:&str,b:&str,typ:vidyut_prakriya::args::SamasaType)->Samasa {
    samasa(typ,vec![pada(a,Pum,Prathama,Eka),pada(b,Pum,Prathama,Eka)])
}
#[test] fn r_5_4_68(){assert_has_samasas(&av("upa","rAjan",Pum),&["uparAjam"]); }
#[test] fn r_5_4_69(){assert_has_sup_1s(&tp("su","rAjan").with_artha(Praise),Pum,&["surAjA"]);}
#[test] fn r_5_4_70(){assert_has_sup_1s(&tp("kim","rAjan").with_artha(Derision),Pum,&["kiMrAjA"]);}
#[test] fn r_5_4_71(){let p=samasa(Tatpurusha,vec![pada_avyaya("naY"),pada("rAjan",Pum,Prathama,Eka)]); assert_has_sup_1s(&p,Pum,&["arAjA"]);}
#[test] fn r_5_4_72(){let p=samasa(Tatpurusha,vec![pada_avyaya("naY"),pada("paTin",Pum,Prathama,Eka)]); assert_has_samasas(&p,&["apaTa","apaTin"]);}
#[test] fn r_5_4_73(){let p=bv("upa","daSan").with_artha(ApproximateNumber);assert_has_samasas(&p,&["upadaSa"]);}
#[test] fn r_5_4_74(){assert_has_samasas(&tp("jala","paTin").with_artha(NonAxle),&["jalapaTa"]);}
#[test] fn r_5_4_82(){assert_has_samasas(&av("prati","uras",Napumsaka),&["pratyurasam"]);}
#[test] fn r_5_4_83(){assert_has_samasas(&av("anu","go",Pum).with_artha(LongitudinalExtent),&["anugavam"]);}
#[test] fn r_5_4_85(){assert_has_samasas(&tp("pra","aDvan").with_artha(PrefixedPath),&["prADva"]);}
#[test] fn r_5_4_86(){assert_has_samasas(&dvigu("dvi","aNguli",false),&["dvyaNgula"]);}
#[test] fn r_5_4_87(){assert_has_samasas(&tp("sarva","rAtri"),&["sarvarAtra"]);}
#[test] fn r_5_4_88(){assert_has_samasas(&tp("dvi","ahan"),&["dvyahna"]);}
#[test] fn r_5_4_89(){assert_has_samasas(&dvigu("dvi","ahan",true),&["dvyaha"]);}
#[test] fn r_5_4_90(){assert_has_samasas(&tp("puRya","ahan"),&["puRyAha"]);}
#[test] fn r_5_4_93(){assert_has_samasas(&tp("aSva","uras").with_artha(PrincipalMember),&["aSvorasa"]);}
#[test] fn r_5_4_94(){assert_has_samasas(&tp("lohita","ayas").with_artha(Samjnayam),&["lohitAyasa"]);}
#[test] fn r_5_4_97(){assert_has_samasas(&tp("Akarza","Svan").with_artha(InanimateComparison),&["AkarzaSva"]);}
#[test] fn r_5_4_99(){assert_has_samasas(&dvigu("dvi","nO",true),&["dvinAva"]);}
#[test] fn r_5_4_101(){assert_has_samasas(&tp("arDa","KArI").with_artha(EasternUsage),&["arDaKAra","arDaKArI"]);}
#[test] fn r_5_4_102(){assert_has_samasas(&dvigu("dvi","aYjali",true).with_artha(EasternUsage),&["dvyaYjala"]);}
#[test] fn r_5_4_103(){let p=samasa(Tatpurusha,vec![pada("hastin",Pum,Sasthi,Eka),pada("carman",Napumsaka,Prathama,Eka)]);Tester::with_chaandasa().assert_has_samasas(&p,&["hasticarman","hasticarma"]);}
#[test] fn r_5_4_104(){assert_has_samasas(&tp("avanti","brahman").with_artha(RegionalBrahmin),&["avantibrahma"]);}
#[test] fn r_5_4_105(){assert_has_samasas(&tp("ku","brahman"),&["kubrahma","kubrahman"]);}
#[test] fn r_5_4_107(){assert_has_samasas(&av("upa","Sarad",Stri),&["upaSaradam"]);}
#[test] fn r_5_4_109(){assert_has_samasas(&av("prati","carman",Napumsaka),&["praticarma","praticarmam"]);}
#[test] fn r_5_4_110(){assert_has_samasas(&av("upa","nadI",Stri),&["upanadam","upanadi"]);}
#[test] fn r_5_4_114(){assert_has_samasas(&bv("dvi","aNguli").with_artha(WoodenImplement),&["dvyaNgula"]);}
#[test] fn r_5_4_118(){assert_has_samasas(&bv("go","nAsikA").with_artha(Samjnayam),&["gonasa"]);}
#[test] fn r_5_4_119(){assert_has_samasas(&bv("ud","nAsikA"),&["unnasa"]);}
#[test] fn r_5_4_120(){assert_has_samasas(&bv("catur","aSri"),&["caturaSra"]);}
#[test] fn r_5_4_123(){Tester::with_chaandasa().assert_has_samasas(&bv("bahu","prajA"),&["bahuprajAs"]);}
#[test] fn r_5_4_131(){assert_has_samasas(&bv("kuRqa","UDas").with_stri(true),&["kuRqoDnI"]);}
#[test] fn r_5_4_133(){assert_has_samasas(&bv("Sata","Danus").with_artha(Samjnayam),&["SataDanus","SataDanvan"]);}
#[test] fn r_5_4_136(){assert_has_samasas(&bv("sUpa","ganDa").with_artha(SmallQuantity),&["sUpaganDi"]);}
#[test] fn r_5_4_137(){assert_has_samasas(&bv("padma","ganDa").with_artha(Resemblance),&["padmaganDi"]);}
#[test] fn r_5_4_138(){assert_has_samasas(&bv("vyAGra","pAda").with_artha(Resemblance),&["vyAGrapAd"]);}
#[test] fn r_5_4_141(){assert_has_samasas(&bv("dvi","danta").with_artha(AgeByTeeth),&["dvidat"]);}
#[test] fn r_5_4_142(){Tester::with_chaandasa().assert_has_samasas(&bv("patra","danta"),&["patradat"]);}
#[test] fn r_5_4_146(){assert_has_samasas(&bv("pUrRa","kakuda").with_artha(LifeStage),&["pUrRakakud"]);}
#[test] fn r_5_4_147(){assert_has_samasas(&bv("tri","kakuda").with_artha(NamedMountain),&["trikakud"]);}
#[test] fn r_5_4_157(){assert_has_sup_1s(&bv("su","BrAtf").with_artha(Praise),Pum,&["suBrAtA"]);}
#[test] fn r_5_4_158(){Tester::with_chaandasa().assert_has_samasas(&bv("hata","mAtf"),&["hatamAtf"]);}
#[test] fn r_5_4_159(){assert_has_samasas(&bv("bahu","nAqI").with_artha(BodyPart),&["bahunAqI"]);}
#[test] fn r_5_4_160(){assert_has_samasas(&bv("nis","pravARI").with_artha(CompletedWeaving),&["nizpravARI"]);}
