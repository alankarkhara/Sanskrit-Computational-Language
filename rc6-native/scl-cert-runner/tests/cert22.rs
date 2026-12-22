use test_utils::*;
use vidyut_prakriya::args::{SamasaArtha as A,SamasaType as S,Vibhakti::*,Linga::*,Vacana::*};
fn tp(x:&str,y:&str,a:A,e:&[&str]) {Tester::with_svara_rules().assert_has_samasas(&tatpurusha(x,y,Sasthi).with_artha(a),e);}
fn ka(x:&str,y:&str,a:Option<A>,e:&[&str]) {let mut s=karmadharaya(x,y);if let Some(a)=a{s=s.with_artha(a)}Tester::with_svara_rules().assert_has_samasas(&s,e);}
fn tv(x:&str,y:&str,v:vidyut_prakriya::args::Vibhakti,a:Option<A>,e:&[&str]) {let mut s=tatpurusha(x,y,v);if let Some(a)=a{s=s.with_artha(a)}Tester::with_svara_rules().assert_has_samasas(&s,e);}
#[test]fn r_6_2_1(){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi("snAtaka","putra",false),&["snA/takaputra","snA/takaputraka"])}
#[test]fn r_6_2_2(){ka("tulya","Sveta",None,&["tu/lyaSveta"])}
#[test]fn r_6_2_3(){ka("lohita","kalmAza",None,&["lo/hitakalmAza"])}
#[test]fn r_6_2_4(){tp("go","lavaRa",A::MeasureMeaning,&["go/lavaRa"])}
#[test]fn r_6_2_5(){tp("vidyA","dAyAda",A::InheritanceShare,&["vidyA/dAyAda"])}
#[test]fn r_6_2_6(){ka("gamana","cira",Some(A::Obstruction),&["ga/manacira"])}
#[test]fn r_6_2_7(){ka("mUtra","pada",Some(A::Pretext),&["mU/trapada"])}
#[test]fn r_6_2_8(){ka("kuwI","nivAta",Some(A::WindShelter),&["kuwI/nivAta"])}
#[test]fn r_6_2_9(){ka("rajju","SArada",Some(A::FreshNonSeasonal),&["ra/jjuSArada"])}
#[test]fn r_6_2_10(){tp("dOvArika","kazAya",A::ClassName,&["dOvArika/kazAya"])}
#[test]fn r_6_2_11(){tp("pitf","sadfSa",A::Resemblance,&["pitf/sadfSa"])}
#[test]fn r_6_2_13(){tp("go","vARija",A::TradeDestinationOrGoods,&["go/vARija"])}
#[test]fn r_6_2_15(){ka("gamana","suKa",Some(A::FutureBenefit),&["ga/manasuKa"])}
#[test]fn r_6_2_16(){tp("brAhmaRa","suKa",A::IntenseAffection,&["brAhmaRa/suKa"])}
#[test]fn r_6_2_17(){tp("go","svAmin",A::OwnedProperty,&["go/svAmin"])}
#[test]fn r_6_2_18(){tp("gfha","pati",A::Sovereignty,&["gfha/pati"])}
#[test]fn r_6_2_19(){tp("BU","pati",A::Sovereignty,&["BUpati/"])}
#[test]fn r_6_2_20(){tp("Buvana","pati",A::Sovereignty,&["Bu/vanapati","Buvanapati/"])}
#[test]fn r_6_2_23(){tp("madra","saviDa",A::Proximity,&["madra/saviDa"])}
#[test]fn r_6_2_24(){tp("vispazwa","kawuka",A::QualityIntensification,&["vi/spazwakawuka"])}
#[test]fn r_6_2_25(){ka("gamana","SrezWa",Some(A::ActionMeaning),&["ga/manaSrezWa"])}
#[test]fn r_6_2_26(){ka("kumAra","SramaRA",None,&["kumAra/SramaRA"])}
#[test]fn r_6_2_29(){Tester::with_svara_rules().assert_has_samasas(&dvigu("paYcan","kapAla",false),&["pa/YcakapAla"])}
#[test]fn r_6_2_30(){Tester::with_svara_rules().assert_has_samasas(&dvigu("bahu","kapAla",false),&["bahu/kapAla","bahukapAla/"])}
#[test]fn r_6_2_31(){Tester::with_svara_rules().assert_has_samasas(&dvigu("paYcan","dizwi",false),&["pa/Ycadizwi","paYcadizwi/"])}
#[test]fn r_6_2_32(){tv("cakra","banDa",Saptami,Some(A::NonTemporalLocation),&["cakra/banDa"])}
#[test]fn r_6_2_33(){let s=samasa(S::Avyayibhava,vec![pada_avyaya("pari"),pada("trigarta",Pum,Prathama,Eka)]).with_artha(A::ExcludedRegion);Tester::with_svara_rules().assert_has_samasas(&s,&["pa/ritrigartam"])}
#[test]fn r_6_2_38(){ka("mahat","BAra",None,&["mahA/BAra"])}
#[test]fn r_6_2_39(){ka("kzullaka","vESvadeva",None,&["kzullaka/vESvadeva"])}
#[test]fn r_6_2_40(){tv("uzwra","sAdi",Sasthi,None,&["u/zwrasAdi"])}
#[test]fn r_6_2_41(){tv("go","sAraTi",Sasthi,None,&["go/sAraTi"])}
#[test]fn r_6_2_44(){tv("devatA","arTa",Caturthi,None,&["deva/tArTa"])}
#[test]fn r_6_2_45(){tv("aSva","hita",Caturthi,None,&["a/Svahita"])}
#[test]fn r_6_2_46(){ka("SreRi","kfta",None,&["Sre/Rikfta"])}
#[test]fn r_6_2_54(){tv("Izat","kaqAra",Sasthi,None,&["Iza/tkaqAra","IzatkaqAra/"])}
#[test]fn r_6_2_56(){ka("praTama","vEyAkaraRa",Some(A::RecentAcquisition),&["praTama/vEyAkaraRa","praTamavEyAkaraRa/"])}
#[test]fn r_6_2_57(){ka("katara","kaWa",None,&["katara/kaWa","katarakaWa/"])}
#[test]fn r_6_2_58(){ka("Arya","kumAra",None,&["Arya^kumAra","AryakumAra/"])}
#[test]fn r_6_2_59(){ka("rAjan","kumAra",None,&["rA/jakumAra","rAjakumAra/"])}
#[test]fn r_6_2_60(){tv("rAjan","pratyenas",Sasthi,None,&["rA/japratyenas","rAjapratyena/s"])}
#[ignore]
#[test]fn r_6_2_61(){tv("nitya","prahasita",Dvitiya,None,&["ni/tyaprahasita","nityaprahasita/"])}
#[test]fn r_6_2_62(){tv("grAma","nApita",Sasthi,None,&["grA/manApita","grAmanApita/"])}
#[test]fn r_6_2_63(){ka("rAjan","kulAla",Some(A::Praise),&["rA/jakulAla","rAjakulAla/"])}
#[test]fn r_6_2_65(){tp("yAjYika","aSva",A::RitualDue,&["yA/jYikASva"])}
#[test]fn r_6_2_66(){tp("aSva","ballava",A::DutyEngagement,&["a/Svaballava"])}
#[test]fn r_6_2_67(){tv("aSva","aDyakza",Sasthi,None,&["a/SvADyakza","aSvADyakza/"])}
#[test]fn r_6_2_68(){ka("pApa","nApita",Some(A::Derision),&["pA/panApita","pApanApita/"])}
#[test]fn r_6_2_69(){tp("BikzA","mARava",A::Derision,&["Bi/kzAmARava"])}
#[test]fn r_6_2_70(){tp("guqa","mEreya",A::MixedSubstance,&["gu/qamEreya"])}
#[test]fn r_6_2_71(){tp("BikzA","kaMsa",A::FoodPurpose,&["Bi/kzAkaMsa"])}
#[test]fn r_6_2_73(){tp("danta","leKaka",A::Livelihood,&["da/ntaleKaka"])}
#[test]fn r_6_2_74(){tp("SAla","BaYjikA",A::EasternGame,&["SA/laBaYjikA"])}
#[test]fn r_6_2_75(){tp("Cattra","DAra",A::AppointedOffice,&["Ca/ttraDAra"])}
#[test]fn r_6_2_76(){tp("tantu","vAya",A::Craftsperson,&["ta/ntuvAya"])}
#[test]fn r_6_2_77(){tp("tantu","vAya",A::Samjnayam,&["ta/ntuvAya"])}
#[test]fn r_6_2_79(){tp("puzpa","hArin",A::Samjnayam,&["pu/zpahArin"])}
#[test]fn r_6_2_80(){tp("uzwra","kroSin",A::Resemblance,&["u/zwrakroSin"])}
#[test]fn r_6_2_81(){tv("kzIra","hotf",Sasthi,None,&["kzI/rahotf"])}
#[test]fn r_6_2_95(){ka("vfdDa","kumArI",Some(A::LifeStage),&["vfdDa/kumArI"])}
#[test]fn r_6_2_97(){tp("garga","trirAtra",A::SacrificialRite,&["garga/trirAtra"])}
#[test]fn r_6_2_101(){tp("hAstina","pura",A::EasternUsage,&["hAstinapura/"])}
#[test]fn r_6_2_104(){ka("pUrva","pARinIya",Some(A::TeacherStudent),&["pUrva/pARinIya"])}
fn ved(x:&str,y:&str,e:&[&str]){let t=Tester::new(vidyut_prakriya::Vyakarana::builder().use_svaras(true).is_chandasi(true).build());t.assert_has_samasas(&bahuvrihi(x,y,false).with_artha(A::Samjnayam),e);}
#[test]fn r_6_2_119(){ved("su","raTa",&["sura/Ta"])}
#[test]fn r_6_2_120(){ved("su","vIra",&["suvI/ra"])}
#[test]fn r_6_2_133(){tv("AcArya","putra",Sasthi,None,&["AcAryaputra/"])}
#[test]fn r_6_2_137(){tv("kumBI","BagAla",Sasthi,None,&["kumBIBagA/la"])}
#[test]fn r_6_2_138(){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi("Siti","pAda",false),&["SitipA/da","SitipA/daka"])}
#[test]fn r_6_2_145(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("su","kfta"),&["sukfta/"])}
#[test]fn r_6_2_146(){tv("kuddAla","KAta",Trtiya,Some(A::Samjnayam),&["kuddAlaKAta/"])}
#[test]fn r_6_2_148(){tv("deva","datta",Trtiya,Some(A::BlessingName),&["devadatta/"])}
#[test]fn r_6_2_149(){tv("supta","pralapita",Trtiya,Some(A::ActionByState),&["suptapralapita/"])}
#[test]fn r_6_2_150(){tv("odana","Bojana",Sasthi,Some(A::ActionMeaning),&["odanaBojana/"])}
#[test]fn r_6_2_151(){tv("go","sTAna",Sasthi,None,&["gosTAna/"])}
#[test]fn r_6_2_154(){tv("guqa","miSra",Trtiya,Some(A::MixedSubstance),&["guqamiSra/"])}
#[test]fn r_6_2_157(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("naY","paca").with_artha(A::Inability),&["apaca/"])}
#[test]fn r_6_2_158(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("naY","paca").with_artha(A::Akrosha),&["apaca/"])}
#[test]fn r_6_2_159(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("naY","devadatta").with_artha(A::Akrosha),&["adevadatta/"])}
#[test]fn r_6_2_160(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("naY","cAru"),&["acAru/"])}
#[test]fn r_6_2_172(){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi("su","yava",false).with_artha(A::Samjnayam),&["suyava/"])}
#[test]fn r_6_2_173(){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi("su","kumArI",false),&["sukumArI/","sukumArI/ka"])}
#[test]fn r_6_2_174(){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi("su","yava",false),&["suyava/","suya/vaka"])}
#[test]fn r_6_2_175(){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi("bahu","yava",false).with_artha(A::QuantityOfMember),&["bahuyava/","bahuyava/ka"])}
#[test]fn r_6_2_176(){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi("bahu","guRa",false).with_artha(A::ConstituentParts),&["bahu/guRa","bahu/guRaka"])}
#[test]fn r_6_2_182(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("pari","maRqala").with_artha(A::Surrounding),&["parimaRqala/"])}
#[test]fn r_6_2_189(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("anu","jyezWa").with_artha(A::SecondaryMember),&["anujyezWa/"])}
#[test]fn r_6_2_190(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("anu","puruza").with_artha(A::SubsequentMention),&["anupuruza/"])}
#[test]fn r_6_2_191(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("ati","kaSa").with_artha(A::Transcending),&["atikaSa/"])}
#[test]fn r_6_2_192(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("ni","tfRa").with_artha(A::NotConcealed),&["nitfRa/"])}
#[test]fn scope_controls(){
 use vidyut_prakriya::Rule;
 let t=vidyut_prakriya::Vyakarana::builder().use_svaras(true).log_steps(true).build();
 for (s,rule) in [
  (tatpurusha("go","lavaRa",Sasthi),"6.2.4"),
  (karmadharaya("mUtra","pada"),"6.2.7"),
  (tatpurusha("deva","pati",Sasthi),"6.2.18"),
  (tatpurusha("BU","pati",Sasthi),"6.2.19"),
  (karmadharaya("praTama","vEyAkaraRa"),"6.2.56"),
  (karmadharaya("rAjan","kulAla"),"6.2.63"),
  (tatpurusha("guqa","mEreya",Sasthi),"6.2.70"),
  (tatpurusha("tantu","vAya",Sasthi),"6.2.76"),
  (karmadharaya("pUrva","pARinIya"),"6.2.104"),
  (bahuvrihi("su","raTa",false),"6.2.119"),
  (bahuvrihi("su","vIra",false),"6.2.120"),
  (avyaya_tatpurusha("naY","paca"),"6.2.157"),
  (avyaya_tatpurusha("naY","devadatta"),"6.2.159"),
  (avyaya_tatpurusha("anu","puruza"),"6.2.190"),
  (avyaya_tatpurusha("ni","tfRa"),"6.2.192"),
 ] {let ps=t.derive_samasas(&s);assert!(!ps.is_empty(),"{rule} control empty");
 assert!(ps.iter().all(|p|!p.history().iter().any(|s|s.rule()==Rule::Ashtadhyayi(rule))),"{rule}");}
}
