/*!
Implements the taddhita rules in the "prAg ivAt kaH" section of pada 5.3, as well as some rules
immediately before it.

(5.3.27 - 5.3.95)
*/
use crate::args::Taddhita::*;
use crate::args::BaseKrt;
use crate::args::TaddhitaArtha::*;
use crate::core::operators as op;
use crate::core::Prakriya;
use crate::core::Tag;
use crate::taddhita::utils::TaddhitaPrakriya;

fn try_base_cases(tp: &mut TaddhitaPrakriya, rule: &'static str) {
    let prati = tp.prati();
    // Only record the semantic license after the selected affix is attached.
    let applied = if prati.is_avyaya() && prati.has_antya('k') && tp.i_prati == 0 {
        // 5.3.71 places akac before the final vowel (Ti); 5.3.72
        // changes the final k of the original indeclinable to d.
        let base = prati.text.clone();
        let pos = base.rfind(|c: char| "aAiIuUfFxXeEoO".contains(c));
        if let Some(pos) = pos {
            if tp.try_add("5.3.71", akac) {
                let tail = &base[pos..base.len()-1];
                // Represent the infixed affix and displaced Ti as a single
                // terminal term, retaining the original affix identity.
                tp.p.run("5.3.72", |p| {
                    p.set(0, |t| t.set_text(&base[..pos]));
                    p.set(1, |t| {
                        t.set_text(&format!("ak{}d", tail));
                        t.add_tags(&[Tag::Avyaya, Tag::Pada]);
                    });
                });
                true
            } else { false }
        } else { false }
    } else if prati.is_sarvanama() {
        // TODO: this is incorrect.
        tp.try_add("5.3.71", akac)
    } else {
        tp.try_add("5.3.70", ka)
    };
    if applied { tp.p.step(rule); }
}

/// Applies 5.3.62 - 5.3.64 to the stem at index `i`, which is followed by `izWan`, `Iyasun`, or a
/// nama-dhatu's `Ric` (which is treated like `izWan` by vA 6.4.155.1).
///
/// - 5.3.62: `vfdDa` optionally becomes `jya` (jyezWa, jyAyas, jyApayati). It is optional so that
///   6.4.157 can produce varzizWa, varzIyas, varzayati.
/// - 5.3.63: `antika` becomes `neda` and `bAQa` becomes `sADa`.
/// - 5.3.64: `yuvan` and `alpa` optionally become `kan` (kanizWa, kanIyas, kanayati; see
///   Balamanorama on 3.1.21).
///
/// 5.3.60 and 5.3.61 (`praSasya`) are not included, since they do not apply before `Ric`: the
/// upasarga is separated from the stem there (Tattvabodhini on 3.1.21).
///
/// Returns whether the `kan` substitution was made.
pub(crate) fn try_prag_ivat_adesha(p: &mut Prakriya, i: usize) -> bool {
    if p.has(i, |t| t.has_text("vfdDa")) {
        p.optional_run_at("5.3.62", i, |t| t.set_text("jya"));
    } else if p.has(i, |t| t.has_text_in(&["antika", "bAQa"])) {
        let sub = if p.has(i, |t| t.has_text("antika")) {
            "neda"
        } else {
            "sADa"
        };
        p.run_at("5.3.63", i, |t| t.set_text(sub));
    } else if p.has(i, |t| t.has_text_in(&["yuvan", "alpa"])) {
        return p.optional_run_at("5.3.64", i, |t| t.set_text("kan"));
    }
    false
}

