// CERT36: candidate operations evaluated against predeclared source examples.
// A probe can be unresolved. Only a match on both native trace and gold form,
// with the explicit negative scope where specified, is eligible for the ledger.
use test_utils::*;
use vidyut_prakriya::{Prakriya, SclContext as C, Vyakarana};
use vidyut_prakriya::args::{Pada, Sanadi,Gana::*, BaseKrt as K, Taddhita as D, TaddhitaArtha as A, Lakara::*, Linga::*, Vibhakti::*, Vacana::*, Purusha, Prayoga, Tinanta, Subanta, Pratipadika, GatiKind, SamasaType};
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
                if matches!(h.rule(),vidyut_prakriya::Rule::Ashtadhyayi(_)) && h.rule().code()==rule && (gold.is_empty()||gold.contains(&p.text().as_str()))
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
    println!("CERT36_PROBE {}",out);
}
fn plain<F:FnOnce()->Vec<Prakriya>>(rule:&str,label:&str,gold:&[&str],pos:F){
    probe(rule,label,gold,None,pos,None::<fn()->Vec<Prakriya>>);
}

#[test] fn cert36_reduplication_and_morphology(){
    let v=Vyakarana::new();
    let a=tin(d("qupa\\ca~^z",Bhvadi),Lit,Eka);
    probe("6.1.1","pac perfect",&["papAca"],None,||v.derive_tinantas(&a),
        Some(||v.derive_tinantas(&tin(d("qupa\\ca~^z",Bhvadi),Lat,Eka))));
    for (r,g,gold,rule) in [("awa~",Bhvadi,"awiwizati","6.1.2"),("undI~",Rudhadi,"undidizati","6.1.3"),("arca~",Bhvadi,"arcicizati","6.1.3")] {
        let a=tin(d(r,g).with_sanadi(&[Sanadi::san]),Lat,Eka);
        plain(rule,r,&[gold],||v.derive_tinantas(&a));
    }
    let a=krdanta(&["pra"],&d("hlAdI~\\",Bhvadi),K::kta);
    plain("6.4.95","bare hlAd nistha",&["prahlanna"],||v.derive_krdantas(&a));
    let a=krdanta(&["pra"],&d("hlAdI~\\",Bhvadi),K::ktavatu);
    plain("6.4.95","bare hlAd ktavatu",&["prahlannavat"],||v.derive_krdantas(&a));
    let a=krdanta(&[],&d("SyE\\N",Bhvadi),K::kta);
    probe("8.2.47","solidification SyE + kta",&["SIna"],None,
        ||engine(C::ShyaiSolidification,false).derive_krdantas(&a),
        Some(||engine(C::ShyaiContact,false).derive_krdantas(&a)));
    let acc=Vyakarana::builder().use_svaras(true).build();
    let a=Subanta::new(Pratipadika::basic("yuzmad".try_into().unwrap()),Pum,Sasthi,Eka);
    plain("6.1.211","pronoun genitive",&["ta/va"],||acc.derive_subantas(&a));
}
#[test] fn cert36_word_repetition(){
    let v=Vyakarana::new();
    let a=[Pada::from(tin(d("qupa\\ca~^z",Bhvadi),Lat,Eka))];
    for r in ["8.1.1","8.1.2","8.1.4"] {
        probe(r,"frequent action",&["pacatipacati"],None,||engine(C::FrequentAction,false).derive_vakyas(&a),Some(||v.derive_vakyas(&a)));
    }
    let s=Vyakarana::builder().use_svaras(true).scl_context(C::FrequentAction).build();
    let ps=s.derive_vakyas(&a);
    // Accent output removes anudatta marks, so inspect the actual intermediate terms.
    let mut good=vec![];
    for p in &ps {
        for (i,h) in p.history().iter().enumerate() {
            if h.rule()==vidyut_prakriya::Rule::Ashtadhyayi("8.1.3") &&
                p.text()=="pa/catipacati" &&
                h.result().iter().skip(h.result().len()/2).any(|t|t.text().contains('\\')) {
                good.push(serde_json::json!({"surface":p.text(),"before":p.history()[i-1].result().iter().map(|t|t.text()).collect::<Vec<_>>(),"after":h.result().iter().map(|t|t.text()).collect::<Vec<_>>() }));
            }
        }
    }
    let gold=["pa/catipacati"];
    // The fixed lexical string and actual accent markers were checked above.
    println!("CERT36_PROBE {}",serde_json::json!({"rule":"8.1.3","case":"second copy anudatta","passed":!good.is_empty(),"negative":null,"gold":gold,"required_term":null,"witnesses":good,"outputs":ps.iter().map(|p|p.text()).collect::<Vec<_>>() }));
    let a=[Pada::from(Subanta::new(Pratipadika::basic("vfkza".try_into().unwrap()),Pum,Dvitiya,Bahu))];
    probe("8.1.4","distributive nominal",&["vfkzAnvfkzAn"],None,||engine(C::ExhaustiveDistribution,false).derive_vakyas(&a),Some(||v.derive_vakyas(&a)));
    for (r,w,c,vedic,gold) in [
        ("8.1.5","pari",C::Exclusion,false,"paripari"),
        ("8.1.6","pra",C::VedicMeterFill,true,"prapra"),
        ("8.1.7","upari",C::Proximity,false,"uparyupari"),
        ("8.1.7","aDi",C::Proximity,false,"aDyaDi"),
        ("8.1.14","yaTA",C::RespectiveAllocation,false,"yaTAyaTam")] {
        let a=[Pada::nipata(w)];
        probe(r,w,&[gold],None,||engine(c,vedic).derive_vakyas(&a),Some(||v.derive_vakyas(&a)));
    }
    assert!(engine(C::FrequentAction,false).derive_vakyas(&[Pada::nipata("pari")]).is_empty());
    assert!(engine(C::VedicMeterFill,false).derive_vakyas(&[Pada::nipata("pra")]).is_empty());
    let ps=engine(C::Exclusion,false).derive_vakyas(&[Pada::nipata("pari")]);
    assert!(ps.iter().any(|p|p.text()=="pari")); // retain declined optional branch
}
#[test] fn cert36_recitation(){
    let v=Vyakarana::new();
    for (r,w,c,gold) in [
        ("8.4.46","arka",C::RecitationGemination,"arkka"),
        ("8.4.46","brahmA",C::RecitationGemination,"brahmmA"),
        ("8.4.47","agni",C::RecitationGemination,"aggni"),
        ("8.4.49","karzati",C::RecitationGemination,"karzati"),
        ("8.4.50","indra",C::SakatayanaRecitation,"indra"),
        ("8.4.51","arka",C::SakalyaRecitation,"arka"),
        ("8.4.52","dAtra",C::LongVowelRecitation,"dAtra")] {
        let a=[Pada::from_text(w)];
        probe(r,w,&[gold],None,||engine(c,false).derive_vakyas(&a),Some(||v.derive_vakyas(&a)));
    }
    let ps=engine(C::RecitationGemination,false).derive_vakyas(&[Pada::from_text("arka")]);
    assert!(ps.iter().any(|p|p.text()=="arka")); // optionality, no unique invented reading
    assert!(engine(C::SakatayanaRecitation,false).derive_vakyas(&[Pada::from_text("arka")]).is_empty());
    assert!(engine(C::LongVowelRecitation,false).derive_vakyas(&[Pada::from_text("arka")]).is_empty());
}


