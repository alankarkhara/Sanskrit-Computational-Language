use crate::args::Agama as A;
use crate::args::Taddhita;
use crate::args::Taddhita::*;
use crate::args::TaddhitaArtha;
use crate::args::TaddhitaArtha::*;
use crate::core::operators as op;
use crate::core::Rule;
use crate::core::Rule::Varttika;
use crate::ganapatha as gana;
use crate::taddhita::utils::TaddhitaPrakriya;

/// Words after which `tamaw` is optional (5.2.56).
const VIMSATI_ADI: &[&str] = &["viMSati", "triMSat", "catvAriMSat", "pAYcASat"];

/// Words after which `tamaw` is required (5.2.57).
const SATADI: &[&str] = &["Sata", "sahasra", "mAsa", "arDamAsa", "saMvatsara"];

/// Words after which `tamaw` is required if they do not start with a sankhya (5.2.58).
const SASHTI_ADI: &[&str] = &["zazwi", "saptati", "aSIti", "navati"];

/// Returns whether `text` is a compound that starts with a sankhya (ekAdaSan, ...).
fn is_sankhyadi(text: &str) -> bool {
    text.len() > "daSan".len() && text.ends_with("daSan")
}

/// Shorthand for contexts that model simple one-time rules.
fn with_context_simple(
    tp: &mut TaddhitaPrakriya,
    rule: impl Into<Rule>,
    values: &[&str],
    artha: TaddhitaArtha,
    taddhita: Taddhita,
) {
    let rule = rule.into();
    tp.with_context(artha, move |tp| {
        let prati = tp.prati();
        if prati.has_text_in(values) {
            tp.try_add(rule, taddhita);
        }
    });
}

