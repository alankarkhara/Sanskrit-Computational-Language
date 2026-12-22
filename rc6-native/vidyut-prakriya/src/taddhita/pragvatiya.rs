/*!
Implements the taddhita rules in the "prAg vatez Wan" section of pada 5.1.

(5.1.18 - 5.1.114)
*/
use crate::args::Agama as A;
use crate::args::Taddhita;
use crate::args::TaddhitaArtha::*;
use crate::core::{Rule, Term};
use crate::ganapatha as gana;
use crate::it_samjna;
use crate::taddhita::utils::TaddhitaPrakriya;
use crate::Rule::Varttika;

fn try_base_cases(tp: &mut TaddhitaPrakriya, code: impl Into<Rule>) {
    use Taddhita as P;
    if tp.try_add("5.1.18", P::WaY) { tp.p.step(code); }
}

/// The stems of 5.1.41, which 5.1.42 and 5.1.43 take with the same pratyayas.
const BHUMI_STEMS: [&str; 2] = ["sarvaBUmi", "pfTivI"];

/// Adds `aR` after `sarvaBUmi` (sArvaBOma) or `aY` after `pfTivI` (pArTiva) by `code`, in the
/// sense of `code`.
fn try_bhumi_rule(tp: &mut TaddhitaPrakriya, code: &'static str) {
    use Taddhita as P;
    let prati = tp.prati();
    if prati.has_text_in(&BHUMI_STEMS) {
        let sub = if prati.has_text("sarvaBUmi") {
            P::aR
        } else {
            P::aY
        };
        tp.try_add(code, sub);
    }
}

fn is_parimana(t: &Term) -> bool {
    t.has_text_in(&["prasTa", "kuqava"])
}

fn is_kala(t: &Term) -> bool {
    t.has_text_in(&["mAsa", "arDamAsa", "saMvatsara", "ahan"])
}

