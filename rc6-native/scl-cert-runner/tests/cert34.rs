// CERT34: source-scoped native operation tests. No typed-fixture trace injection.
use test_utils::*;
use vidyut_prakriya::{Prakriya, SclContext, Vyakarana};
use vidyut_prakriya::args::{Linga::*, Vibhakti::*, Vacana::*, Lakara::*, Prayoga, Purusha, Subanta, Tinanta};

fn engine(context: SclContext, vedic: bool) -> Vyakarana {
    Vyakarana::builder().is_chandasi(vedic).scl_context(context).build()
}

fn witness(ps: &[Prakriya], rule: &str, expected_term: &str) {
    let mut found = false;
    for p in ps {
        for step in p.history() {
            if step.rule().code() == rule && step.result().iter().any(|t| t.text() == expected_term) {
                found = true;
                println!("CERT34_WITNESS {}", serde_json::json!({
                    "rule": rule, "surface": p.text(), "terms": step.result().iter().map(|t| t.text()).collect::<Vec<_>>()
                }));
            }
        }
    }
    assert!(found, "expected native operation {rule} -> {expected_term}; got {:?}", ps.iter().map(|p|p.text()).collect::<Vec<_>>());
}
fn exclude(ps: &[Prakriya], rule: &str) {
    assert!(!ps.is_empty());
    assert!(ps.iter().all(|p|p.history().iter().all(|s|s.rule().code()!=rule)));
}
fn verb(v: &Vyakarana, base: &str) -> Vec<Prakriya> {
    v.derive_tinantas(&Tinanta::new(kyac(phit(base)), Prayoga::Kartari, Lat, Purusha::Prathama, Eka))
}
#[test]
fn cert34_7_1_51() {
    use SclContext::*;
    for (base,ctx,term,surface) in [
        ("aSva",AtmaPritiMaituna,"aSvas","aSvasyati"),
        ("vfza",AtmaPritiMaituna,"vfzas","vfzasyati"),
        ("kzIra",AtmaPritiLalasa,"kzIras","kzIrasyati"),
        ("lavaRa",AtmaPritiLalasa,"lavaRas","lavaRasyati"),
    ] {
        let ps = verb(&engine(ctx,false),base);
        witness(&ps,"7.1.51",term);
        assert!(ps.iter().any(|p|p.text()==surface));
        exclude(&verb(&engine(Unspecified,false),base),"7.1.51");
        let wrong = if ctx == AtmaPritiMaituna { AtmaPritiLalasa } else { AtmaPritiMaituna };
        exclude(&verb(&engine(wrong,false),base),"7.1.51");
    }
    exclude(&verb(&engine(AtmaPritiMaituna,false),"putra"),"7.1.51");
}
#[test]
fn cert34_7_1_57() {
    use SclContext::*;
    let a=Subanta::new(phit("go"),Pum,Sasthi,Bahu);
    let ps=engine(RgvedaVerseFinal,true).derive_subantas(&a);
    witness(&ps,"7.1.57","nAm");
    assert_has_results(ps,&["gonAm","gavAm"]);
    exclude(&engine(Unspecified,true).derive_subantas(&a),"7.1.57");
    exclude(&engine(RgvedaVerseFinal,false).derive_subantas(&a),"7.1.57");
    let b=Subanta::new(phit("go"),Pum,Dvitiya,Bahu);
    exclude(&engine(RgvedaVerseFinal,true).derive_subantas(&b),"7.1.57");
}
#[test]
fn cert34_7_4_38() {
    use SclContext::*;
    for (base,term) in [("deva","devA"),("sumna","sumnA")] {
        witness(&verb(&engine(KathakaYajus,true),base),"7.4.38",term);
        exclude(&verb(&engine(Unspecified,true),base),"7.4.38");
        exclude(&verb(&engine(KathakaYajus,false),base),"7.4.38");
        exclude(&verb(&engine(RgvedaRc,true),base),"7.4.38");
    }
}
#[test]
fn cert34_7_4_39() {
    use SclContext::*;
    for (base,term) in [("kavi","kav"),("aDvara","aDvar"),("pftanA","pftan")] {
        witness(&verb(&engine(RgvedaRc,true),base),"7.4.39",term);
        exclude(&verb(&engine(Unspecified,true),base),"7.4.39");
        exclude(&verb(&engine(RgvedaRc,false),base),"7.4.39");
        exclude(&verb(&engine(KathakaYajus,true),base),"7.4.39");
    }
}