pub fn run(tp: &mut TaddhitaPrakriya) {
    tp.with_context(Nimana, |tp| {
        let prati = tp.prati();
        if prati.is_sankhya() {
            // dvimaya, ...
            tp.try_add("5.2.47", mayaw);
        }
    });

    tp.with_context(Adhika, |tp| {
        let prati = tp.prati();
        if prati.is_sankhya() {
            if prati.ends_with("daSan") {
                // ekAdaSa (Satam), dvAdaSa (Satam), ...
                tp.try_add("5.2.45", qa);
            } else if prati.ends_with("Sat") || prati.has_text("viMSati") {
                // triMSa (Satam), catvAriMSa (Satam), viMSa (Satam), ...
                tp.try_add("5.2.46", qa);
            }
        }
    });

    tp.with_context(Purana, |tp| {
        let prati = tp.prati();
        // `pUga` and `saMGa` are not sankhya by 1.1.23, but 5.2.52 lets them take `qaw`.
        let is_sankhya = prati.is_sankhya()
            || prati.has_text_in(&["katipaya", "pUga", "saMGa"])
            || prati.has_text_in(SATADI)
            || prati.has_text_in(&["tAvat", "yAvat", "etAvat"]);
        if is_sankhya {
            let i_prati = tp.i_prati;
            if prati.has_text("dvi") {
                // dvitIya
                tp.try_add("5.2.54", tIya);
            } else if prati.has_text("tri") {
                // tftIya
                tp.try_add_with("5.2.55", tIya, |p| p.set(i_prati, |t| t.set_text("tf")));
            } else if prati.has_text_in(SATADI) {
                // SatatamaH, sahasratamaH, ...
                tp.try_add("5.2.57", tamaw);
            } else if prati.has_text_in(SASHTI_ADI) {
                // zazwitamaH, saptatitamaH, ...
                tp.try_add("5.2.58", tamaw);
            } else {
                let is_nanta_asankhyadi = prati.ends_with("n") && !is_sankhyadi(&prati.text);
                if prati.has_text_in(VIMSATI_ADI) {
                    // viMSatitamaH (or viMSaH below), ...
                    tp.try_add("5.2.56", tamaw);
                }

                // ekAdaSaH, ...
                let added = tp.try_add("5.2.48", qaw);
                if added {
                    let i_prati = tp.i_prati;
                    if is_nanta_asankhyadi {
                        // paYcama, ...
                        let has_thaw = tp.p.is_chandasi() && tp.p.optionally("5.2.50", |rule, p| {
                            op::insert_before(rule, p, i_prati + 1, A::Taw);
                        });
                        if !has_thaw {
                            op::insert_before("5.2.49", tp.p, i_prati + 1, A::maw);
                        }
                    }
                    let prati = tp.p.get(i_prati).expect("present");
                    if prati.has_text_in(&["zaz", "kati", "katipaya", "catur"]) {
                        // zazWa, katiTa, katipayaTa, caturTa
                        op::insert_after("5.2.51", tp.p, i_prati, A::Tuk);
                    } else if prati.has_text_in(&["bahu", "pUga", "gaRa", "saMGa"]) {
                        // bahutiTa, pUgatiTa, ...
                        op::insert_after("5.2.52", tp.p, i_prati, A::tiTuk);
                    } else if prati.has_text_in(&["tAvat", "yAvat", "etAvat"]) {
                        // tAvatiTa, ...
                        op::insert_after("5.2.53", tp.p, i_prati, A::iTuk);
                    }
                }
            }
        }
    });

    tp.with_context(TadAsyaAstiAsmin, |tp| {
        let prati = tp.prati();
        // TODO: do these block matup?
        if prati.has_text_in(gana::VIMUKTADI) {
            tp.try_add("5.2.61", aR);
        } else if prati.has_text_in(gana::GOSHADADI) {
            tp.try_add("5.2.62", vun);
        }
    });

    tp.with_context(TatraKushala, |tp| {
        let prati = tp.prati();
        if prati.has_text("paTin") {
            tp.try_add("5.2.63", vun);
        } else if prati.has_text_in(gana::AKARSHADI) {
            tp.try_add("5.2.64", kan);
        }
    });

    with_context_simple(tp, "5.2.65", &["Dana", "hiraRya"], TatraKama, kan);
    with_context_simple(tp, "5.2.67", &["udara"], TatraAdyuna, Wak);
    with_context_simple(tp, "5.2.68", &["sasya"], TatraParijata, kan);
    with_context_simple(tp, "5.2.69", &["aMSa"], Hari, kan);
    with_context_simple(tp, "5.2.70", &["tantra"], AciraApahrta, kan);
    with_context_simple(tp, "5.2.72", &["SIta", "uzRa"], Karin, kan);
    with_context_simple(tp, "5.2.75", &["pArSva"], Anvicchati, kan);
    with_context_simple(tp, "5.2.80", &["ut", "ud", "utsU"], Unmanah, kan);

    if tp.p.artha().is_some() {
    // CERT10: the caller supplies the grammatical sense; no untyped expansion.
    tp.with_context(MatvarthaHymn, |tp| {
        if !tp.prati().text.is_empty() {
            tp.try_add("5.2.59", Ca);
        }
    });
    tp.with_context(MatvarthaChapter, |tp| {
        if !tp.prati().text.is_empty() && tp.try_add("5.2.60", Ca) {
            tp.p.optional_run_at("5.2.60", tp.i_prati + 1, op::luk);
        }
    });
    with_context_simple(tp, "5.2.66", &["keSa", "dantOzWa", "keSanaKa"], Prasita, kan);
    with_context_simple(tp, "5.2.71", &["brAhmaRa", "uzRa"], SpecificLocalName, kan);
    tp.with_context(ExcessQuantity, |tp| {
        if tp.prati().has_text("aDyArUQa") {
            let i = tp.i_prati;
            tp.try_add_with("5.2.73", kan, |p| p.set(i, |t| t.set_text("aDi")));
        }
    });
    tp.with_context(Kamita, |tp| {
        if tp.prati().has_text_in(&["anu", "aBi"]) {
            if tp.try_add("5.2.74", kan) && tp.prati().has_text("aBi") {
                tp.p.optional_run_at("5.2.74", tp.i_prati, |t| t.set_antya("I"));
            }
        }
    });
    with_context_simple(tp, "5.2.76", &["ayaHSUla"], Anvicchati, Wak);
    with_context_simple(tp, "5.2.76", &["daRqAjina"], Anvicchati, WaY);
    tp.with_context(TextAcquisitionOrdinal, |tp| {
        // Bounded structural dvi+tIya case. Preserve or delete the ordinal
        // affix, not the base or the new kan.
        if tp.prati().has_text("dvitIya") && tp.p.has(tp.i_prati, |t| t.is(tIya)) {
            if tp.try_add("5.2.77", kan) {
                tp.p.optional_run_at("5.2.77", tp.i_prati, op::luk);
            }
        }
    });
    tp.with_context(GroupLeader, |tp| {
        // A provided leadership relationship licenses the general rule.
        if !tp.prati().text.is_empty() {
            tp.try_add("5.2.78", kan);
        }
    });
    with_context_simple(tp, "5.2.79", &["SfNKala"], CamelTether, kan);
    with_context_simple(tp, "5.2.81", &["dvitIya", "caturTa", "vizapuzpa", "kASapuzpa",
        "uzRa", "SIta"], NamedDisease, kan);
    tp.with_context(NamedStapleFood, |tp| {
        if tp.prati().has_text("kulmAza") {
            tp.try_add("5.2.83", aY);
        } else if tp.prati().has_text_in(&["guqApUpa", "tilApUpa"]) {
            tp.try_add("5.2.82", kan);
        }
    });
    tp.with_context(VedicStudy, |tp| {
        if tp.prati().has_text("Candas") {
            let i = tp.i_prati;
            tp.try_add_with("5.2.84", Gan, |p| p.set(i, |t| t.set_text("Srotra")));
        }
    });
    tp.with_context(ShraddhaEaten, |tp| {
        if tp.prati().has_text("SrAdDa") {
            tp.try_add("5.2.85", ini);
            tp.try_add("5.2.85", Wan);
        }
    });
    tp.with_context(PreviouslyPerformed, |tp| {
        if tp.prati().has_text("pUrva") {
            tp.try_add("5.2.86", ini);
        } else if tp.prati().has_text_in(&["kftapUrva", "BuktapUrva"]) {
            tp.try_add("5.2.87", ini);
        }
    });
    with_context_simple(tp, "5.2.88", &["izwa", "pUrta", "nigadita", "Sruta", "aDIta",
        "upakfta", "nirAkfta"], CompletedAction, ini);
    if tp.p.is_chandasi() {
        with_context_simple(tp, "5.2.89", &["paripanTa", "paripari"], VedicOpponent, ini);
    }
    with_context_simple(tp, "5.2.90", &["anupada"], Tracker, ini);
    tp.with_context(OtherFieldTreatment, |tp| {
        if tp.prati().has_text("parakzetra") {
            let i = tp.i_prati;
            tp.try_add_with("5.2.92", Gac, |p| p.set(i, |t| t.set_text("kzetra")));
        }
    });
    with_context_simple(tp, "5.2.93", &["indra"], IndraSenseOrgan, Gac);
    with_context_simple(tp, "5.2.120", &["rUpa"], MatvarthaForm, yap);
    tp.with_context(MatvarthaAge, |tp| {
        // Structural ordinal suffix, not a bare string that resembles an ordinal.
        if tp.p.has(tp.i_prati, |t| t.is_taddhita() && [qaw, tIya, tamaw].iter().any(|&affix| t.is(affix))) {
            tp.try_add("5.2.130", ini);
        }
    });
    tp.with_context(MatvarthaWaterJoy, |tp| {
        if tp.prati().has_text_in(&["kam", "Sam"]) {
            for affix in [ba, Ba, yus, ti, tu, ta, yas] {
                tp.try_add("5.2.138", affix);
            }
        }
    });
    with_context_simple(tp, "5.2.140", &["aham", "SuBam"], MatvarthaPrideAuspiciousness, yus);

    // Conditions that depend on the intended referent cannot be inferred from spelling.
    // These contexts deliberately require the caller to supply the meaning.
    with_context_simple(tp, "5.2.113", &["danta", "SiKA"], MatvarthaName, valac);
    tp.with_context(MatvarthaName, |tp| {
        // Named lexical derivations explicitly listed in 5.2.114.
        if tp.prati().has_text_in(&["SfNga", "mala"]) {
            tp.try_add("5.2.114", inac);
        }
    });
    tp.with_context(MatvarthaName, |tp| {
        if tp.prati().ends_with("man") || tp.prati().ends_with("ma") {
            tp.try_add("5.2.137", ini);
        }
    });
    tp.with_context(MatvarthaDisease, |tp| {
        if tp.prati().has_text_in(&["vAta", "atisAra"]) {
            let i = tp.i_prati;
            if tp.try_add("5.2.129", ini) {
                op::insert_after("5.2.129", tp.p, i, A::kuk);
            }
        } else if tp.prati().has_text_in(&["kuzWa", "kilAsa"]) {
            tp.try_add("5.2.128", ini);
        }
    });
    with_context_simple(tp, "5.2.133", &["hasta"], MatvarthaSpecies, ini);
    with_context_simple(tp, "5.2.134", &["varRa"], MatvarthaStudent, ini);
    with_context_simple(tp, "5.2.135", &["puzkara", "padma", "utpala", "tamAla", "kumuda",
        "naqa", "kapitTa", "bisa", "mfRAla", "kardama", "SAlUka", "karIza",
        "SirIza", "yavAsa", "pravAsa", "hiraRya"], MatvarthaPlace, ini);
    with_context_simple(tp, "5.2.126", &["sva"], MatvarthaSovereignty, Amin);
    tp.with_context(MatvarthaReproachfulSpeech, |tp| {
        if tp.prati().has_text("vAc") {
            tp.try_add("5.2.125", Alac);
            tp.try_add("5.2.125", Awac);
        }
    });

    }
    // sAkzin, ...
    with_context_simple(tp, "5.2.91", &["sAkzAt"], Drashtari, ini);

    tp.with_context(TadAsyaAstiAsmin, |tp| {
        // 5.2.118–119: obligatory WaY, in the licensed possessive sense.
        let prati = tp.prati();
        if prati.has_antya('a') && (prati.text.starts_with("eka") || prati.text.starts_with("go"))
            && prati.has_text_in(&["ekaSata", "ekasahasra", "goSata", "gosahasra"]) {
            tp.try_add("5.2.118", WaY);
            return;
        }
        if prati.has_text_in(&["nizkaSata", "nizkasahasra"]) {
            tp.try_add("5.2.119", WaY);
            return;
        }
        // The lexical exceptions precede the general -a stem alternative.
        if ["Darma", "SIla", "varRa"].iter().any(|end| prati.text.len() > end.len() && prati.ends_with(end)) {
            tp.try_add("5.2.132", ini);
            return;
        }
        if prati.has_text_in(&["suKa", "duHKa"]) {
            tp.try_add("5.2.131", ini);
            return;
        }
        if prati.has_text_in(&["bala", "utsAha", "udBAva", "udvAsa", "udvAma", "pUga",
            "mUla", "daMSa", "kula", "AyAma", "vyAyAma", "upayAma", "Aroha", "avaroha",
            "pariRAha", "yudDa"]) {
            tp.try_add("5.2.136", ini);
            tp.try_add("5.2.136", matup);
            // Retain separately licensed valac (5.2.112 v1).
            if tp.taddhita == Wan { return; }
        }
        // Verified members of vrIhyAdi. The commentary distinguishes the two restricted subsets.
        let prati = tp.prati();
        if prati.has_text_in(&["SiKA", "meKalA", "saMjYA", "balAkA", "mAlA", "vIRA",
            "vaqavA", "azwakA", "patAkA", "karman", "carman", "haMsA"]) {
            tp.try_add("5.2.116", ini);
            if tp.taddhita == Wan { return; }
        } else if prati.has_text_in(&["yavaKada", "kumArI", "nO"]) {
            tp.try_add("5.2.116", Wan);
            if tp.taddhita == ini { return; }
        } else if prati.has_text_in(&["vrIhi", "mAyA", "SAli"]) {
            tp.try_add("5.2.116", ini);
            tp.try_add("5.2.116", Wan);
        }
        if tp.p.is_chandasi() && tp.prati().has_text_in(&["azwrA", "meKalA"]) {
            tp.try_add("5.2.122", vini);
        }
        let prati = tp.prati();
        if prati.has_text("kARqa") {
            tp.try_add("5.2.111", Iran);
        } else if prati.has_text("aRqa") {
            tp.try_add("5.2.111", Irac);
        } else if prati.has_text("vAc") {
            tp.try_add("5.2.124", gmini);
        } else if prati.has_text_in(&["arSas", "uras"]) {
            tp.try_add("5.2.127", ac);
        } else if prati.has_text_in(&["tundi", "vali", "vawi"]) {
            tp.try_add("5.2.139", Ba);
        }

        // tapasvin, sahasrin
        // (This is before the rules below so that they do not take `ini` first.)
        let prati = tp.prati();
        if prati.has_text("tapas") {
            tp.try_add("5.2.102", vini);
        } else if prati.has_text("sahasra") {
            tp.try_add("5.2.102", ini);
        }

        // sEkata, SArkara, sikatila, Sarkarila, and sikatA, SarkarA with lup.
        if tp.prati().has_text_in(&["sikatA", "SarkarA"]) {
            let i_prati = tp.i_prati;
            let added = tp.try_add("5.2.104", aR)
                || tp.try_add("5.2.105", ilac)
                || tp.try_add("5.2.94", matup);
            if added {
                // 5.2.105: lup of the pratyaya (optional, so it may also stay).
                // TODO: restrict this to a name of a place (`deSe`).
                tp.p.optional_run_at("5.2.105", i_prati + 1, op::lup);
            }
        }

        // dantura
        // `unnata` ("projecting") describes the word, not the taddhita artha, so it is not checked.
        if tp.prati().has_text("danta") {
            tp.try_add("5.2.106", urac);
        }

        // tApasa, sAhasra
        if tp.prati().has_text_in(&["tapas", "sahasra"]) {
            tp.try_add("5.2.103", aR);
        }

        // jyOtsna, ...
        if tp.prati().has_text_in(gana::JYOTSNADI) {
            tp.try_add(Varttika("5.2.103.1"), aR);
        }

        let prati = tp.prati();
        if prati.has_text_in(gana::RASADI) {
            tp.try_add("5.2.95", matup);
        } else if prati.has_antya('A') {
            tp.optional_try_add("5.2.96", lac);
        } else if prati.has_text_in(gana::SIDHMADI) {
            tp.optional_try_add("5.2.97", lac);
        } else if prati.has_text_in(&["vatsa", "aMsa"]) {
            tp.optional_try_add("5.2.98", lac);
        } else if prati.has_text("Pena") {
            let code = "5.2.99";
            tp.try_add(code, lac);
            tp.try_add(code, ilac);
        } else if prati.has_text_in(gana::LOMADI)
            || prati.has_text_in(gana::PAMADI)
            || prati.has_text_in(gana::PICCHADI)
        {
            let sub = if prati.has_text_in(gana::LOMADI) {
                Sa
            } else if prati.has_text_in(gana::PAMADI) {
                na
            } else {
                ilac
            };
            tp.try_add("5.2.100", sub);
        } else if prati.has_text_in(&["rajas", "kfzi", "Asuti", "parizad"]) {
            // rajasvala, ...
            tp.try_add("5.2.112", valac);
        } else if prati.has_text_in(gana::TUNDADI) {
            let code = "5.2.117";
            tp.optional_try_add(code, ini);
            tp.optional_try_add(code, Wan);
            tp.optional_try_add(code, ilac);
        } else if prati.has_antya('a') {
            let code = "5.2.115";
            tp.optional_try_add(code, ini);
            tp.optional_try_add(code, Wan);
        }

        // prAjYa, SrAdDa, Arca
        if tp.prati().has_text_in(&["prajYA", "SradDA", "arcA"]) {
            tp.try_add("5.2.101", Ra);
        }

        // Uzara, suzira, muzkara, maDura
        if tp.prati().has_text_in(&["Uza", "suzi", "muzka", "maDu"]) {
            tp.try_add("5.2.107", ra);
        }

        // dyuma, druma
        if tp.prati().has_text_in(&["dyu", "dru"]) {
            tp.try_add("5.2.108", ma);
        }

        // gARqIva, ajagava
        // TODO: restrict this to names (`saMjYAyAm`).
        if tp.prati().has_text_in(&["gARqI", "ajaga"]) {
            tp.try_add("5.2.110", va);
        }

        // keSava, ...
        if tp.prati().has_text("keSa") {
            tp.optional_try_add("5.2.109", va);
        }

        // BrAtfvala, ...
        tp.try_add(Varttika("5.2.112.1"), valac);

        let prati = tp.prati();
        if prati.ends_with("as") || prati.has_text_in(&["mAyA", "meDA", "sraj"]) {
            tp.try_add("5.2.121", vini);
        } else if prati.has_text("UrRA") {
            tp.try_add("5.2.123", yus);
        }

        // Base case.
        tp.try_add("5.2.94", matup);
    });
}
