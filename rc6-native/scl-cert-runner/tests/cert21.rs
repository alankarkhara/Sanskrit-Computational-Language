use test_utils::*;
use vidyut_prakriya::args::{SamasaArtha as A,SamasaType as S,Vibhakti::*,Linga::*,Vacana::*};
fn tp(x:&str,y:&str,a:Option<A>,e:&[&str]) {let mut s=tatpurusha(x,y,Sasthi);if let Some(a)=a{s=s.with_artha(a)} Tester::with_svara_rules().assert_has_samasas(&s,e);}
fn ka(x:&str,y:&str,a:A,e:&[&str]) {Tester::with_svara_rules().assert_has_samasas(&karmadharaya(x,y).with_artha(a),e);}
fn bv(x:&str,y:&str,a:A,e:&[&str]) {Tester::with_svara_rules().assert_has_samasas(&bahuvrihi(x,y,false).with_artha(a),e);}
#[test]fn r_6_2_78(){tp("yava","pAla",None,&["ya/vapAla"])}
#[test]fn r_6_2_82(){tp("kASa","ja",None,&["kA/Saja"])}
#[test]fn r_6_2_83(){tp("mandura","ja",None,&["mandu/raja"])}
#[test]fn r_6_2_84(){tp("malla","grAma",Some(A::NonResidentGroup),&["ma/llagrAma"])}
#[test]fn r_6_2_85(){tp("dAkzi","Goza",None,&["dA/kziGoza"])}
#[test]fn r_6_2_86(){tp("CAtri","SAlA",None,&["CA/triSAlA"])}
#[test]fn r_6_2_87(){tp("indra","prasTa",None,&["i/ndraprasTa"])}
#[test]fn r_6_2_88(){tp("mAlA","prasTa",None,&["mA/lAprasTa"])}
#[test]fn r_6_2_89(){tp("puRqra","nagara",Some(A::NonNorthernPlace),&["pu/Rqranagara"])}
#[test]fn r_6_2_90(){tp("datta","arma",None,&["da/ttArma"])}
#[test]fn r_6_2_93(){ka("sarva","Sveta",A::QualityEntirety,&["sarva/Sveta"])}
#[test]fn r_6_2_94(){tp("SApiRqi","nikAya",Some(A::Samjnayam),&["SApiRqi/nikAya"])}
#[test]fn r_6_2_96(){tp("guqa","udaka",Some(A::MixedSubstance),&["guqo/daka","guqo^daka"])}
#[ignore]
#[test]fn r_6_2_98_unresolved(){tp("gopAla","saBA",None,&["gopAla/saBa"])}
#[test]fn r_6_2_99(){tp("lalAwa","pura",Some(A::EasternUsage),&["lalAwa/pura"])}
#[test]fn r_6_2_100(){tp("gOqa","pura",None,&["gOqa/pura"])}
#[test]fn r_6_2_102(){tp("kusUla","bila",None,&["kusUla/bila"])}
#[test]fn r_6_2_103(){ka("pUrva","paYcAla",A::Samjnayam,&["pUrva/paYcAla"])}
#[test]fn r_6_2_106(){bv("viSva","deva",A::Samjnayam,&["viSva/deva"])}
#[test]fn r_6_2_107(){bv("vfka","udara",A::Samjnayam,&["vfko/dara"])}
#[test]fn r_6_2_108(){bv("Gawa","udara",A::Derision,&["Gawo/dara","Gawo/daraka"])}
#[test]fn r_6_2_109(){bv("gArgI","banDu",A::Samjnayam,&["gArgI/banDu"])}
#[test]fn r_6_2_121(){let s=samasa(S::Avyayibhava,vec![pada_avyaya("pari"),pada("kUla",Pum,Prathama,Eka)]);Tester::with_svara_rules().assert_has_samasas(&s,&["parikU/lam"])}
#[test]fn r_6_2_122(){Tester::with_svara_rules().assert_has_samasas(&dvigu("dvi","kaMsa",false),&["dvika/Msa"])}
#[test]fn r_6_2_127(){ka("vastra","cIra",A::Resemblance,&["vastracI/ra"])}
#[test]fn r_6_2_128(){tp("Gfta","sUpa",Some(A::MixedSubstance),&["GftasU/pa"])}
#[test]fn r_6_2_129(){tp("dAkzi","kUla",Some(A::Samjnayam),&["dAkzikU/la"])}
#[test]fn r_6_2_130(){tp("brAhmaRa","rAjya",None,&["brAhmaRarA/jya"])}
#[test]fn r_6_2_165(){bv("deva","mitra",A::Samjnayam,&["devamitra/"])}
#[test]fn r_6_2_167(){bv("Badra","muKa",A::BodyPart,&["BadramuKa/","BadramuKa/ka"])}
#[test]fn r_6_2_177(){let s=samasa(S::Bahuvrihi,vec![pada_avyaya("pra"),pada("pfzWa",Pum,Prathama,Eka)]).with_artha(A::PermanentBodyPart);Tester::with_svara_rules().assert_has_samasas(&s,&["prapfzWa/","prapfzWa/ka"])}
#[test]fn r_6_2_178(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("pra","vana"),&["pravana/"])}
#[test]fn r_6_2_112(){bv("Sukla","karRa",A::Samjnayam,&["Suklaka/rRa"])}
#[test]fn r_6_2_113(){bv("maRi","karRa",A::Samjnayam,&["maRika/rRa"])}
#[test]fn r_6_2_114(){bv("nIla","kaRWa",A::Samjnayam,&["nIlaka/RWa"])}
#[test]fn r_6_2_115(){bv("fzya","SfNga",A::Samjnayam,&["fzyaSf/Nga"])}
#[test]fn r_6_2_116(){let s=samasa(S::Bahuvrihi,vec![pada_avyaya("naY"),pada("jara",Pum,Prathama,Eka)]).with_artha(A::Samjnayam);Tester::with_svara_rules().assert_has_samasas(&s,&["aja/ra"])}
#[test]fn r_6_2_117(){bv("su","yaSas",A::Samjnayam,&["suya/Sas"])}
#[test]fn r_6_2_118(){bv("su","kratu",A::Samjnayam,&["sukra/tu"])}
#[test]fn r_6_2_126(){ka("putra","cela",A::Derision,&["putrace/la"])}
#[test]fn r_6_2_131(){tp("arjuna","vargya",None,&["arjunava/rgya"])}
#[test]fn r_6_2_132(){tp("dAmaka","putra",None,&["dAmakapu/tra"])}
#[test]fn r_6_2_134(){tp("mudga","cUrRa",None,&["mudgacU/rRa"])}
#[test]fn r_6_2_135(){tp("darBa","kARqa",None,&["darBakA/Rqa"])}
#[test]fn r_6_2_136(){tp("darBa","kuRqa",Some(A::ForestMeaning),&["darBaku/Rqa"])}
#[test]fn r_6_2_152(){Tester::with_svara_rules().assert_has_samasas(&tatpurusha("veda","puRya",Saptami),&["vedapuRya/"])}
#[test]fn r_6_2_153(){Tester::with_svara_rules().assert_has_samasas(&tatpurusha("asi","kalaha",Trtiya),&["asikalaha/"])}
#[test]fn r_6_2_72(){ka("tfRa","siMha",A::Resemblance,&["tf/RasiMha"])}
#[test]fn r_6_2_180(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("pari","antar"),&["paryanta/r"])}
#[test]fn r_6_2_188(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("aDi","danta").with_artha(A::Superposed),&["aDidanta/"])}
#[test]fn r_6_2_193(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("prati","jana"),&["pratijana/"])}
#[test]fn r_6_2_194(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("upa","deva"),&["upadeva/"])}
#[test]fn r_6_2_195(){Tester::with_svara_rules().assert_has_samasas(&avyaya_tatpurusha("su","sTaRqila").with_artha(A::Derision),&["susTaRqila/"])}
#[test]fn controls(){
 use vidyut_prakriya::Rule;
 let t=vidyut_prakriya::Vyakarana::builder().use_svaras(true).log_steps(true).build();
 for (s,rule) in [
   (karmadharaya("sarva","Sveta"),"6.2.93"),
   (tatpurusha("dAkzi","prasTa",Sasthi),"6.2.87"),
   (tatpurusha("lalAwa","pura",Sasthi),"6.2.99"),
   (tatpurusha("Badra","muKa",Sasthi).with_artha(A::BodyPart),"6.2.167"),
   (karmadharaya("parama","rAjya"),"6.2.130"),
   (tatpurusha("mudga","cUrRa",Trtiya),"6.2.134"),
   (avyaya_tatpurusha("upa","gOra"),"6.2.194"),
   (avyaya_tatpurusha("aDi","danta"),"6.2.188"),
 ] {
   let ps=t.derive_samasas(&s);assert!(!ps.is_empty());
   assert!(ps.iter().all(|p|!p.history().iter().any(|s|s.rule()==Rule::Ashtadhyayi(rule))),"{rule}");
 }
}