#[test] fn cert36_context_dependencies(){
    let v=Vyakarana::new();
    let a=krdanta(&[],&d("SyE\\N",Bhvadi),K::kta);
    probe("6.1.24","solidification",&["SIna"],None,
        ||engine(C::ShyaiSolidification,false).derive_krdantas(&a),Some(||v.derive_krdantas(&a)));
    probe("6.1.24","contact quality",&["SIta"],None,
        ||engine(C::ShyaiContact,false).derive_krdantas(&a),Some(||v.derive_krdantas(&a)));
    let a=krdanta(&["prati"],&d("SyE\\N",Bhvadi),K::kta);
    probe("6.1.25","prati prefix",&["pratiSIna"],None,
        ||engine(C::ShyaiNonContact,false).derive_krdantas(&a),Some(||v.derive_krdantas(&a)));
    for (prefix,gold) in [("aBi","aBiSIna"),("ava","avaSIna")] {
        let a=krdanta(&[prefix],&d("SyE\\N",Bhvadi),K::kta);
        probe("6.1.26",prefix,&[gold],None,||engine(C::ShyaiNonContact,false).derive_krdantas(&a),
              Some(||v.derive_krdantas(&a)));
    }
    let acc=Vyakarana::builder().use_svaras(true).build();
    for (stem,gold) in [("vfza","vf/zaH"),("jana","ja/naH"),("veda","ve/daH")] {
        let a=Subanta::new(Pratipadika::basic(stem.try_into().unwrap()),Pum,Prathama,Eka);
        plain("6.1.203",stem,&[gold],||acc.derive_subantas(&a));
    }
    let a=taddhitanta("samAnatIrTa",D::yat);
    plain("6.3.87","same school",&["satIrTya"],||engine(C::SameSchool,false).derive_taddhitantas(&a));
    let a=taddhitanta("samAnodara",D::yat);
    plain("6.3.88","shared womb",&["sodarya"],||engine(C::SameWomb,false).derive_taddhitantas(&a));
}
