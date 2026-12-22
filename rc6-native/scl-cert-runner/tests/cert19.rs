use test_utils::*;
use vidyut_prakriya::args::{BaseKrt as K,Gana::*,Lakara::*,Linga::*,Vibhakti::*,Vacana::*,Subanta,Pratipadika};
fn vedic_sup(stem:&str,l:vidyut_prakriya::args::Linga,v:vidyut_prakriya::args::Vibhakti,n:vidyut_prakriya::args::Vacana,e:&[&str]){
    let a=Subanta::builder().pratipadika(Pratipadika::basic(stem.try_into().unwrap())).linga(l).vibhakti(v).vacana(n).build().unwrap();
    let t=Tester::with_chaandasa();
    assert_has_results(t.derive_subantas(&a),e);
}
#[test]fn r_7_1_10(){vedic_sup("deva",Pum,Trtiya,Bahu,&["devEH","deveBiH"]);}
#[test]fn r_7_1_26(){vedic_sup("itara",Napumsaka,Prathama,Eka,&["itaram"]);}
#[test]fn r_7_1_26_control(){assert_has_sup_1s("itara",Napumsaka,&["itarat"]);}
#[test]fn r_7_1_39(){vedic_sup("carman",Napumsaka,Saptami,Eka,&["carman","carmaRi"]);}
#[test]fn r_7_1_44(){Tester::with_chaandasa().assert_has_tha(&[],&d("Kanu~^",Bhvadi),Lot,&["Kanata","KanatAt"]);}
#[test]fn r_7_1_46(){Tester::with_chaandasa().assert_has_mas(&[],&d("va\\sa~",Bhvadi),Lat,&["vasAmaH","vasAmasi"]);}
#[test]fn r_7_1_47(){Tester::with_chaandasa().assert_has_krdanta(&[],&d("qudA\\Y",Juhotyadi),K::ktvA,&["dattvA","dattvAya"]);}
#[test]fn r_7_1_48(){Tester::with_chaandasa().assert_has_krdanta(&[],&d("ya\\ja~^",Bhvadi),K::ktvA,&["izwvA","izwvInam"]);}
#[test]fn r_7_1_49(){Tester::with_chaandasa().assert_has_krdanta(&[],&d("zRA\\",Adadi),K::ktvA,&["snAtvA","snAtvI"]);}
#[test]fn r_7_1_56(){vedic_sup("SrI",Stri,Sasthi,Bahu,&["SrIRAm"]);}
#[test]fn r_7_1_76(){vedic_sup("asTi",Napumsaka,Trtiya,Bahu,&["asTaBiH","asTiBiH"]);}
#[test]fn r_7_1_77(){vedic_sup("akzi",Napumsaka,Prathama,Dvi,&["akzI","akziRI"]);}

#[test]fn r_7_1_38(){Tester::with_chaandasa().assert_has_krdanta(&["pari"],&nic(&d("quDA\\Y",Juhotyadi)),K::ktvA,&["pariDApayitvA","pariDApya"]);}
#[test]fn r_7_1_8_41(){Tester::with_chaandasa().assert_has_jha(&[],&d("du\\ha~^",Adadi),Lan,&["aduhata","aduhra"]);}
#[test]fn r_7_1_42(){Tester::with_chaandasa().assert_has_dhvam(&[],&nic(&d("vfY",Svadi)),Lot,&["vArayaDvam","vArayaDvAt"]);}
#[test]fn r_7_1_45(){Tester::with_chaandasa().assert_has_tha(&[],&d("zu\\Y",Svadi),Lot,&["sunuta","sunota"]);}
#[test]fn r_7_1_50(){vedic_sup("brAhmaRa",Pum,Prathama,Bahu,&["brAhmaRAH","brAhmaRAsaH"]);}
#[test]fn r_7_4_44(){Tester::with_chaandasa().assert_has_krdanta(&[],&d("o~hA\\k",Juhotyadi),K::ktvA,&["hitvA","hAtvA"]);}
#[test]fn r_7_3_81(){Tester::with_chaandasa().assert_has_jhi(&["pra"],&d("mI\\Y",Kryadi),Lat,&["pramiRanti"]);}
#[test]fn r_7_4_8(){Tester::with_chaandasa().assert_has_tip(&[],&nic(&d("vfDu~\\",Bhvadi)),Lun,&["avIvfDat"]);}
#[test]fn r_7_1_83(){vedic_sup("svavas",Pum,Prathama,Eka,&["svavAn"]);}
