// CERT35: candidate operations evaluated against predeclared source examples.
// A probe can be unresolved. Only a match on both native trace and gold form,
// with the explicit negative scope where specified, is eligible for the ledger.
use test_utils::*;
use vidyut_prakriya::{Prakriya, SclContext as C, Vyakarana};
use vidyut_prakriya::args::{Gana::*, BaseKrt as K, Taddhita as D, TaddhitaArtha as A, Lakara::*, Linga::*, Vibhakti::*, Vacana::*, Purusha, Prayoga, Tinanta, Subanta, Pratipadika, GatiKind, SamasaType};
use std::panic::{catch_unwind,AssertUnwindSafe};
fn engine(c:C,v:bool)->Vyakarana { Vyakarana::builder().is_chandasi(v).scl_context(c).build() }
fn tin(d:vidyut_prakriya::args::Dhatu, l:vidyut_prakriya::args::Lakara, n:vidyut_prakriya::args::Vacana)->Tinanta {
    Tinanta::new(d,Prayoga::Kartari,l,Purusha::Prathama,n)
}
fn contains(p:&Prakriya,r:&str)->bool {p.history().iter().any(|s|s.rule().code()==r)}
fn probe<F:FnOnce()->Vec<Prakriya>,G:FnOnce()->Vec<Prakriya>>(rule:&str,label:&str,gold:&[&str],term:Option<&str>,pos:F,neg:Option<G>){
    let checked=catch_unwind(AssertUnwindSafe(||{
        let ps=pos();
        let negative=neg.map(|f| {let ns=f(); !ns.is_empty() && ns.iter().all(|p|!contains(p,rule))});
        let mut good=Vec::new();
        for p in &ps {
            for (i,h) in p.history().iter().enumerate() {
                if h.rule().code()==rule && (gold.is_empty()||gold.contains(&p.text().as_str()))
                    && term.map_or(true,|t|h.result().iter().any(|x|x.text()==t))
                {
                    good.push(serde_json::json!({"surface":p.text(),"before":if i>0 {Some(p.history()[i-1].result().iter().map(|x|x.text()).collect::<Vec<_>>())} else {None},"after":h.result().iter().map(|x|x.text()).collect::<Vec<_>>() }));
                }
            }
        }
        let passed=!good.is_empty() && negative.unwrap_or(true) && (!gold.is_empty() || term.is_some());
        serde_json::json!({"rule":rule,"case":label,"passed":passed,"negative":negative,"gold":gold,"required_term":term,"witnesses":good,"outputs":ps.iter().map(|p|p.text()).collect::<Vec<_>>()})
    }));
    let out=checked.unwrap_or_else(|_|serde_json::json!({"rule":rule,"case":label,"passed":false,"panic":true}));
    println!("CERT35_PROBE {}",out);
}
fn plain<F:FnOnce()->Vec<Prakriya>>(rule:&str,label:&str,gold:&[&str],pos:F){
    probe(rule,label,gold,None,pos,None::<fn()->Vec<Prakriya>>);
}
#[test] fn cert35_chapter7(){
    let v=Vyakarana::new();
    let a=tin(d("gF",Tudadi),Lat,Eka);
    probe("7.1.103","Vedic nonlabial F -> ur",&[],Some("gur"),||engine(C::VedicRtVariation,true).derive_tinantas(&a),Some(||v.derive_tinantas(&a)));
    let a=krdanta(&[],&nic(&d("vftu~\\",Bhvadi)),K::kta);
    probe("7.2.26","causative vrt in study sense",&["vftta"],None,||engine(C::StudyRecitation,false).derive_krdantas(&a),Some(||v.derive_krdantas(&a)));
    let a=krdanta(&[],&d("zaRu~^",Tanadi),K::kvasu);
    probe("7.2.69","explicit sani collocation",&["sasanivas","sasanivAs","sasanivat"],None,||engine(C::VedicSaniSequence,true).derive_krdantas(&a),Some(||engine(C::Unspecified,true).derive_krdantas(&a)));
    let a=tin(yan_luk(&d("BU",Bhvadi)),Lot,Eka);
    probe("7.4.65","Vedic boBUtu",&["boBUtu"],None,||engine(C::Unspecified,true).derive_tinantas(&a),Some(||v.derive_tinantas(&a)));
    for (base,gold) in [("yad","yakA"),("tad","sakA")] {
        let a=Subanta::new(Pratipadika::from(taddhitanta(base,D::akac)),Stri,Prathama,Eka);
        let b=Subanta::new(Pratipadika::from(taddhitanta("aSva",D::ka)),Stri,Prathama,Eka);
        probe("7.3.45",base,&[gold],None,||v.derive_subantas(&a),Some(||v.derive_subantas(&b)));
    }
}
#[test] fn cert35_taddhita_context(){
    let v=Vyakarana::new();
    for (r,base,ctx,gold) in [
        ("4.2.68","kuSAmba",C::PlaceCreatedBy,"kOSAmba"),
        ("4.2.69","Siba",C::PlaceOfResidence,"SEba"),
        ("4.2.70","vidiSA",C::PlaceNearby,"vEdiSa"),
        ("4.3.90","maTurA",C::AncestralResidence,"mATura"),
    ] {
        let artha=if r=="4.3.90"{A::AsyaNivasa}else{A::Caturarthika};
        let a=artha_taddhitanta(base,artha,D::aR);
        probe(r,base,&[gold],None,||engine(ctx,false).derive_taddhitantas(&a),Some(||v.derive_taddhitantas(&a)));
    }
    let a=artha_taddhitanta("izukAvat",A::Caturarthika,D::aY);
    let b=artha_taddhitanta("mAlAvat",A::Caturarthika,D::aR);
    probe("4.2.72","many-vowel matup stem",&["EzukAvata"],None,||v.derive_taddhitantas(&a),Some(||v.derive_taddhitantas(&b)));
    plain("4.1.108","vataRqa gotra",&["vAtaRqya"],||v.derive_taddhitantas(&artha_taddhitanta("vataRqa",A::Gotra,D::yaY)));
    plain("4.3.15","Svas WaY",&["SEvastika"],||v.derive_taddhitantas(&taddhitanta("Svas",D::WaY)));
    plain("4.4.71","study at inappropriate time",&["cAturdaSika"],||v.derive_taddhitantas(&taddhitanta("caturdaSa",D::Wak)));
    plain("4.4.91","nO + yat",&["nAvya"],||v.derive_taddhitantas(&taddhitanta("nO",D::yat)));
    plain("4.4.97","hala + yat",&["halya"],||v.derive_taddhitantas(&taddhitanta("hala",D::yat)));
}
#[test] fn cert35_voice_and_gati(){
    let v=Vyakarana::new();
    let a=tin(d("BU",Bhvadi),Lit,Dvi);
    plain("1.2.6","BU perfect apit",&["baBUvatuH"],||v.derive_tinantas(&a));
    let a=tin(d("vada~",Bhvadi).with_prefixes(&["sam","pra"]),Lat,Bahu);
    plain("1.3.48","collective speech",&["sampravadante"],||v.derive_tinantas(&a));
    let a=tin(d("vada~",Bhvadi).with_prefixes(&["anu"]),Lat,Eka);
    probe("1.3.49","anu intransitive human speech",&["anuvadate"],None,||engine(C::IntransitiveHumanSpeech,false).derive_tinantas(&a),Some(||v.derive_tinantas(&a)));
    let a=tin(d("vada~",Bhvadi).with_prefixes(&["apa"]),Lat,Eka);
    probe("1.3.73","apa speech agent benefit",&["apavadate"],None,||engine(C::AgentBenefit,false).derive_tinantas(&a),Some(||v.derive_tinantas(&a)));
    for (r,w,root,gana,gold) in [("1.4.67","puras","qukf\\Y",Tanadi,"puraskfta"),("1.4.68","astam","ga\\mx~",Bhvadi,"astaNgata"),("1.4.69","acCa","ga\\mx~",Bhvadi,"acCagata")] {
        let a=krdanta(&[],&d(root,gana).with_gati(GatiKind::Pada,w),K::kta);
        let b=krdanta(&[],&d(root,gana),K::kta);
        probe(r,w,&[gold],None,||v.derive_krdantas(&a),Some(||v.derive_krdantas(&b)));
    }
}
#[test] fn cert35_misc_sources(){
    let v=Vyakarana::new();
    for (root,gana,gold) in [("ava~",Bhvadi,"Uti"),("yu",Adadi,"yUti"),("ju",Bhvadi,"jUti"),("zo\\",Divadi,"sAti"),("ha\\na~",Adadi,"heti")] {
        plain("3.3.97",root,&[gold],||v.derive_krdantas(&krdanta(&[],&d(root,gana),K::ktin)));
    }
    let a=Subanta::new(Pratipadika::from(artha_taddhitanta("garga",A::Gotra,D::yaY)),Stri,Prathama,Eka);
    plain("4.1.16","garga gotra feminine",&["gArgI"],||v.derive_subantas(&a));
    let a=krdanta(&["pra"],&nic(&d("hlAdI~\\",Bhvadi)),K::kta);
    plain("6.4.95","hlad causative nistha",&["prahlanna"],||v.derive_krdantas(&a));
    let a=samasa(SamasaType::Avyayibhava,vec![pada_avyaya("apa"),pada("grAma",Pum,Panchami,Eka)]);
    plain("2.1.12","apa + ablative",&["apagrAma","apagrAmam"],||v.derive_samasas(&a));
}