/// Overrides WaY (5.1.18) up to 5.1.63 inclusive.
fn try_base_cases_arhiya(tp: &mut TaddhitaPrakriya, code: &'static str) {
    tp.p.debug("try_base_cases_arhiya");
    let had_affix = tp.has_taddhita;
    use Taddhita as P;
    let prati = tp.prati();

    let dvigu=tp.p.has_tag(crate::core::PrakriyaTag::Dvigu);
    let explicit=tp.p.has_artha(crate::args::Artha::Taddhita(NonNamedPurchase));
    let end=tp.p.get(tp.i_prati).map(|t| t.text.clone()).unwrap_or_default();
    if explicit && dvigu && end=="viMSatika" {
        tp.try_add("5.1.32",P::Ka);
    } else if explicit && dvigu && end=="KArI" {
        tp.try_add("5.1.33",P::Ikan);
    } else if explicit && dvigu && matches!(end.as_str(),"paRa"|"pAda"|"mAza"|"Sata") {
        tp.try_add("5.1.34",P::yat);
    } else if explicit && dvigu && end=="SARa" {
        let code=if prati.text.starts_with("dvi") || prati.text.starts_with("tri") {"5.1.36"} else {"5.1.35"};
        tp.try_add(code,P::yat);
        if code=="5.1.36" { tp.try_add(code,P::aR); }
        if tp.try_add("5.1.35",P::WaY) { tp.p.run_at("5.1.35",tp.i_prati+1,crate::core::operators::luk); }
    } else if explicit && dvigu {
        let code=match end.as_str() {"kArzApaRa"|"sahasra"=>"5.1.29","nizka" if prati.text.starts_with("dvi")||prati.text.starts_with("tri")=>"5.1.30","bista" if prati.text.starts_with("dvi")||prati.text.starts_with("tri")=>"5.1.31",_=>"5.1.28"};
        if code=="5.1.28" && tp.try_add(code,P::WaY) {tp.p.run_at(code,tp.i_prati+1,crate::core::operators::luk);}
        if code!="5.1.28" {
            let suffix=if end=="sahasra" {P::aR} else {P::WaY};
            if tp.try_add(code,suffix) {
                tp.p.optional_run_at(code,tp.i_prati+1,crate::core::operators::luk);
            }
        }
    } else if prati.has_text_in(gana::NISHKADI) && !prati.is_samasa() && !prati.is_sankhya() {
        // nEzkika
        tp.try_add("5.1.20", P::Wak);
    } else if prati.has_text_in(&["SatamAna", "viMSatika", "sahasra", "vasana"]) {
        tp.optional_try_add("5.1.27", P::aR);
    } else if prati.is_sankhya() && !prati.has_suffix_in(&["ti", "wi", "Sat"]) {
        if prati.has_text("Sata") && !prati.is_samasa() {
            // Satika, Satya
            let code = "5.1.21";
            tp.try_add(code, P::Wan);
            tp.try_add(code, P::yat);
        } else if prati.is(P::vatup) {
            let i_prati = tp.i_prati;
            // tAvatika
            tp.optional_try_add_with("5.1.23", P::kan, |p| {
                p.insert_after(i_prati, A::iw);
                it_samjna::run(p, i_prati + 1).expect("ok");
            });
        }
        // Sataka
        tp.try_add("5.1.22", P::kan);
    } else if prati.has_text_in(&["viMSati", "triMSat"]) {
        tp.try_add("5.1.24", P::qvun);
    } else if prati.has_text("kaMsa") {
        // kaMsika
        tp.try_add("5.1.25", P::wiWan);
    } else if prati.has_text("SUrpa") {
        tp.optional_try_add("5.1.26", P::aY);
    } else if prati.has_text("KArI") {
        // KArIka
        tp.try_add(Varttika("5.1.33.1"), P::Ikan);
    } else if prati.has_text_in(&["dviSARa", "triSARa"]) {
        let code = "5.1.36";
        tp.try_add(code, P::yat);
        tp.try_add(code, P::aR);
    } else if !prati.has_text("gopucCa") && !prati.is_sankhya() && !is_parimana(prati) {
        // Base case
        tp.try_add("5.1.19", P::Wak);
    }

    if !tp.had_match {
        // The fallback already records the governing semantic rule.
        try_base_cases(tp, code);
    } else if !had_affix && tp.has_taddhita {
        tp.p.step(code);
    }
}

