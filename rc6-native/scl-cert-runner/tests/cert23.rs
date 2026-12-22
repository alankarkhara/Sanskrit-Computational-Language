use test_utils::*;
use vidyut_prakriya::args::{SamasaArtha as A,SamasaType as S,Vibhakti::*,Linga::*,Vacana::*};
fn tv(x:&str,y:&str,v:vidyut_prakriya::args::Vibhakti,a:Option<A>,e:&[&str]){let mut s=tatpurusha(x,y,v);if let Some(a)=a{s=s.with_artha(a)} Tester::with_svara_rules().assert_has_samasas(&s,e);}
fn ka(x:&str,y:&str,a:A,e:&[&str]){Tester::with_svara_rules().assert_has_samasas(&karmadharaya(x,y).with_artha(a),e);}
fn bv(x:&str,y:&str,a:A,e:&[&str]){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi(x,y,false).with_artha(a),e);}
fn av(x:&str,y:&str,a:Option<A>,e:&[&str]){let mut s=avyaya_tatpurusha(x,y);if let Some(a)=a{s=s.with_artha(a)}Tester::with_svara_rules().assert_has_samasas(&s,e);}
fn dv(x:&str,y:&str,n:vidyut_prakriya::args::Vacana,a:Option<A>,e:&[&str]){let mut s=samasa(S::Dvandva,vec![pada(x,Pum,Prathama,n),pada(y,Pum,Prathama,n)]);if let Some(a)=a{s=s.with_artha(a)}Tester::with_svara_rules().assert_has_samasas(&s,e);}
fn fem(x:&str,y:&str,a:Option<A>,e:&[&str]){let mut s=samasa(S::Tatpurusha,vec![pada(x,Pum,Sasthi,Eka),pada(y,Stri,Prathama,Eka)]);if let Some(a)=a{s=s.with_artha(a)}Tester::with_svara_rules().assert_has_samasas(&s,e);}
#[test]fn r_6_2_12(){ka("prAcya","saptaSama",A::MeasureMeaning,&["prA/cyasaptaSama"])}
#[test]fn r_6_2_14(){let s=samasa(S::Tatpurusha,vec![pada("BikzA",Stri,Sasthi,Eka),pada("mAtra",Napumsaka,Prathama,Eka)]);Tester::with_svara_rules().assert_has_samasas(&s,&["BikzA/mAtra"])}
#[test]fn r_6_2_21(){ka("gamana","nedIyas",A::Possibility,&["ga/mananedIyas"])}
#[test]fn r_6_2_22(){ka("AQya","pUrva",A::FormerState,&["AQya/pUrva"])}
#[test]fn r_6_2_28(){ka("kumAra","cAtaka",A::GroupAssociation,&["ku/mAracAtaka","kumAra/cAtaka"])}
#[test]fn r_6_2_34(){dv("Sini","vAsudeva",Bahu,Some(A::AndhakaVrishniRoyal),&["Si/nivAsudeva"])}
#[ignore]
#[test]fn r_6_2_35(){dv("eka","daSan",Eka,None,&["e/kAdaSa"])}
#[test]fn r_6_2_36(){dv("ApiSala","pARinIya",Bahu,Some(A::TeacherStudent),&["ApiSala/pARinIya"])}
#[test]fn r_6_2_37(){dv("kArta","kOjapa",Eka,None,&["kArta/kOjapa"])}
#[test]fn r_6_2_42(){tv("kuru","gArhapata",Sasthi,None,&["kuru/gArhapata"])}
#[test]fn r_6_2_43(){tv("yUpa","dAru",Caturthi,Some(A::MaterialPurpose),&["yU/padAru"])}
#[test]fn r_6_2_47(){tv("grAma","gata",Dvitiya,Some(A::Undiminished),&["grA/magata"])}
#[test]fn r_6_2_48(){tv("vajra","hata",Trtiya,Some(A::PassiveAction),&["vajra/hata"])}
#[test]fn r_6_2_91(){tv("BUta","arma",Sasthi,None,&["BUtArma/"])}
#[test]fn r_6_2_98(){fem("dAsI","saBA",Some(A::AssemblyNotBuilding),&["dAsI/saBa"])}
#[test]fn r_6_2_123(){fem("brAhmaRa","SAlA",None,&["brAhmaRaSA/la","brAhmaRaSAlA/"])}
#[test]fn r_6_2_124(){fem("sOSamika","kanTA",Some(A::UshinaraSettlement),&["sOSamikaka/nTa"])}
#[test]fn r_6_2_125(){fem("cihaRa","kanTA",Some(A::UshinaraSettlement),&["ci/haRakanTa"])}
#[test]fn r_6_2_139(){av("pra","kAraka",None,&["prakA/raka"])}
#[test]fn r_6_2_140(){tv("SacI","pati",Sasthi,None,&["SacI/pa/ti"])}
#[test]fn r_6_2_141(){dv("indra","soma",Eka,Some(A::DivinePair),&["i/ndrAso/ma"])}
#[test]fn r_6_2_142(){dv("indra","vAyu",Eka,Some(A::DivinePair),&["indrAvAyu/"])}
#[test]fn r_6_2_144(){av("pra","kzaya",None,&["prakzaya/"])}
#[test]fn r_6_2_147(){av("pra","vfdDa",None,&["pravfdDa/"])}
#[test]fn r_6_2_155(){av("naY","vatsIya",Some(A::QualityNegation),&["avatsIya/"])}
#[test]fn r_6_2_156(){av("naY","dantya",Some(A::QualityNegationOtherPurpose),&["adantya/"])}
#[test]fn r_6_2_161(){av("naY","tIkzRa",None,&["a/tIkzRa","atIkzRa/"])}
#[test]fn r_6_2_162(){bv("idam","praTama",A::ActionCounting,&["idampraTama/","idampraTama/ka"])}
#[test]fn r_6_2_163(){bv("dvi","stana",A::Samjnayam,&["dvistana/"])}
#[test]fn r_6_2_164(){let t=Tester::new(vidyut_prakriya::Vyakarana::builder().use_svaras(true).is_chandasi(true).build());t.assert_has_samasas(&bahuvrihi("dvi","stana",false).with_artha(A::Samjnayam),&["dvi/stana","dvistana/"])}
#[test]fn r_6_2_166(){bv("vastra","antara",A::InterveningMaterial,&["vastrAntara/","vastrAntara/ka"])}
#[test]fn r_6_2_168(){bv("go","muKa",A::BodyPart,&["go/muKa","go/muKaka"])}
#[test]fn r_6_2_169(){bv("siMha","muKa",A::Resemblance,&["si/MhamuKa","si/MhamuKaka","siMhamuKa/","siMhamuKa/ka"])}
#[test]fn r_6_2_170(){bv("surA","pIta",A::Samjnayam,&["surApIta/"])}
#[test]fn r_6_2_171(){bv("mAsa","jAta",A::Samjnayam,&["mA/sajAta","mAsajAta/"])}
#[test]fn r_6_2_173(){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi("su","kumArI",false),&["sukumArI/","sukumArI/ka"])}
#[test]fn r_6_2_174(){Tester::with_svara_rules().assert_has_samasas(&bahuvrihi("su","yava",false),&["suyava/","suya/vaka"])}
#[test]fn r_6_2_181(){av("ni","anta",None,&["nya^nta"])}
#[test]fn r_6_2_183(){av("pra","gfha",Some(A::Samjnayam),&["pragfha/"])}
#[test]fn r_6_2_184(){av("nir","udaka",None,&["nirudaka/"])}
#[test]fn r_6_2_196(){av("ud","pucCa",None,&["u/tpucCa","utpucCa/"])}
#[test]fn r_6_2_197(){bv("dvi","pAda",A::Samjnayam,&["dvi/pAd","dvipA/d"])}
#[test]fn r_6_2_198(){bv("gOra","sakTi",A::Samjnayam,&["gO/rasakTa","gOrasakTa/"])}
#[test]fn r_2_4_23(){fem("ISvara","saBA",None,&["ISvara/saBa"])}
#[ignore]
#[test]fn r_7_3_45(){use vidyut_prakriya::args::Taddhita;assert_has_sup_1s(&taddhitanta("yad",Taddhita::akac),Stri,&["yakA"]);}
#[ignore]
#[test]fn r_7_3_46(){use vidyut_prakriya::args::Taddhita;assert_has_sup_1s(&taddhitanta("iByA",Taddhita::ka),Stri,&["iByikA","iByakA"]);}
#[ignore]
#[test]fn r_7_3_47(){use vidyut_prakriya::args::Taddhita;assert_has_sup_1s(&taddhitanta("ajA",Taddhita::ka),Stri,&["ajikA","ajakA"]);}
#[ignore]
#[test]fn r_7_3_48(){use vidyut_prakriya::args::Taddhita;assert_has_sup_1s(&taddhitanta("KawvA",Taddhita::ka),Stri,&["KawvikA","KawvakA"]);}
