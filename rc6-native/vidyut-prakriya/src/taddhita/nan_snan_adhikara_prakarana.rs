use crate::args::Artha;
use crate::args::Taddhita::*;
use crate::args::TaddhitaArtha;
use crate::args::TaddhitaArtha::*;
use crate::core::term::Strings;
use crate::core::PrakriyaTag as PT;
use crate::ganapatha as gana;
use crate::taddhita::utils::TaddhitaPrakriya;

/// Words that denote a color (*varṇa*), which take `zyaY` and `imanic` by 5.1.123.
///
/// This list is open-ended: add more color words here as needed.
const VARNA: &[&str] = &[
    "Sukla", "kfzRa", "nIla", "pIta", "lohita", "SyAma", "aruRa", "hari", "pANqu", "Sveta",
];

/// Second members after which a nañ-tatpuruṣa still takes the bhāva pratyayas (5.1.121).
const NAN_TATPURUSHA_EXCEPTIONS: &[&str] = &[
    "catura", "saNgata", "lavaRa", "vaWa", "budDa", "kata", "rasa", "lasa",
];

/// Returns whether the base is a nañ-tatpuruṣa, such as `apaTu`.
///
/// A bahuvrihi with the same text (`apaTu` "one who has no `paTu`s") is not one.
fn is_nan_tatpurusha(tp: &TaddhitaPrakriya) -> bool {
    tp.p.has_tag(PT::Tatpurusha) && tp.p.get(0).is_some_and(|t| t.has_u("naY"))
}

/// Returns whether the text that the gaRas of 5.1.122 and later are matched against is in `values`.
///
/// This is the whole text of the base, except for a nañ-tatpuruṣa. Its gaRa-word is its second
/// member, as in `Acaturya` from `a` + `catura`.
fn base_has_text_in(tp: &TaddhitaPrakriya, values: impl Strings + Copy) -> bool {
    if is_nan_tatpurusha(tp) {
        tp.p.get(tp.i_prati).is_some_and(|t| t.has_text_in(values))
    } else {
        tp.prati().has_text_in(values)
    }
}

/// Returns whether 5.1.121 blocks the bhāva pratyayas that follow it.
///
/// 5.1.121 (na nañpUrvAt tatpuruzAd acaturasaNgatalavaRavaWabudDakatarasalasebhyaH): a nañ-tatpuruṣa
/// does not take them, except if its second member is in `NAN_TATPURUSHA_EXCEPTIONS`.
fn is_blocked_by_5_1_121(tp: &TaddhitaPrakriya) -> bool {
    is_nan_tatpurusha(tp) && !base_has_text_in(tp, NAN_TATPURUSHA_EXCEPTIONS)
}

/// Returns whether the user has explicitly marked the base as a *guṇavacana*.
fn is_marked_gunavacana(tp: &TaddhitaPrakriya) -> bool {
    matches!(
        tp.p.artha(),
        Some(Artha::Taddhita(
            TaddhitaArtha::GunavacanaBhava | TaddhitaArtha::GunavacanaKarman
        ))
    )
}

/// Adds `zyaY` by 5.1.124 for *brāhmaṇādi* words and for *guṇavacana*s.
fn try_add_zyan_5_1_124(tp: &mut TaddhitaPrakriya) {
    if is_blocked_by_5_1_121(tp) {
        return;
    }
    if base_has_text_in(tp, gana::BRAHMANADI) || base_has_text_in(tp, gana::CATURVEDADI) || (tp.p.artha().is_some() && tp.prati().has_text_in(&["ayaTAtaTa","ayaTApura"])) {
        // brAhmaRya, cOrya, ...
        tp.try_add("5.1.124", zyaY);
    }
}

/// Applies the rules that add `vati` (5.1.115 - 5.1.117). They accept any stem. Without an artha,
/// only the first rule applies.
fn try_vati(tp: &mut TaddhitaPrakriya) {
    // That the likeness is in an action (`kriyA cet`) is not checked.
    tp.with_context(TenaTulyam, |tp| {
        tp.try_add("5.1.115", vati);
    });
    // 5.1.116 has two senses.
    for artha in [TatraIva, TasyaIva] {
        tp.with_context(artha, |tp| {
            tp.try_add("5.1.116", vati);
        });
    }
    tp.with_context(TadArham, |tp| {
        tp.try_add("5.1.117", vati);
    });
}