pub fn run(tp: &mut TaddhitaPrakriya) {
    use Taddhita::*;

    if tp.p.artha().is_some() {
        tp.with_context(NonfutureYearDuration,|tp| {
            if tp.prati().has_text_in(&["dvivarza","trivarza"]) {
                tp.try_add("5.1.80",WaY);
            }
        });
        tp.with_context(HalfMeasurePurchase,|tp| {
            if tp.prati().has_text_in(&["arDadroRa","arDakuqava","arDaprasTa","arDakaMsa"]) {
                tp.try_add("5.1.37",WaY);
            }
        });
    }

    if tp.p.artha().is_some() {
        tp.with_context(ConventionalNumeral, |tp| {
            if tp.prati().has_text("paYcan") {
                let i=tp.i_prati;
                if tp.try_add("5.1.59",ti) {
                    // 5.1.59 prescribes the irregular lexical form as nipatana.
                    // Keep the underlying affix but realize the fused stem.
                    tp.p.run("5.1.59",|p| {
                        p.set(i,crate::core::operators::text("paNkti"));
                        p.set(i+1,crate::core::operators::text(""));
                    });
                }
            }
        });
        tp.with_context(NamedBrahmanaMeasure, |tp| {
            if tp.prati().has_text_in(&["triMSat","catvAriMSat"]) {
                tp.try_add("5.1.62",qaR);
            }
        });
    }
    if tp.p.artha().is_some(){tp.with_context(NonNamedPurchase, |tp| {try_base_cases_arhiya(tp,"5.1.37");});}
    tp.with_context(TenaKritam, |tp| {
        try_base_cases_arhiya(tp, "5.1.37");
    });

    tp.with_context(TasyaNimittamSamyogotpattau, |tp| {
        let prati = tp.prati();
        if tp.p.artha().is_some() && (prati.has_text("go") || (prati.num_vowels()==2 && !prati.is_sankhya() && !is_parimana(prati) && !prati.has_text_in(&["aSva","aSman","gaRa","UrRA","umA","vasu","varza","BaNga","putra"]))) {
            tp.try_add("5.1.39",yat);
        } else if prati.has_text("putra") {
            // putrya, putrIya
            let code = "5.1.40";
            tp.try_add(code, yat);
            tp.try_add(code, Ca);
        } else if prati.has_text_in(&BHUMI_STEMS) {
            try_bhumi_rule(tp, "5.1.41");
        } else {
            if prati.has_text("sannipAta") {
                tp.p.step(Varttika("5.1.38.2"));
            }
            try_base_cases_arhiya(tp, "5.1.38");
        }
    });

    tp.with_context(TasyaIshvara, |tp| {
        try_bhumi_rule(tp, "5.1.42");
    });

    tp.with_context(TatraVidita, |tp| {
        try_bhumi_rule(tp, "5.1.43");
        if tp.prati().has_text_in(&["loka", "sarvaloka"]) {
            // lOkika, sArvalOkika
            tp.try_add("5.1.44", WaY);
        }
    });

    tp.with_context(TasyaVapa, |tp| {
        let prati = tp.prati();
        if prati.has_text("pAtra") {
            tp.try_add("5.1.46", zWan);
        } else {
            try_base_cases_arhiya(tp, "5.1.45")
        }
    });

    tp.with_context(TadAsminVrddhiAyaLabhaSulkaUpada, |tp| {
        let prati = tp.prati();
        if tp.p.artha().is_some() && prati.has_text_in(&["arDa","dvitIya","tftIya","paYcama","saptama"]) {
            tp.try_add("5.1.48",Wan);
        } else if prati.has_text("BAga") {
            let code = "5.1.49";
            tp.try_add(code, Wan);
            tp.try_add(code, yat);
        } else {
            try_base_cases_arhiya(tp, "5.1.47")
        }
    });

    tp.with_context(TadDharatiVahatiAvahati, |tp| {
        let prati = tp.prati();
        if prati.has_text_in(&["vasna", "dravya"]) {
            // vasnika, dravyaka
            let t = if prati.has_text("vasna") { Wan } else { kan };
            tp.try_add("5.1.51", t);
        } else if prati.has_text_in(gana::VAMSHADI) || (prati.is_samasa()
            && prati.ends_with("BAra")
            && prati.text.strip_suffix("BAra").is_some_and(|stem| gana::VAMSHADI.items().contains(&stem))) {
            // 5.1.50 restricts the load compound or base to the vaMSAdi class.
            tp.try_add("5.1.50", Wak);
        }
    });

    tp.with_context(SambhavatiAharatiPacati, |tp| {
        let prati = tp.prati();
        if tp.p.artha().is_some() && tp.p.has_tag(crate::core::PrakriyaTag::Dvigu) {
            let end=tp.p.terms().iter().rev().find(|t|t.is_pratipadika()).map(|t|t.text.as_str()).unwrap_or("");
            if matches!(end,"AQaka"|"Acita"|"pAtra") {
                tp.try_add("5.1.54",zWan);tp.try_add("5.1.54",Ka);return;
            } else if end=="kulija" {
                tp.try_add("5.1.55",zWan);tp.try_add("5.1.55",Ka);
                if tp.try_add("5.1.55",WaY){tp.p.optional_run_at("5.1.55",tp.i_prati+1,crate::core::operators::luk);}
                return;
            }
        }
        if prati.has_text_in(&["AQaka", "Acita", "pAtra"]) {
            tp.optional_try_add("5.1.53", Ka);
        }
        // prAsTika, ...
        try_base_cases_arhiya(tp, "5.1.52")
    });

    if tp.p.artha().is_some() {
        tp.with_context(SharePriceWage, |tp| {try_base_cases_arhiya(tp,"5.1.56");});
        tp.with_context(NumberGroupStudy, |tp| { if tp.prati().is_sankhya(){try_base_cases_arhiya(tp,"5.1.58");} });
        tp.with_context(NumberClass, |tp| {
            if tp.prati().has_text_in(&["paYcan","daSan"]) {
                tp.try_add("5.1.60",qati);
                tp.try_add("5.1.60",kan);
            } else if tp.p.is_chandasi() && tp.prati().has_text("saptan"){tp.try_add("5.1.61",aY);}
        });
    }
    tp.with_context(TadAsyaParimanam, |tp| {
        try_base_cases_arhiya(tp, "5.1.57");
    });

    tp.with_context(TadArhati, |tp| {
        let prati = tp.prati();
        if prati.has_text_in(gana::CHEDADI) {
            // CEdika, ...
            try_base_cases_arhiya(tp, "5.1.64");
        } else if prati.has_text("SIrSacCeda") {
            // SERSacCedika, SIrSacCedya
            let code = "5.1.65";
            tp.try_add(code, yat);
            try_base_cases_arhiya(tp, code);
        } else if prati.has_text_in(gana::DANDADI) {
            // daRqya, ...
            tp.try_add("5.1.66", yat);
        } else if prati.has_text("pAtra") {
            let code = "5.1.68";
            tp.try_add(code, yat);
            tp.try_add(code, Gan);
        } else if prati.has_text_in(&["kaqaNkara", "dakziRA"]) {
            let code = "5.1.69";
            tp.try_add(code, yat);
            tp.try_add(code, Ca);
        } else if prati.has_text("sTAlIbila") {
            let code = "5.1.70";
            tp.try_add(code, yat);
            tp.try_add(code, Ca);
        } else if prati.has_text_in(&["yajYa", "ftvij"]) {
            let t = if prati.has_text("yajYa") { Ga } else { KaY };
            tp.try_add("5.1.71", t);
        } else if tp.p.is_chandasi() {
            // udakya, ...
            tp.try_add("5.1.67", yat);
        } else {
            try_base_cases_arhiya(tp, "5.1.63");
        }
    });

    tp.with_context(TadVartayati, |tp| {
        let prati = tp.prati();
        if prati.has_text_in(&["pArAyaRa", "turAyaRa", "cAndrAyaRa"]) {
            try_base_cases(tp, "5.1.72");
        }
    });

    tp.with_context(Apanna, |tp| {
        let prati = tp.prati();
        if prati.has_text("saMSaya") {
            try_base_cases(tp, "5.1.73");
        }
    });

    fn try_uttarapatha_rules(tp: &mut TaddhitaPrakriya) {
        let prati = tp.prati();
        if prati.has_text("uttarapaTa") {
            // OttarapaTika
            try_base_cases(tp, "5.1.77");
        } else if prati.has_text_in(&["vAripaTa", "jaNgalapaTa", "sTalapaTa", "kAntArapaTa"]) {
            // vAripaTika, ...
            try_base_cases(tp, Varttika("5.1.77.1"));
        } else if prati.has_text_in(&["ajapaTa", "SaNkupaTa"]) {
            // AjapaTika, ...
            try_base_cases(tp, Varttika("5.1.77.2"));
        }
    }

    tp.with_context(Gacchati, |tp| {
        let i_prati = tp.i_prati;
        let prati = tp.prati();
        if prati.has_text("yojana") {
            tp.try_add("5.1.74", WaY);
        } else if prati.has_text("paTin") {
            tp.try_add("5.1.75", zkan);
            tp.try_add_with("5.1.76", Ra, |p| p.set(i_prati, |t| t.set_text("panTa")));
        } else {
            try_uttarapatha_rules(tp);
        }
    });

    tp.with_context(AbhigamanamArhati, |tp| {
        let prati = tp.prati();
        if prati.has_text_in(&["kroSaSata", "yojanaSata"]) {
            tp.try_add(Varttika("5.1.74.1"), WaY);
        }
    });

    if tp.prati().has_text("sTalapaTa") {
        // sTAlapaTa
        tp.try_add(Varttika("5.1.77.3"), aR);
    }

    tp.with_context(Ahrtam, try_uttarapatha_rules);

    fn time_compound(tp:&mut TaddhitaPrakriya)->bool {
        if tp.p.artha().is_none(){return false;}
        let end=tp.p.get(tp.i_prati).map(|t|t.text.clone()).unwrap_or_default();
        let dvigu=tp.p.has_tag(crate::core::PrakriyaTag::Dvigu);
        let rule=if tp.p.is_chandasi() && tp.prati().ends_with("vatsara") {
            if tp.prati().has_text_in(&["saMvatsara","parivatsara"]) {"5.1.92"} else {"5.1.91"}
        } else if dvigu && end=="samA" {"5.1.86"}
          else if dvigu && matches!(end.as_str(),"rAtri"|"rAtra"|"ahan"|"aha"|"saMvatsara") {"5.1.87"}
          else if dvigu && end=="varza" {"5.1.88"}
          else {return false;};
        if rule=="5.1.91" || rule=="5.1.92" {tp.try_add(rule,Ca); if rule=="5.1.92" {tp.try_add(rule,Ka);} }
        else {
            if tp.try_add(rule,Ka) || tp.try_add(rule,WaY) {
                if rule=="5.1.88" {tp.p.optional_run_at(rule,tp.i_prati+1,crate::core::operators::luk);}
            }
        }
        true
    }
    tp.with_context(TenaNirvrttam, |tp| {
        if time_compound(tp){return;}

        if is_kala(tp.prati()) {
            try_base_cases(tp, "5.1.79");
        }
    });

    tp.with_context(TamAdhisteBhrtoBhutoBhavi, |tp| {
        if time_compound(tp){return;}

        let prati = tp.prati();
        if prati.has_text("samA") {
            // samIna
            tp.try_add("5.1.85", Ka);
        } else if is_kala(prati) {
            try_base_cases(tp, "5.1.80");
        }
    });

    tp.with_context(Vayasi, |tp| {
        if tp.p.artha().is_some() && (tp.prati().has_text("zaRmAsa") || (tp.p.has_tag(crate::core::PrakriyaTag::Dvigu) && tp.prati().ends_with("mAsa"))) {
            if tp.prati().has_text("zaRmAsa"){tp.try_add("5.1.83",Rya);tp.try_add("5.1.83",WaY);}
            tp.try_add("5.1.82",yap);
        } else if tp.prati().has_text("mAsa") {
            // mAsya, mAsIna
            let code = "5.1.81";
            tp.try_add(code, yat);
            tp.try_add(code, KaY);
        }
    });

    if tp.p.artha().is_some() {
        tp.with_context(NonAgeDuration, |tp| {if tp.prati().has_text("zaRmAsa"){tp.try_add("5.1.84",Wan);tp.try_add("5.1.84",Rya);} });
        tp.with_context(SentientYearDuration, |tp| {
            if tp.p.has_tag(crate::core::PrakriyaTag::Dvigu) && tp.prati().ends_with("varza") {
                if tp.try_add("5.1.89",WaY)||tp.try_add("5.1.89",Ka){tp.p.run_at("5.1.89",tp.i_prati+1,crate::core::operators::luk);}
            }
        });
        tp.with_context(SixtyNightGrain, |tp| {
            if tp.prati().has_text("zazwirAtra") && tp.p.has_tag(crate::core::PrakriyaTag::Dvigu) {
                let start=tp.p.terms()[..=tp.i_prati].iter().position(|t|t.is_sup()).map(|i|i+1).unwrap_or(tp.i_prati);
                let end=tp.i_prati;
                if tp.try_add("5.1.90",kan){tp.p.run("5.1.90", |p| {for i in start..=end {p.set(i,crate::core::operators::lopa);}});}
            }
        });
        for (ctx,rule) in [(TimeFeasibility,"5.1.93"),(StudyDuration,"5.1.94")] {
            tp.with_context(ctx, |tp| {if is_kala(tp.prati()) && tp.try_add(rule,WaY) {tp.p.step("5.1.78");} });
        }
        tp.with_context(SacrificeFee, |tp| {if tp.prati().has_text_in(&["agnizwoma","vAjapeya","rAjasUya"]) {tp.try_add("5.1.95",WaY);} });
        tp.with_context(GivenOrDoneAt, |tp| {
            if tp.prati().has_text_in(&["vyuzwa","nitya","nizkramaRa","praveSana","tIrTa","samBrama","AstaraRa","saMgrAma","saMGAta","agnipada","pIlumUla","pravAsa","upasaMkramaRa"]) {tp.try_add("5.1.97",aR);}
            else if is_kala(tp.prati()) || tp.prati().has_text_in(&["agnizwoma","vAjapeya","rAjasUya"]) {tp.try_add("5.1.96",WaY);}
        });
        tp.with_context(GivenOrDoneBy, |tp| {
            if tp.prati().has_text("yaTAkaTAca"){tp.try_add("5.1.98",Ra);}
            else if tp.prati().has_text("hasta"){tp.try_add("5.1.98",yat);}
        });
        tp.with_context(EnhancementInstrument, |tp| {
            if tp.prati().has_text_in(&["karman","veza"]){tp.try_add("5.1.100",yat);}
            else {tp.try_add("5.1.99",WaY);}
        });
        tp.with_context(CapacityFor, |tp| {
            if tp.prati().has_text("yoga"){tp.try_add("5.1.102",yat);tp.try_add("5.1.102",WaY);}
            else if tp.prati().has_text_in(&["saMtApa","sannAha","saMgrAma","saMyoga","saMparAya","saMpeza","nizpeza","nisarga","asarga","visarga","upasarga","upavAsa","pravAsa","saMGAta","saMmodana"]){tp.try_add("5.1.101",WaY);}
        });
        tp.with_context(BowCapability, |tp| {if tp.prati().has_text("karman"){tp.try_add("5.1.103",ukaY);} });
        tp.with_context(DueTime, |tp| {
            if tp.prati().has_text("samaya"){tp.try_add("5.1.104",WaY);}
            else if tp.prati().has_text("ftu"){tp.try_add("5.1.105",aR);}
            else if tp.prati().has_text("kAla"){tp.try_add("5.1.107",yat);}
        });
        tp.with_context(ProlongedTime, |tp| {if tp.prati().has_text("kAla"){tp.try_add("5.1.108",WaY);} });
        tp.with_context(PurposeChurnOrStaff, |tp| {if tp.prati().has_text_in(&["viSAKA","azAQA"]){tp.try_add("5.1.110",aR);} });
        tp.with_context(Purpose, |tp| {
            if tp.prati().has_text_in(&["anupravacana","utTApana","praveSana","anupraveSana","upasTApana","saMveSana","anuveSana","anuvacana","anuvAdana","anuvAsana","AramBaRa","ArohaRa","prarohaRa","anvArohaRa"]){tp.try_add("5.1.111",Ca);}
            else if tp.prati().ends_with("samApana") && tp.prati().is_samasa(){tp.try_add("5.1.112",Ca);}
            else if !tp.prati().has_text("ekAgAra"){tp.try_add("5.1.109",WaY);}
        });
        tp.with_context(SingleHouseThief, |tp| {if tp.prati().has_text("ekAgAra"){tp.try_add("5.1.113",Wak);} });
        tp.with_context(SimultaneousOnsetEnd, |tp| {
            if tp.prati().has_text("samAnakAla"){let i=tp.i_prati;tp.try_add_with("5.1.114",Wak,|p|p.set(i,|t|t.set_text("AkAla")));}
        });
    }
    let prati = tp.prati();
    if prati.has_text("ftu") {
        tp.try_add("5.1.105", aR);
        tp.try_add("5.1.106", Gas);
    }
}
