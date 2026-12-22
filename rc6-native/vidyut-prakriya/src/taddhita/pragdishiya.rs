/*!
Implements the taddhita rules in the "prAg diSo viBaktiH" section of pada 5.3.

(5.3.1 - 5.3.26)
*/
use crate::args::Taddhita;
use crate::args::TaddhitaArtha::*;
use crate::args::Upasarga as U;
use crate::core::Tag as T;
use crate::taddhita::utils::TaddhitaPrakriya;

pub fn run(tp: &mut TaddhitaPrakriya) {
    let i_prati = tp.i_prati;
    let t = tp.taddhita;

    let prati = tp.prati();
    // Use `P` because `T` conventionally refers to `Tag`.
    use Taddhita as P;
    // 5.3.2: eligible bases for the prAg-diS affixes. Numeral dvi and
    // subsequent numerals are excluded; bahu is explicitly included.
    let eligible = prati.has_u_in(&["kim", "bahu"]) ||
        (prati.has_tag(T::Sarvanama) && (!prati.is_sankhya() || prati.has_u("eka")));
    if tp.p.artha().is_some() {
        tp.with_context(AblativeOrigin, |tp| {
            if eligible { tp.try_add("5.3.8", P::tasil); }
        });
        tp.with_context(HonorificReference, |tp| {
            if tp.prati().has_u("tad") {
                tp.try_add("5.3.14", P::tasil);
                tp.try_add("5.3.14", P::tral);
            }
        });
        tp.with_context(NonTodayTime, |tp| {
            if eligible {
                tp.try_add("5.3.21", P::rhil);
                tp.try_add("5.3.15", P::dA);
            }
        });
        tp.with_context(DayReference, |tp| {
            let i = tp.i_prati;
            if tp.prati().has_u("idam") {
                tp.try_add_with("5.3.22", P::dya, |p| p.set(i, |t| t.set_text("a")));
            } else if tp.prati().has_text("samAna") {
                tp.try_add_with("5.3.22", P::dyas, |p| p.set(i, |t| t.set_text("sa")));
            } else if tp.prati().has_text("para") {
                tp.try_add("5.3.22", P::edyavi);
            } else if tp.prati().has_text_in(&["pUrva", "anya", "anyatara", "itara", "apara", "aDara", "uBaya", "uttara"]) {
                tp.try_add("5.3.22", P::edyus);
            }
        });
        if tp.p.is_chandasi() {
            tp.with_context(VedicCause, |tp| {
                if tp.prati().has_u("kim") {
                    tp.try_add("5.3.26", P::TAl);
                }
            });
        }
    }
    let prati = tp.prati();
    if !tp.has_taddhita { match t {
        P::tasil => {
            if eligible {
                tp.try_add("5.3.7", t);
            } else if prati.is(U::pari) || prati.is(U::aBi) {
                tp.try_add("5.3.9", t);
            }
        }
        P::tral | P::ha => {
            let is_ha = t == P::ha;
            if prati.has_u("idam") {
                if is_ha {
                    tp.try_add("5.3.11", t);
                }
            } else if eligible {
                if prati.has_u("kim") && is_ha {
                    tp.try_add("5.3.10", t);
                } else {
                    tp.try_add("5.3.13", t);
                }
            }
        }
        P::at => {
            if prati.has_u("kim") {
                tp.try_add("5.3.12", t);
            }
        }
        P::DunA => {
            if tp.prati().has_u("idam") {
                tp.try_add_with("5.3.17", t, |p| p.set(i_prati, |t| t.set_text("a")));
            }
        }
        P::dA | P::rhil | P::dAnIm => {
            if tp.p.is_chandasi() && ((prati.has_u("idam") && t == P::dA) || (prati.has_u("tad") && t == P::rhil)) {
                tp.try_add("5.3.20", t);
            } else if prati.has_u_in(&["sarva", "eka", "anya", "kim", "yad", "tad"]) {
                if prati.has_u("tad") && t == P::dAnIm {
                    tp.try_add("5.3.19", t);
                } else {
                    tp.try_add("5.3.15", t);
                }
            } else if prati.has_u("idam") {
                if t == P::rhil {
                    tp.try_add("5.3.16", t);
                } else if t == P::dAnIm {
                    tp.try_add("5.3.18", t);
                }
            }
        }
        P::TAl | P::Tamu => {
            let is_tham = t == P::Tamu;
            if prati.has_u("idam") && is_tham {
                tp.try_add("5.3.23", t);
            } else if prati.has_u("kim") && is_tham {
                tp.try_add("5.3.24", t);
            } else {
                tp.try_add("5.3.25", t);
            }
        }
        _ => return,
    }}

    if tp.has_taddhita && tp.taddhita.is_vibhakti() {
        let t = tp.p.terms().last().expect("ok");
        // Vibhakti designation is already attached by Term::from before
        // it-samjna; record the actual designation, not a fabricated rewrite.
        if t.is_vibhakti() {
            tp.p.step("5.3.1");
        }
        if eligible {
            tp.p.step("5.3.2");
        }
        let t = tp.p.terms().last().expect("ok");
        let prati = tp.prati();
        if prati.has_u("idam") && !matches!(tp.taddhita, P::DunA | P::dya) {
            if t.has_adi('r') || t.has_adi('T') {
                let sub = if t.has_adi('r') { "eta" } else { "it" };
                tp.p.run_at("5.3.4", i_prati, |t| t.set_text(sub));
            } else {
                tp.p.run_at("5.3.3", i_prati, |t| t.set_text("i"));
            }
        } else if prati.has_u("etad") {
            tp.p.run_at("5.3.5", i_prati, |t| t.set_text("a"));
        } else if prati.has_u("sarva") && t.has_adi('d') {
            tp.p.optional_run_at("5.3.6", i_prati, |t| t.set_text("sa"));
        }
    }
}