pub fn run(tp: &mut TaddhitaPrakriya) {
    if tp.p.artha().is_some() {
        tp.with_context(VedicVerbalPrefix, |tp| {
            if tp.p.is_chandasi() && tp.prati().has_text_in(&["ud","ni","pra","vi","sam","ava","upa","pari","upa","aBi"]) {tp.try_add("5.1.118",vati);}
        });
        tp.with_context(AbstractPriestOffice, |tp| {
            if tp.prati().has_text("brahman"){tp.try_add("5.1.136",tva);}
            else if tp.prati().has_text_in(&["acCAvAka","mitrAvaruRa","brAhmaRAcCaMsin","AgnIDra","pratiprasTAtf","tvazwf","potf"]){tp.try_add("5.1.135",Ca);}
        });
        tp.with_context(AbstractSpeciesAge, |tp| {
            if tp.prati().has_text_in(&["aSva","uzwra","kumAra","kiSora","udgAtf","unnetf","pratihartf","aDvaryu","vaDU"]) {tp.try_add("5.1.129",aY);}
        });
        for ctx in [TasyaBhava,TasyaKarman] {
            tp.with_context(ctx, |tp| {
                if is_blocked_by_5_1_121(tp) {tp.p.step("5.1.121");return;}
                let i=tp.i_prati;
                if tp.prati().has_text("stena"){tp.try_add_with("5.1.125",yat,|p|p.set(i,|t|t.set_text("ste")));}
                else if tp.prati().has_text("saKi"){tp.try_add("5.1.126",ya);}
                else if tp.prati().has_text_in(&["kapi","jYAti"]){tp.try_add("5.1.127",Qak);}
                else if tp.prati().ends_with("pati") || tp.prati().has_text_in(&["purohita","rAjan"]){tp.try_add("5.1.128",yak);}
                else if tp.prati().ends_with("hAyana") || tp.prati().has_text_in(&["yuvan","sTavira","hotf","yajamAna","kamaRqalu","suhfd","kuzala","capala","nipuRa"]) {tp.try_add("5.1.130",aR);}
                else if tp.prati().has_antya(crate::sounds::s(&["ik"])) && tp.prati().has_text_in(&["Suci","muni","nAgara","pawu","laGu"]) {tp.try_add("5.1.131",aR);}
                else if tp.prati().has_text_in(&["ramaRIya","vAsanIya"]){tp.try_add("5.1.132",vuY);}
            });
        }
    }
    try_vati(tp);

    tp.with_context(TasyaBhava, |tp| {
        // The pratyayas after 5.1.121 are blocked for a nan-tatpurusha, except for the words of
        // `NAN_TATPURUSHA_EXCEPTIONS`. 5.1.119 (`tva`, `tal`) comes before it.
        if !is_blocked_by_5_1_121(tp) {
            if base_has_text_in(tp, gana::PRTHVADI) {
                tp.try_add("5.1.122", imanic);
            } else if base_has_text_in(tp, &["mitrayu"]) {
                tp.try_add("5.1.134", vuY);
            } else if base_has_text_in(tp, gana::MANOJNADI) {
                // mAnojYaka, AmuzyaputrikA, ...
                //
                // TODO: dvandva bases (the first half of 5.1.133).
                tp.try_add("5.1.133", vuY);
            }

            if base_has_text_in(tp, gana::VARNADRDHADI) || base_has_text_in(tp, VARNA) {
                // SOklya, dArQya, ... `imanic` is added by the "ca" of this sutra.
                tp.try_add("5.1.123", zyaY);
                tp.try_add("5.1.123", imanic);
            }
        }
        try_add_zyan_5_1_124(tp);

        let code = "5.1.119";
        let coexists=base_has_text_in(tp,gana::PRTHVADI);
        if tp.try_add(code, tva) || tp.try_add(code, tal) {
            if coexists {tp.p.step("5.1.120");}
        }
    });

    tp.with_context(TasyaKarman, |tp| {
        try_add_zyan_5_1_124(tp);
    });

    // A guṇavacana is not a property of the text, so it must be marked with an artha.
    tp.with_context(GunavacanaBhava, |tp| {
        if is_marked_gunavacana(tp) && !is_blocked_by_5_1_121(tp) {
            tp.try_add("5.1.124", zyaY);
        }
    });
    tp.with_context(GunavacanaKarman, |tp| {
        if is_marked_gunavacana(tp) && !is_blocked_by_5_1_121(tp) {
            tp.try_add("5.1.124", zyaY);
        }
    });
}