pub fn run(tp: &mut TaddhitaPrakriya) -> Option<()> {
    if tp.p.artha().is_some() {
        tp.with_context(DirectionalReference, |tp| {
            let i = tp.i_prati;
            if tp.p.terms().iter().any(|t| t.has_u("ancu~"))
                && tp.p.has(i, |t| t.is(BaseKrt::kvin))
                && tp.prati().has_text_in(&["prAc","pratyac","pratyAc","udac","avAc","parAc","nyac"]) {
                if tp.try_add("5.3.27", astAti) {
                    tp.p.run_at("5.3.30", i+1, |t| { op::luk(t); t.add_tags(&[Tag::Avyaya,Tag::Pada]); });
                }
            } else if tp.prati().has_text("UrDva") {
                for affix in [ril, rizwAtil] {
                    tp.try_add_with("5.3.31", affix, |p| p.set(i, |t| t.set_text("upa")));
                }
            } else if tp.prati().has_text("apara") {
                tp.try_add_with("5.3.32", Ati, |p| p.set(i, |t| t.set_text("paSca")));
                if tp.p.is_chandasi() {
                    for affix in [a, A] {
                        tp.try_add_with("5.3.33", affix, |p| p.set(i, |t| t.set_text("paSca")));
                    }
                }
            } else if tp.prati().has_text_in(&["uttara", "aDara", "dakziRa"]) {
                tp.try_add("5.3.34", Ati);
            }
            if tp.prati().has_text_in(&["pUrva","aDara","avara"]) {
                let sub = match tp.prati().text.as_str() { "pUrva"=>"pur", "aDara"=>"aD", _=>"av" };
                tp.try_add_with("5.3.39", asi, |p| p.set(i, |t| t.set_text(sub)));
                if tp.prati().has_text("avara") {
                    if tp.try_add("5.3.40", astAti) {
                        tp.p.optional_run_at("5.3.41", i, |t| t.set_text(sub));
                    }
                } else {
                    tp.try_add_with("5.3.40", astAti, |p| p.set(i, |t| t.set_text(sub)));
                }
            }
        });
        tp.with_context(DirectionNearNonAblative, |tp| {
            if tp.prati().has_text_in(&["uttara", "aDara", "dakziRa"]) {
                tp.try_add("5.3.35", enap);
            }
        });
        tp.with_context(DirectionNonAblative, |tp| {
            if tp.prati().has_text("dakziRa") { tp.try_add("5.3.36", Ac); }
        });
        tp.with_context(DirectionFarNonAblative, |tp| {
            if tp.prati().has_text("dakziRa") {
                tp.try_add("5.3.37", Ahi);
                tp.try_add("5.3.37", Ac);
            } else if tp.prati().has_text("uttara") {
                tp.try_add("5.3.38", Ahi);
                tp.try_add("5.3.38", Ac);
            }
        });
        tp.with_context(NumberRedistribution, |tp| {
            if tp.prati().has_tag(Tag::Sankhya) { tp.try_add("5.3.43", DA); }
        });
        tp.with_context(OrdinalFraction, |tp| {
            let ordinal = tp.p.has(tp.i_prati, |t| t.is(tIya) || t.is(qaw));
            if ordinal && tp.prati().has_text_in(&["dvitIya","tftIya"]) {
                tp.try_add("5.3.48", an);
            } else if ordinal && !tp.p.is_chandasi() {
                if tp.p.has(0, |t| t.has_u_in(&["zaz","azwan"])) { tp.try_add("5.3.50", Ya); }
                if tp.p.has(0, |t| t.has_u_in(&["catur","paYcan","zaz","saptan","azwan","navan","daSan"])) {
                    tp.try_add("5.3.49", an);
                }
            }
        });
        tp.with_context(MeasureFraction, |tp| {
            if tp.p.has(0, |t| t.has_u("zaz")) && tp.p.has(tp.i_prati, |t| t.is(qaw)) {
                tp.try_add("5.3.51", kan);
            }
        });
        tp.with_context(AnimalPartFraction, |tp| {
            if tp.p.has(0, |t| t.has_u("azwan")) && tp.p.has(tp.i_prati, |t| t.is(qaw)) && tp.try_add("5.3.51", an) {
                tp.p.run_at("5.3.51", tp.i_prati + 1, op::luk);
            }
        });
    }
    tp.with_context(DigDeshaKala, |tp| {
        let prati = tp.prati();
        if prati.has_text_in(&["dakziRa", "uttara"]) {
            tp.try_add("5.3.28", atasuc);
        } else if prati.has_text_in(&["para", "avara"]) {
            tp.optional_try_add("5.3.29", atasuc);
        }
        if !tp.has_taddhita {
            tp.try_add("5.3.27", astAti);
        }
    });

    let prati = tp.prati();
    if prati.has_tag(Tag::Sankhya) {
        tp.try_add("5.3.42", DA);
    }

    let last = tp.p.terms().last().expect("present");
    if last.is_taddhita() && last.is(DA) {
        let i_last = tp.p.terms().len() - 1;
        let prati = tp.prati();
        if prati.has_text("eka") {
            op::optional_adesha("5.3.44", tp.p, i_last, "Dyamu~Y");
        } else if prati.has_text_in(&["dvi", "tri"]) {
            let done = op::optional_adesha("5.3.45", tp.p, i_last, "Damu~Y");
            if !done {
                op::optional_adesha("5.3.46", tp.p, i_last, "eDAc");
            }
        }
    }

    tp.try_add("5.3.47", pASap);
    let prati = tp.prati();
    if prati.has_text("eka") {
        tp.try_add("5.3.52", Akinic);
    }

    tp.try_add("5.3.53", caraw);

    let code = "5.3.54";
    tp.try_add(code, caraw);
    tp.try_add(code, rUpya);

    if tp.p.artha().is_some() {
        tp.with_context(VedicAgentDegree, |tp| {
            let i = tp.i_prati;
            if tp.p.is_chandasi() && tp.p.has(i, |t| t.is(BaseKrt::tfc) || t.is(BaseKrt::tfn)) {
                if tp.try_add("5.3.59", izWan) || tp.try_add("5.3.59", Iyasun) {
                    tp.p.run("6.4.154", |p| {
                        // Ordinary lopa, not luk (Kāśikā explicitly excludes luk).
                        p.set(i, |t| { op::lopa(t); t.remove_tag(Tag::Pada); });
                        if let Some(j) = p.find_prev_where(i, |t| !t.is_empty()) {
                            p.set(j, |t| t.remove_tag(Tag::Pada));
                        }
                    });
                }
            }
        });
        tp.with_context(QualityDegree, |tp| {
            let i = tp.i_prati;
            if tp.p.has(i, |t| t.is(matup) || t.is(vini)) {
                // The underlying possessive affix must actually be present.
                if tp.try_add("5.3.58", izWan) || tp.try_add("5.3.58", Iyasun) {
                    // The deleted suffix must not retain the old internal
                    // pada boundary before vowel-initial -iṣṭha/-īyas.
                    tp.p.run("5.3.65", |p| {
                        p.set(i, |t| { op::luk(t); t.remove_tag(Tag::Pada); });
                        if let Some(j) = p.find_prev_where(i, |t| !t.is_empty()) {
                            p.set(j, |t| t.remove_tag(Tag::Pada));
                        }
                    });
                }
            } else if tp.prati().has_text_in(&["pawu","laGu","guru","praSasya","vfdDa","antika","bAQa","yuvan","alpa"]) {
                tp.try_add("5.3.58", izWan);
                tp.try_add("5.3.58", Iyasun);
                tp.try_add("5.3.55", tamap);
                tp.try_add("5.3.57", tarap);
            } else {
                // General degree can still be expressed by -tara/-tama.
                tp.try_add("5.3.55", tamap);
                tp.try_add("5.3.57", tarap);
            }
        });
    }

    let code = "5.3.55";
    tp.try_add(code, tamap);
    tp.try_add(code, izWan);

    let code = "5.3.57";
    tp.try_add(code, tarap);
    tp.try_add(code, Iyasun);

    let last = tp.p.terms().last()?;
    if last.is(Iyasun) || last.is(izWan) {
        let prati = tp.prati();
        if prati.has_text("praSasya") {
            // Sreyas, SrezWa
            let done =
                tp.p.optional_run_at("5.3.60", tp.i_prati, |t| t.set_text("Sra"));
            if !done {
                // jyAyas, jyezWa
                tp.p.run_at("5.3.61", tp.i_prati, |t| t.set_text("jya"));
            }
        } else {
            try_prag_ivat_adesha(tp.p, tp.i_prati);
        }
    }

    // vaiyAkaraRarUpa

    // 5.3.66 is stated near 5.4.41 -- see that rule for details.

    // pawukalpa
    let code = "5.3.67";
    tp.try_add(code, kalpap);
    tp.try_add(code, deSya);
    tp.try_add(code, deSIyar);

    tp.try_prepend("5.3.68", bahuc);

    // 5.3.69 is stated near 5.4.3 -- see that rule for details.

    // --------------------
    // 5.3.70 prAg ivAt kaH
    // --------------------

    if tp.p.artha().is_some() {
        tp.with_context(ConciliatoryAffection, |tp| {
            if tp.prati().has_text_in(&["DAna","tila"]) {
                if tp.try_add("5.3.70", ka) {
                    tp.p.step("5.3.77");
                }
            }
        });
        tp.with_context(AffectionateSpeciesName, |tp| {
            if tp.prati().has_text_in(&["vyAGra","siMha","SaraBa"]) {
                tp.try_add("5.3.81", kan);
            }
        });
        tp.with_context(AffectionatePersonName, |tp| {
            let base = tp.prati().text.to_string();
            let i = tp.i_prati;
            if base.ends_with("Ajina") && ["vyAGrAjina","siMhAjina"].contains(&base.as_str()) {
                let sub = if base.starts_with("vyAGr") { "vyAGra" } else { "siMha" };
                tp.try_add_with("5.3.82", kan, |p| p.set(i, |t| t.set_text(sub)));
                return;
            }
            // Bounded examples of personal names, not ordinary species or
            // arbitrary words. Explicit name context is required.
            let ordinary = ["devadatta","yajYadatta","vAyudatta","pitfdatta","upendradatta"];
            let exceptional = ["Sevaladatta","suparidatta","viSAladatta","varuRadatta","aryamadatta"];
            if !ordinary.contains(&base.as_str()) && !exceptional.contains(&base.as_str()) { return; }
            if base == "upendradatta" {
                for affix in [aqac, vuc] {
                    if tp.try_add("5.3.80", affix) {
                        tp.p.run_at("5.3.83", i, |t| t.set_text("upa"));
                    }
                }
            }
            if tp.try_add("5.3.78", Wac) || tp.try_add("5.3.79", Gan) || tp.try_add("5.3.79", ilac) {
                let is_exception = exceptional.contains(&base.as_str());
                let n = if is_exception { 3 } else { 2 };
                let vowels = "aAiIuUfFxXeEoO";
                if base == "upendradatta" {
                    tp.p.run_at("5.3.83", i, |t| t.set_text("upa"));
                } else if let Some((end,v)) = base.char_indices().filter(|(_,v)|vowels.contains(*v)).nth(n-1) {
                    let sub = &base[..end+v.len_utf8()];
                    tp.p.run_at(if is_exception { "5.3.84" } else { "5.3.83" }, i, |t| t.set_text(sub));
                }
            }
            tp.try_add("5.3.70", ka);
        });
    }

    tp.with_context(Ajnate, |tp| {
        try_base_cases(tp, "5.3.73");
    });

    tp.with_context(Kutsite, |tp| {
        tp.optional_try_add("5.3.75", kan);
        try_base_cases(tp, "5.3.74");
    });

    tp.with_context(Anukampayam, |tp| {
        try_base_cases(tp, "5.3.76");
    });

    tp.with_context(Alpe, |tp| {
        try_base_cases(tp, "5.3.85");
    });

    tp.with_context(Hrasve, |tp| {
        let prati = tp.prati();
        if prati.has_text_in(&["kuwI", "SamI", "SuRqA"]) {
            // kuwIra, SamIra, SuRqAra
            tp.try_add("5.3.88", ra);
        } else if prati.has_text("kutU") {
            // kuwupa
            tp.try_add("5.3.89", qupac);
        } else if prati.has_text_in(&["kAsU", "goRI"]) {
            // kAsUtarI, goRItarI
            tp.try_add("5.3.90", zwarac);
        }
        tp.optional_try_add("5.3.87", kan);
        if !tp.had_match {
            try_base_cases(tp, "5.3.86");
        }
    });

    tp.with_context(Tanutve, |tp| {
        let prati = tp.prati();
        if prati.has_text_in(&["vatsa", "ukzan", "aSva", "fzaBa"]) {
            tp.try_add("5.3.91", zwarac);
        }
    });

    tp.with_context(DvayorEka, |tp| {
        let prati = tp.prati();
        if prati.has_text_in(&["kim", "yad", "tad"]) {
            tp.try_add("5.3.92", qatarac);
        } else if prati.has_text("eka") {
            tp.try_add("5.3.94", qatarac);
        }
    });

    tp.with_context(BahunamEka, |tp| {
        let prati = tp.prati();
        if prati.has_text_in(&["kim", "yad", "tad"]) {
            tp.try_add("5.3.93", qatamac);
        } else if prati.has_text("eka") {
            // In the many-member context, the licensed affix is qatamac.
            tp.try_add("5.3.94", qatamac);
        }
    });

    tp.with_context(Avakshepane, |tp| {
        tp.try_add("5.3.95", kan);
    });

    None
}
