use crate::args::BaseKrt as K;
use crate::args::{Sup, Artha, SamasaArtha as SA, Taddhita, Linga};
use crate::args::Upasarga as U;
use crate::core::term::Svara::*;
use crate::core::{Prakriya, PrakriyaTag as PT, Rule, Tag as T, Term};
use crate::ganapatha as gana;
use crate::phit_sutraani;
use crate::sounds::{HAL, JHAL};

/// Clear all svaras for the terms in [i_start, i_end].
fn set_anudattas(p: &mut Prakriya, i_start: usize, i_end: usize) {
    for i in i_start..=i_end {
        p.set(i, |t| t.set_svara(Anudatta));
    }
}

/// Marks `t` as having udAtta on its first vowel.
fn set_adi_udatta(t: &mut Term) {
    let num_vowels = t.num_vowels();
    debug_assert!(num_vowels >= 1, "{:?}", t);
    t.set_svara(Udatta(0))
}

/// Marks `t` as having udAtta on its penultimate vowel.
fn set_upadha_udatta(t: &mut Term) {
    let num_vowels = t.num_vowels();
    debug_assert!(num_vowels >= 2, "{:?}", t);
    t.set_svara(Udatta(num_vowels - 2))
}

/// Marks `t` as having udAtta on its last vowel.
fn set_antya_udatta(t: &mut Term) {
    let num_vowels = t.num_vowels();
    debug_assert!(num_vowels >= 1, "{:?}", t);
    t.set_svara(Udatta(num_vowels - 1))
}

/// Marks `t` as having svarita on its last vowel.
fn set_antya_svarita(t: &mut Term) {
    let num_vowels = t.num_vowels();
    debug_assert!(num_vowels >= 1, "{:?}", t);
    t.set_svara(Svarita(num_vowels - 1))
}

#[derive(Debug)]
struct SvaraPrakriya<'a> {
    p: &'a mut Prakriya,
}

impl<'a> SvaraPrakriya<'a> {
    fn new(p: &'a mut Prakriya) -> Self {
        Self { p }
    }

    fn reset_svaras(&mut self, rule: impl Into<Rule>, i_term: usize, func: fn(&mut Term)) {
        self.p.run(rule.into(), |p| {
            set_anudattas(p, 0, p.terms().len() - 1);
            p.set(i_term, func);
        });
    }

    fn mark_adi_udatta(&mut self, rule: impl Into<Rule>, i_term: usize) {
        self.p.run(rule.into(), |p| {
            set_anudattas(p, 0, i_term);
            p.set(i_term, set_adi_udatta);
        });
    }

    fn mark_upadha_udatta(&mut self, rule: impl Into<Rule>, i_term: usize) {
        self.p.run(rule.into(), |p| {
            set_anudattas(p, 0, i_term);
            p.set(i_term, set_upadha_udatta);
        });
    }

    fn mark_antya_udatta(&mut self, rule: impl Into<Rule>, i_term: usize) {
        self.p.run(rule.into(), |p| {
            set_anudattas(p, 0, i_term);
            p.set(i_term, set_antya_udatta);
        });
    }

    fn mark_antya_svarita(&mut self, rule: impl Into<Rule>, i_term: usize) {
        self.p.run(rule.into(), |p| {
            set_anudattas(p, 0, i_term);
            p.set(i_term, set_antya_svarita);
        });
    }

    fn mark_anudatta(&mut self, rule: impl Into<Rule>, i_term: usize) {
        self.p.run(rule.into(), |p| {
            p.set(i_term, |t| t.set_svara(Anudatta));
        });
    }
}

enum SvaraState {
    Continue,
    Break,
}

fn run_at(sp: &mut SvaraPrakriya, i_x: usize) -> Option<SvaraState> {
    let i_next = sp.p.find_next_where(i_x, |t| !t.is_empty());
    let i_y = sp.p.find_next_where(i_x, |t| t.num_vowels() > 0);
    let temp = Term::make_text("");

    sp.p.debug(format!("svara::run_at x={i_x} next={i_next:?} y={i_y:?}"));

    let x = sp.p.get(i_x)?;
    let y = match i_y {
        Some(i) => sp.p.get(i)?,
        None => &temp,
    };
    let next = match i_next {
        Some(i) => sp.p.get(i)?,
        None => &temp,
    };

    if (x.has_u("kf\\za~") || x.has_antya('A')) && y.is(K::GaY) {
        // ka/rzaH
        sp.mark_antya_udatta("6.1.156", i_y?);
        return Some(SvaraState::Break);
    } else if (x.has_tag(T::zaw) || x.has_u_in(&["tri", "catur"])) && next.has_adi(HAL) {
        if y.has_adi(JHAL) && x.num_vowels() >= 2 {
            // paYca/BiH
            sp.mark_antya_udatta("6.1.180", i_x);
        } else {
            // paYcAnA/m
            sp.mark_antya_udatta("6.1.179", i_y?);
        }
    } else if x.has_text("tisr") && y.is(Sup::jas) {
        // tisra/H
        sp.mark_antya_udatta("6.1.166", i_y?);
    } else if x.has_u("catur") && y.is(Sup::Sas) {
        // catu/raH
        sp.mark_antya_udatta("6.1.167", i_x);
    } else if x.has_text("dyu") && y.has_adi(JHAL) {
        // dyu/BiH
        sp.mark_anudatta("6.1.183", i_y?);
    } else if x.has_tag(T::tit) {
        // cikIrzya^, ...
        sp.mark_antya_svarita("6.1.184", i_x);
    } else if x.has_u("sarva") && next.is_sup() {
        // sa/rvaH
        sp.mark_adi_udatta("6.1.191", i_x);
    } else if x.has_tag(T::lit) {
        // cikI/rzakaH
        sp.p.run("6.1.193", |p| {
            set_anudattas(p, 0, i_x);
            if let Some(i) = p.find_prev_where(i_x, |t| t.num_vowels() > 0) {
                p.set(i, set_antya_udatta);
            }
        });
    } else if x.is_taddhita() && x.has_tag(T::cit) {
        // kOyjAyana/
        sp.mark_antya_udatta("6.1.164", i_x);
    } else if x.is_taddhita() && x.has_tag(T::kit) {
        // nAqAyana/
        sp.mark_antya_udatta("6.1.165", i_x);
    } else if x.is_pratyaya() && x.has_tag_in(&[T::Yit, T::nit]) {
        // gA/rgya
        sp.p.run("6.1.197", |p| {
            set_anudattas(p, 0, i_x);
            if let Some(i) = p.find_first_where(|t| t.num_vowels() > 0) {
                p.set(i, set_adi_udatta);
            }
        });
    } else if x.has_u_in(&["paTin", "maTin"]) && next.is_sarvanamasthana() {
        // pa/nTA
        sp.mark_adi_udatta("6.1.199", i_x);
    } else if x.has_text_in(gana::VRSHADI)
        || (x.is_pratipadika() && gana::VRSHADI.items().iter().any(|entry|
             entry.strip_suffix('H').is_some_and(|stem|x.has_text(stem)))) {
        sp.mark_adi_udatta("6.1.203", i_x);
    } else if x.has_u_in(&["yuzmad", "asmad"]) {
        // ṅas (genitive singular) may already have lost its surface vowel.
        if sp.p.terms()[i_x+1..].iter().any(|t|t.is(Sup::Nas) ||
            (t.is_sup() && t.has_tag(T::V6) && t.has_tag(T::Ekavacana))) {
            // ta/va, ma/ma
            sp.mark_adi_udatta("6.1.211", i_x);
        } else if y.is(Sup::Ne) {
            // tu/Byam, ma/hyam
            sp.mark_adi_udatta("6.1.212", i_x);
        }
    } else if x.has_tag(T::rit) {
        sp.mark_upadha_udatta("6.1.217", i_x);
    } else if next.has_u_in(&["ancu~", "ancu~^"]) && next.has_text("c") {
        // daDIcaH, ...
        sp.mark_antya_udatta("6.1.212", i_x);
    } else if x.has_tag(T::cit) {
        // BaNgura/m
        sp.mark_antya_udatta("6.1.163", i_x);
    } else if x.has_u("gupU~") && next.has_u("Aya") && next.has_text("Ay")
        && sp.p.has(i_next? + 1, |t| t.is(crate::args::Vikarana::Sap) && t.has_text("a"))
    {
        // Final a of the derived root Aya survives in the fused Sap term.
        // DhatoH (Kashika 6.1.162; native rule numbering 6.1.159).
        sp.reset_svaras("6.1.159", i_next? + 1, set_antya_udatta);
        return Some(SvaraState::Break);
    } else if x.is_dhatu() {
        // pa/cati
        // (This is a general case superseded by the rules above.)
        sp.mark_antya_udatta("6.1.159", i_x);
    } else if x.is_pratyaya() {
        if i_x > 0 && x.svara != Some(Anudatta) {
            sp.p.run("6.1.158", |p| {
                set_anudattas(p, 0, i_x - 1);
            });
        }
    } else {
        sp.p.debug("No match.");
    }

    Some(SvaraState::Continue)
}

fn run_for_samasa(sp: &mut SvaraPrakriya) -> Option<()> {
    // TODO: calculate this properly
    let i_purva = 0;
    let i_uttara = sp.p.find_next_where(i_purva, |t| !t.is_empty())?;
    let purva = sp.p.get(i_purva)?;
    let uttara = sp.p.get_if(i_uttara, |t| t.is_samasa())?;

    if purva.num_vowels()==0 && purva.has_text_in(&["ny","vy"]) &&
        purva.is_avyaya() && (uttara.has_u_in(&["anta","antar"])||uttara.has_text_in(&["anta","antar"])) &&
        uttara.num_vowels()>0 && sp.p.terms().iter().filter(|t|t.is_samasa()).count()==1 {
        sp.reset_svaras("6.2.181",i_uttara,set_adi_udatta);
        sp.p.run_at("8.2.4",i_uttara,|t|t.set_svara(Svarita(0)));
        return Some(());
    }

    // In the source prAnta/paryanta constructions the prefix's vowel
    // can already be fused by 6.1.101 or 6.1.77. Recover the member
    // identity from the explicit two-member tatpurusha, not surface alone.
    if sp.p.has_tag(PT::Tatpurusha)
        && ((purva.has_text("prA") && uttara.has_text("nta"))
            || (purva.has_text("pary") && uttara.has_text("anta"))
            || (purva.has_u_in(&["pra","pari"]) && uttara.has_u("anta")))
        && uttara.num_vowels()>0
        && sp.p.terms().iter().filter(|t|t.is_samasa()).count()==1
    {
        sp.reset_svaras("6.2.180", i_uttara, set_antya_udatta);
        return Some(());
    }

    // This block handles two-member compounds only. Inherited or elided
    // member boundaries are not reconstructed here.
    if purva.num_vowels()>0 && uttara.num_vowels()>0 &&
        sp.p.terms().iter().filter(|t|t.is_samasa()).count()==1 {
        let tat=sp.p.has_tag(PT::Tatpurusha);
        let bahu=sp.p.has_tag(PT::Bahuvrihi);
        let dvigu=sp.p.has_tag(PT::Dvigu);
        let avyaya=sp.p.has_tag(PT::Avyayibhava);
        let named=sp.p.has_artha(Artha::Samasa(SA::Samjnayam));
        let artha=|a|sp.p.has_artha(Artha::Samasa(a));
        let u=|xs:&[&str]|uttara.has_u_in(xs)||uttara.has_text_in(xs);
        let a=|xs:&[&str]|purva.has_u_in(xs)||purva.has_text_in(xs);
        let genitive=sp.p.terms()[i_purva+1..i_uttara].iter().any(|t|t.is_sup()&&t.has_tag(T::V6));
        let mixed=artha(SA::MixedSubstance);
        let pradi=purva.is_upasarga() || (purva.is_avyaya() && a(&["pra","parA","apa","sam","anu","ava","nis","nir","dus","dur","vi","A","ni","aDi","api","ati","su","ud","aBi","prati","pari","upa"]));
        let vowel_boundary_loss=purva.u.as_ref().is_some_and(|x|x.chars().last().is_some_and(crate::sounds::is_ac)) &&
            !purva.antya().is_some_and(crate::sounds::is_ac) &&
            uttara.u.as_ref().is_some_and(|x|x.chars().next().is_some_and(crate::sounds::is_ac)) &&
            uttara.adi().is_some_and(crate::sounds::is_ac);
        let fused=vowel_boundary_loss && purva.has_tag(T::FlagAntyaAcSandhi);
        let dvandva=sp.p.has_tag(PT::Dvandva);
        let case=|v|sp.p.terms()[i_purva+1..i_uttara].iter().any(|t|t.is_sup()&&t.has_tag(v));
        let neuter=sp.p.has_tag(PT::Napumsaka)||uttara.pada_linga()==Some(Linga::Napumsaka);
        let karma=sp.p.is_karmadharaya();
        let plural=sp.p.terms()[i_purva+1..i_uttara].iter().any(|t|t.is_sup()&&t.has_tag(T::Bahuvacana));
        let numeric=a(&["dvi","tri","catur","azwa","paYcan","paYca","daSan","daSa"]);
        // Double lexical accent. Limit to source-attested pairs with known
        // independent accents and no loss of the accent-bearing vowel.
        let dual=if tat && a(&["SacI"])&&u(&["pati"]) {
            Some(("6.2.140",false))
        } else if dvandva && artha(SA::DivinePair) && a(&["indra","soma"]) && u(&["soma","varuRa","rudra","agni","vAyu"]) {
            if u(&["agni","vAyu"]) {Some(("6.2.142",true))}
            else {Some(("6.2.141",false))}
        } else {None};
        if let Some((rule,blocked))=dual {
            sp.p.run(rule,|p|{
                set_anudattas(p,0,p.terms().len()-1);
                if !blocked {if rule=="6.2.140" {p.set(i_purva,set_antya_udatta);} else {p.set(i_purva,set_adi_udatta);}}
                if blocked||rule=="6.2.141" && p.has(i_uttara,|t|t.has_u("rudra")) {p.set(i_uttara,set_antya_udatta);}
                else {p.set(i_uttara,set_adi_udatta);}
            });
            return Some(());
        }
        // Optional alternatives: explicitly establish the default lexical
        // accent and apply a competing accent only on the accepted branch.
        // In these examples the first-member accent is source-attested.
        let opt=if (karma||bahu) && a(&["dvisuvarRa"]) && u(&["Dana"]) && artha(SA::MeasureMeaning) {
            // The measure of gold is externally established by the typed sense.
            set_anudattas(sp.p,0,sp.p.terms().len()-1);
            sp.p.set(i_uttara,set_antya_udatta);
            sp.p.optional_run("6.2.55",|p| {
                set_anudattas(p,0,p.terms().len()-1);
                p.set(i_purva,set_antya_udatta);
            });
            return Some(());
        } else if tat && case(T::V2) && a(&["nitya","satata"]) && u(&["prahasita"]) {
            let accent:fn(&mut Term)=if a(&["nitya"]) {set_adi_udatta} else {set_antya_udatta};
            set_anudattas(sp.p,0,sp.p.terms().len()-1);
            sp.p.set(i_uttara,set_antya_udatta);
            sp.p.optional_run("6.2.61",|p| {
                set_anudattas(p,0,p.terms().len()-1);
                p.set(i_purva,accent);
            });
            return Some(());
        } else if bahu && a(&["prakzAlita"]) && u(&["pAda"]) {
            set_anudattas(sp.p,0,sp.p.terms().len()-1);
            sp.p.set(i_purva,set_adi_udatta);
            sp.p.optional_run("6.2.110",|p| {
                set_anudattas(p,0,p.terms().len()-1);
                p.set(i_purva,set_antya_udatta);
            });
            return Some(());
        } else if karma && a(&["kumAra"]) && artha(SA::GroupAssociation) && u(&["cAtaka","lohaDvaja","balAhaka","jImUta"]) {
            Some(("6.2.28",true,false))
        } else if tat && a(&["naY"]) && u(&["anna","tIkzRa","Suci"]) {Some(("6.2.161",false,true))}
        else if bahu && numeric && u(&["stana"]) && sp.p.is_chandasi() {Some(("6.2.164",false,false))}
        else if bahu && artha(SA::Resemblance) && a(&["siMha","vyAGra"]) && u(&["muKa"]) {Some(("6.2.169",false,false))}
        else if bahu && a(&["mAsa","danta"]) && u(&["jAta"]) {Some(("6.2.171",false,false))}
        else if tat && a(&["ud"]) && u(&["pucCa"]) {Some(("6.2.196",false,false))}
        else if bahu && a(&["dvi","tri"]) && u(&["pAda","pad","danta","mUrDan"]) {Some(("6.2.197",false,false))}
        else if bahu && a(&["gOra","SlakzRa"]) && u(&["sakTi","sakTa"]) {Some(("6.2.198",false,false))}
        else {None};
        if let Some((rule,first_alt,negative_prefix))=opt {
            // Lexical accent of dvi/tri is final (monosyllabic); the other
            // source-listed first members here take initial udātta.
            let i_final=if rule=="6.2.198" {sp.p.find_last_where(|t|t.has_tag(T::Samasanta)&&t.num_vowels()>0).unwrap_or(i_uttara)} else {i_uttara};
            let i_base=if negative_prefix && vowel_boundary_loss {i_uttara}else{i_purva};
            let base=if rule=="6.2.28" {set_antya_udatta}else{set_adi_udatta};
            set_anudattas(sp.p,0,sp.p.terms().len()-1);
            sp.p.set(i_base,base);
            sp.p.optional_run(rule,|p|{
                set_anudattas(p,0,p.terms().len()-1);
                if first_alt {p.set(i_purva,set_adi_udatta);}
                else {p.set(i_final,set_antya_udatta);}
            });
            return Some(());
        }
        // The scope code selects both the compound member and vowel position.
        let rule:Option<(&str, u8)>=
        if tat && neuter && u(&["kanTA"]) && a(&["cihaRa","maqara","maqura","vEtula","pawatka","kukkuwa","cikkaRa"]) {Some(("6.2.125",0))}
        else if tat && neuter && u(&["kanTA"]) {Some(("6.2.124",3))}
        else if tat && neuter && u(&["SAlA"]) {Some(("6.2.123",3))}
        else if tat && u(&["SAlA"]) && a(&["brAhmaRa","kzatriya"]) && uttara.pada_linga()==Some(Linga::Stri) {Some(("6.1.223",6))}
        else if tat && neuter && u(&["saBA"]) {Some(("6.2.98",2))}
        else if tat && u(&["arma"]) && a(&["BUta","aDika","saMjIva","madra","aSman","kajjala"]) {Some(("6.2.91",6))}
        else if dvandva && artha(SA::AndhakaVrishniRoyal) && plural && a(&["SvAPalka","cEtraka","Sini"]) && u(&["cEtraka","roDaka","vAsudeva"]) {Some(("6.2.34",if a(&["Sini"]){8}else{7}))}
        
        else if dvandva && a(&["eka","dvi"]) && u(&["daSan","daSa"]) {Some(("6.2.35",8))}
        else if dvandva && artha(SA::TeacherStudent) && a(&["ApiSala"]) && u(&["pARinIya"]) {Some(("6.2.36",7))}
        else if dvandva && a(&["kArta"]) && u(&["kOjapa"]) {Some(("6.2.37",7))}
        else if tat && ((a(&["kuru"])&&u(&["gArhapata"]))||(a(&["tEtila"])&&u(&["kadrU"]))) {Some(("6.2.42",7))}
        else if tat && artha(SA::MaterialPurpose) && case(T::V4) && a(&["yUpa","raTa"]) && u(&["dAru"]) {Some(("6.2.43",8))}
        else if tat && artha(SA::Undiminished) && case(T::V2) && a(&["grAma"]) && u(&["gata"]) {Some(("6.2.47",8))}
        else if tat && artha(SA::PassiveAction) && case(T::V3) && a(&["vajra","naKa"]) && u(&["hata","nirBinna"]) {Some(("6.2.48",7))}
        else if tat && a(&["pra"]) && u(&["kAraka","haraRa","karaRa"]) {Some(("6.2.139",3))}
        else if tat && pradi && u(&["kzaya","jaya","lava","sava","lavaitra","vAsaTa"]) {Some(("6.2.144",4))}
        else if tat && pradi && u(&["vfdDa","yukta","hita"]) && a(&["pra","ava"]) {Some(("6.2.147",4))}
        else if tat && a(&["naY"]) && artha(SA::QualityNegation) && u(&["kArRavezwakika","CEdika","vatsIya","sAntApika"]) {Some(("6.2.155",4))}
        else if tat && a(&["naY"]) && artha(SA::QualityNegationOtherPurpose) && u(&["pASyA","tfRyA","dantya","karRya"]) {Some(("6.2.156",4))}
        else if bahu && artha(SA::ActionCounting) && a(&["idam","etad","tad"]) && u(&["praTama","dvitIya","tftIya"]) {Some(("6.2.162",4))}
        else if bahu && numeric && u(&["stana"]) {Some(("6.2.163",4))}
        else if bahu && artha(SA::InterveningMaterial) && a(&["vastra","pawa","kambala"]) && u(&["antara"]) {Some(("6.2.166",4))}
        else if bahu && artha(SA::BodyPart) && u(&["muKa"]) && a(&["go","mahat","sTUla","muzwi","pfTu","vatsa"]) {Some(("6.2.168",if a(&["go","mahat"]){7}else{8}))}
        else if bahu && a(&["sAraNga","palARqu","surA"]) && u(&["jagDa","Bakzita","pIta"]) {Some(("6.2.170",4))}
        
        else if tat && pradi && named && u(&["kozWa","gfha","dvAra"]) {Some(("6.2.183",4))}
        else if (tat||bahu) && ((a(&["nis","nir"])&&u(&["udaka","ulapa","maSaka","makzika","ajina"]))||(a(&["ud","upa"])&&u(&["ajina"]))||(a(&["pari"])&&u(&["hasta","pAda","keSa","karza"]))) {Some(("6.2.184",4))}
        else if sp.p.is_chandasi() && ((bahu && a(&["aYji","lomaSa"]) && u(&["sakTi","sakTa"])) || (tat && genitive && a(&["vAc","cit"]) && u(&["pati"]))) {Some(("6.2.199",3))}
        else if tat && artha(SA::SacrificialRite) && u(&["trirAtra","saptarAtra"]) && a(&["garga","caraka","kusuravinda"]) {Some(("6.2.97",2))}
        else if tat && artha(SA::EasternUsage) && u(&["pura"]) && a(&["hAstina","Palaka","mArdeya"]) {Some(("6.2.101",6))}
        else if tat && sp.p.is_karmadharaya() && artha(SA::LifeStage) && u(&["kumArI"]) && a(&["vfdDa","jarat"]) {Some(("6.2.95",2))}
        else if tat && artha(SA::TeacherStudent) && u(&["pARinIya","kASakftsna"]) && a(&["pUrva","apara"]) {Some(("6.2.104",2))}
        else if bahu && sp.p.is_chandasi() && a(&["su"]) && u(&["vIra","vIrya"]) {Some(("6.2.120",3))}
        else if bahu && sp.p.is_chandasi() && a(&["su"]) && u(&["aSva","raTa"]) {Some(("6.2.119",3))}
        else if tat && genitive && u(&["putra"]) && a(&["AcArya","upADyAya","rAjan","ISvara","ftvij","yAjaka","syAla","jYAti","banDu"]) {Some(("6.2.133",6))}
        else if tat && genitive && u(&["BagAla","kapAla","nadAla"]) && a(&["kumBI"]) {Some(("6.2.137",5))}
        else if bahu && a(&["Siti"]) && u(&["pAda","aMsa","ozWa"]) {Some(("6.2.138",3))}
        else if tat && a(&["su"]) && u(&["kfta","Bukta","pIta"]) {Some(("6.2.145",4))}
        else if tat && artha(SA::BlessingName) && u(&["datta","Sruta"]) && a(&["deva","vizRu"]) {Some(("6.2.148",4))}
        else if tat && named && u(&["KAta","mfdita"]) && a(&["Danus","kuddAla","hastin"]) {Some(("6.2.146",4))}
        else if tat && artha(SA::ActionByState) && u(&["pralapita","gIta","Sruta"]) && a(&["supta","unmatta","pramatta","vipanna"]) {Some(("6.2.149",4))}
        else if tat && artha(SA::ActionMeaning) && u(&["Bojana","pAna","lepana"]) && a(&["odana","payas","candana"]) {Some(("6.2.150",4))}
        else if tat && genitive && u(&["vyAKyAna","Sayana","Asana","sTAna","yAjaka","pUjaka","kfti","vartman","krIta"]) {Some(("6.2.151",4))}
        else if tat && mixed && u(&["miSra"]) && sp.p.terms()[i_purva+1..i_uttara].iter().any(|t|t.is_sup()&&t.has_tag(T::V3)) {Some(("6.2.154",4))}
        else if tat && a(&["naY"]) && artha(SA::Inability) && u(&["paca","jaya","vikzipa","viliKa"]) {Some(("6.2.157",4))}
        else if tat && a(&["naY"]) && artha(SA::Akrosha) && u(&["paca","paWa","vikzipa","viliKa"]) {Some(("6.2.158",4))}
        else if tat && a(&["naY"]) && artha(SA::Akrosha) && u(&["devadatta","yajYadatta","vizRumitra"]) {Some(("6.2.159",4))}
        else if tat && a(&["naY"]) && u(&["kartavya","karaRIya","AgAmuka","apalAzuka","cAru","sADu","yODika","vadAnya"]) {Some(("6.2.160",4))}
        else if bahu && a(&["bahu"]) && artha(SA::ConstituentParts) && u(&["guRa","Candas","sUkta"]) {Some(("6.2.176",7))}
        else if bahu && a(&["bahu"]) && artha(SA::QuantityOfMember) && u(&["yava","vrIhi","tila","mAza"]) {Some(("6.2.175",4))}
        else if bahu && a(&["naY","su"]) && u(&["kumArI","vfzalI","brahmabanDU"]) && sp.p.terms().iter().any(|t|t.is(Taddhita::kap)) {Some(("6.2.173",4))}
        else if bahu && a(&["naY","su"]) && u(&["yava","vrIhi","mAza"]) && sp.p.terms().iter().any(|t|t.is(Taddhita::kap)) {Some(("6.2.174",5))}
        else if bahu && a(&["naY","su"]) && u(&["yava","vrIhi","mAza","kumArI","vfzalI","brahmabanDU"]) {Some(("6.2.172",4))}
        else if a(&["pari"]) && artha(SA::Surrounding) && u(&["kUla","tIra","maRqala"]) {Some(("6.2.182",4))}
        else if tat && a(&["anu"]) && artha(SA::SecondaryMember) && u(&["jyezWa","maDyama","kanIyas"]) {Some(("6.2.189",4))}
        else if tat && a(&["anu"]) && artha(SA::SubsequentMention) && u(&["puruza"]) {Some(("6.2.190",4))}
        else if tat && a(&["ati"]) && artha(SA::Transcending) && u(&["aNkuSa","kaSa","pad"]) {Some(("6.2.191",4))}
        else if (tat||bahu) && a(&["ni"]) && artha(SA::NotConcealed) && u(&["mUla","akza","tfRa"]) {Some(("6.2.192",4))}
        else if tat && artha(SA::RitualDue) && u(&["aSva","hastin","go"]) && a(&["yAjYika","vEyAkaraRa","mAtula","pitfvya"]) {Some(("6.2.65",0))}
        else if tat && artha(SA::DutyEngagement) && a(&["go","aSva"]) && u(&["ballava","maRinda","saNKya"]) {Some(("6.2.66",0))}
        else if tat && artha(SA::Derision) && u(&["vAtsya","sOSruta","mARava","brAhmaRa","pARinIya","cArAyaRIya"]) {Some(("6.2.69",0))}
        else if tat && mixed && u(&["mEreya"]) && a(&["guqa","maDu"]) {Some(("6.2.70",0))}
        else if tat && artha(SA::FoodPurpose) && a(&["BikzA","SrARA","BAjI"]) && u(&["kaMsa"]) {Some(("6.2.71",0))}
        else if tat && artha(SA::Livelihood) && u(&["leKaka","SoDaka","kAraka"]) && a(&["danta","naKa","avaskara","ramaRIya"]) {Some(("6.2.73",0))}
        else if tat && artha(SA::EasternGame) && u(&["BaYjikA","pracAyikA"]) && a(&["SAla","tAla"]) {Some(("6.2.74",0))}
        else if tat && artha(SA::AppointedOffice) && u(&["DAra","grAha"]) && a(&["Cattra","Catra","tURIra","kamaRqalu","BfNgAra"]) {Some(("6.2.75",0))}
        else if tat && artha(SA::Craftsperson) && u(&["vAya"]) && a(&["tantu","tunna","vAla"]) {Some(("6.2.76",0))}
        else if tat && named && u(&["vAya"]) && a(&["tantu","vAla"]) {Some(("6.2.77",0))}
        else if tat && !artha(SA::Resemblance) && u(&["hArin"]) && a(&["puzpa","Pala","parRa"]) {Some(("6.2.79",0))}
        else if tat && artha(SA::Resemblance) && u(&["kroSin","rAvin","nAdin"]) && a(&["uzwra","DvANkza","Kara"]) {Some(("6.2.80",0))}
        else if tat && ((a(&["kzIra"])&&u(&["hotf"]))||(a(&["BaginI"])&&u(&["Bartf"]))||(a(&["grAma"])&&u(&["goDuh"]))||(a(&["aSva","garga"])&&u(&["trirAtra"]))) {Some(("6.2.81",0))}
        else if tat && artha(SA::Resemblance) && u(&["go","biqAla","siMha","sEnDava"]) {Some(("6.2.72",0))}
        else if tat && u(&["pAla"]) && a(&["go","tanti","yava"]) {Some(("6.2.78",0))}
        else if tat && u(&["ja"]) && purva.num_vowels()>2 {Some(("6.2.83",1))}
        else if tat && u(&["ja"]) && (a(&["kASa","tuza","BrAzwra","vawa"])||purva.antya().is_some_and(|c|"AIU".contains(c))) {Some(("6.2.82",0))}
        else if tat && u(&["grAma"]) && artha(SA::NonResidentGroup) {Some(("6.2.84",0))}
        else if tat && u(&["SAlA","SAla"]) && purva.has_u_in(gana::CHATRYADI) {Some(("6.2.86",0))}
        else if tat && genitive && uttara.has_u_in(gana::GHOSHADI) {Some(("6.2.85",0))}
        else if tat && u(&["prasTa"]) && purva.has_u_in(gana::MALADI) {Some(("6.2.88",0))}
        else if tat && u(&["prasTa"]) && !purva.is_vrddha() && !purva.u.as_ref().and_then(|t|t.chars().find(|c|crate::sounds::is_ac(*c))).is_some_and(|c|"AEO".contains(c)) && !purva.has_u_in(gana::KARKYADI) {Some(("6.2.87",0))}
        else if tat && u(&["nagara"]) && artha(SA::NonNorthernPlace) && !a(&["mahat","nava"]) {Some(("6.2.89",0))}
        else if tat && u(&["arma"]) && (2..=3).contains(&purva.num_vowels()) && !a(&["mahat","nava"]) && a(&["datta","gupta","kukkuwa","vAyasa"]) {Some(("6.2.90",0))}
        else if tat && a(&["sarva"]) && artha(SA::QualityEntirety) {Some(("6.2.93",2))}
        else if tat && named && u(&["giri","nikAya"]) {Some(("6.2.94",2))}
        else if tat && mixed && u(&["udaka"]) {Some(("6.2.96",2))}
        else if tat && u(&["pura"]) && a(&["arizwa","gOqa"]) {Some(("6.2.100",2))}
        else if tat && u(&["pura"]) && artha(SA::EasternUsage) {Some(("6.2.99",2))}
        else if tat && u(&["bila"]) && a(&["kusUla","kUpa","kumBa","SAlA"]) {Some(("6.2.102",2))}
        else if tat && u(&["paYcAla","cAnarAwa","kfzRamfttikA"]) && a(&["pUrva","apara"]) {Some(("6.2.103",2))}
        else if bahu && named && u(&["mitra","ajina"]) && !a(&["viSva"]) {Some(("6.2.165",4))}
        else if bahu && named && u(&["udara","aSva","izu"]) {Some(("6.2.107",2))}
        else if bahu && artha(SA::Derision) && u(&["udara","aSva","izu"]) {Some(("6.2.108",2))}
        else if bahu && named && a(&["viSva"]) && !u(&["mitra","ajina"]) {Some(("6.2.106",2))}
        else if bahu && u(&["banDu"]) && a(&["gArgI","vAtsI"]) {Some(("6.2.109",2))}
        else if bahu && u(&["karRa"]) && a(&["Sukla","kfzRa","Sveta"]) {Some(("6.2.112",3))}
        else if bahu && u(&["karRa"]) && (named||artha(SA::Resemblance)) {Some(("6.2.113",3))}
        else if bahu && u(&["kaRWa","pfzWa","grIvA","jaNGA"]) && (named||artha(SA::Resemblance)) {Some(("6.2.114",3))}
        else if bahu && u(&["SfNga"]) && (named||artha(SA::Resemblance)||artha(SA::LifeStage)) {Some(("6.2.115",3))}
        else if bahu && a(&["naY"]) && u(&["jara","mara","mitra","mfta"]) {Some(("6.2.116",3))}
        else if bahu && a(&["su"]) && uttara.u.as_ref().is_some_and(|t|t.ends_with("man")||t.ends_with("as")) && !u(&["loman","uzas"]) {Some(("6.2.117",3))}
        else if bahu && a(&["su"]) && uttara.has_u_in(gana::KRATVADI) {Some(("6.2.118",3))}
        else if tat && artha(SA::Derision) && u(&["cela","Kewa","kawuka","kARqa"]) {Some(("6.2.126",3))}
        else if tat && !sp.p.is_karmadharaya() && u(&["vargya","pakzya","pUgya","gaRya"]) {Some(("6.2.131",3))}
        else if tat && genitive && u(&["putra"]) && a(&["kORawi","dAmaka","mAhizaka"]) {Some(("6.2.132",3))}
        else if tat && genitive && uttara.has_u_in(gana::CURNADI) && a(&["mudga","masUra"]) {Some(("6.2.134",3))}
        else if tat && genitive && u(&["kARqa","cIra","palala","sUpa","SAka","kUla"]) && a(&["darBa","Sara","kuSa","tila","mudga","mUlaka","nadI","samudra"]) {Some(("6.2.135",3))}
        else if tat && u(&["kuRqa"]) && artha(SA::ForestMeaning) {Some(("6.2.136",3))}
        else if tat && u(&["puRya"]) && sp.p.terms()[i_purva+1..i_uttara].iter().any(|t|t.is_sup()&&t.has_tag(T::V7)) {Some(("6.2.152",4))}
        else if tat && u(&["Una","vikala","kalaha"]) && sp.p.terms()[i_purva+1..i_uttara].iter().any(|t|t.is_sup()&&t.has_tag(T::V3)) {Some(("6.2.153",4))}
        else if avyaya && u(&["kUla","tIra","tUla","mUla","SAlA","akza","sama"]) {Some(("6.2.121",3))}
        else if dvigu && u(&["kaMsa","manTa","SUrpa","pAyya","kARqa"]) {Some(("6.2.122",3))}
        else if tat && artha(SA::Resemblance) && u(&["cIra"]) {Some(("6.2.127",3))}
        else if tat && mixed && u(&["palala","sUpa","SAka"]) {Some(("6.2.128",3))}
        else if tat && named && u(&["kUla","sUda","sTala","karza"]) {Some(("6.2.129",3))}
        else if tat && !sp.p.is_karmadharaya() && u(&["rAjya"]) && !purva.is_avyaya() {Some(("6.2.130",3))}
        else if bahu && artha(SA::BodyPart) && u(&["muKa"]) && !purva.is_avyaya() && !a(&["go","mahat","sTUla","muzwi","pfTu","vatsa","prAc","pratyaYc"]) {Some(("6.2.167",4))}
        else if bahu && artha(SA::PermanentBodyPart) && pradi && u(&["pfzWa","udara","lalAwa"]) {Some(("6.2.177",4))}
        else if pradi && u(&["vana"]) {Some(("6.2.178",4))}
        else if (pradi || (tat && purva.has_text("pary"))) && u(&["antar","anta"]) && !a(&["ni","vi"]) {Some(("6.2.180",4))}
        else if tat && a(&["aDi"]) && artha(SA::Superposed) {Some(("6.2.188",4))}
        else if tat && a(&["prati"]) && u(&["aMSu","jana","rAjan","uzwra","Kewaka","ajira","ArdrA","SravaRa","kfttikA","arDa","pura"]) {Some(("6.2.193",4))}
        else if tat && a(&["upa"]) && (uttara.num_vowels()==2||u(&["ajina"])) && !u(&["gOra","tEza","nEza","tEwa","lawa","lowa","jihvA","kfzRA","kanyA","guqa","kalya","pAda"]) {Some(("6.2.194",4))}
        else if tat && a(&["su"]) && artha(SA::Derision) {Some(("6.2.195",4))}
        else {None};
        if let Some((code,scope))=rule {
            // Retain the governing adhikara as an executable scope trace.
            let (i,func,governor):(usize,fn(&mut Term),Option<&str>)=match scope {
                0=>(i_purva,set_adi_udatta,Some("6.2.64")),
                1=>(i_purva,set_upadha_udatta,None),
                2=>(i_purva,set_antya_udatta,Some("6.2.92")),
                3=>(i_uttara,set_adi_udatta,Some("6.2.111")),
                5=>(i_uttara,set_upadha_udatta,None),
                6=>(i_uttara,set_antya_udatta,None),
                7=>(i_purva,set_antya_udatta,None),
                8=>(i_purva,set_adi_udatta,None),
                _=>(i_uttara,set_antya_udatta,Some("6.2.143")),
            };
            // YaN and other non-coalescing boundary changes need their own accent projection.
            // Do not misattribute a preceding syllable as the lost final vowel.
            if scope==2 && vowel_boundary_loss && !fused {return Some(());}
            if let Some(g)=governor {sp.p.step(g);}
            if scope==2 && fused {
                // The coalesced vowel is stored on the second member after sandhi.
                sp.reset_svaras(code,i_uttara,set_adi_udatta);
                sp.p.run_at("8.2.5",i_uttara,set_adi_udatta);
                if code=="6.2.96" {
                    sp.p.optional_run_at("8.2.6",i_uttara,|t|t.set_svara(Svarita(0)));
                }
            } else {sp.reset_svaras(code,i,func);}
            return Some(());
        }
    }

    // Inherited accents for attested lexical bases.  Unlike the generic
    // Phit fallback, these retain the lexical accent described by the
    // Kashika, including svarita. Do not guess accents for unlisted bases.
    if purva.num_vowels()>0 && uttara.num_vowels()>0 &&
        sp.p.terms().iter().filter(|t|t.is_samasa()).count()==1 &&
        (!purva.has_tag(T::FlagAntyaAcSandhi) || purva.has_u_in(&["devatA","aSva"])) {
        let tat=sp.p.has_tag(PT::Tatpurusha);
        let bahu=sp.p.has_tag(PT::Bahuvrihi);
        let dvigu=sp.p.has_tag(PT::Dvigu);
        let avyaya=sp.p.has_tag(PT::Avyayibhava);
        let karma=sp.p.is_karmadharaya();
        let artha=|a|sp.p.has_artha(Artha::Samasa(a));
        let u=|xs:&[&str]|uttara.has_u_in(xs)||uttara.has_text_in(xs);
        let a=|xs:&[&str]|purva.has_u_in(xs)||purva.has_text_in(xs);
        let case=|v|sp.p.terms()[i_purva+1..i_uttara].iter().any(|t|t.is_sup()&&t.has_tag(v));
        let craft=u(&["nApita","kulAla"]);
        let num=purva.num_vowels();
        let lexical=if a(&["pApa","kArzRa","yUpa","snAtaka","Srotriya","tulya","pAna","lohita","Samba","Dana","gamana","vacana","mUtra","rajju","aSva","prAcya","nara","senA","Buvana","vispazwa","vicitra","uzwra","SreRi","grAma","nitya","pari","prati","upa","apa","rAjan","rAja","paYcan","paYca","daSan","daSa"]) {Some(Udatta(0))}
        else if a(&["aritra","kASmIra","aDyApaka","sadfSa","niDana","devatA"]) && num>=2 {Some(Udatta(num-2))}
        else if a(&["manuzya","Arya","DAnya","Bojya","kanyA"]) {Some(Svarita(num-1))}
        else if a(&["AQya","kfzRa","go","vidyA","uccAra","kuwI","SamI","dfzad","kalApa","dOvArika","pitf","mAtf","madra","BikzA","samudra","brAhmaRa","CAtra","gfha","BU","vAc","cit","diDizU","kumAra","bahu","Uka","pUga","cakra","mahat","kzullaka","ISat","Izat","praTama","katara","katama","satata","SastrI","akza","muhUrta","SaNkulA","kiri","SastrI","sarva",]) {Some(Udatta(num-1))}
        else {None};
        // Optional alternatives explicitly assign the competing compound-final
        // accent; no reliance on a coincidentally accented input.
        let choice:Option<(&str,bool,bool)>=
        if tat && artha(SA::MeasureMeaning) && a(&["prAcya"]) && u(&["saptaSama"]) {Some(("6.2.12",false,false))}
        else if tat && (sp.p.has_tag(PT::Napumsaka)||uttara.pada_linga()==Some(Linga::Napumsaka)) && u(&["mAtra","upajYA","upakrama","CAyA"]) {Some(("6.2.14",false,false))}
        else if tat && artha(SA::Possibility) && u(&["ASaNka","AbADa","nedIyas"]) {Some(("6.2.21",false,false))}
        else if tat && artha(SA::FormerState) && u(&["pUrva"]) {Some(("6.2.22",false,false))}
        else if tat && u(&["aDyakza"]) && a(&["aSva"]) {Some(("6.2.67",true,false))}
        else if karma && a(&["pApa"]) && craft && artha(SA::Derision) {Some(("6.2.68",true,false))}
        else if tat && u(&["pati"]) && artha(SA::Sovereignty) && a(&["BU","vAc","cit","diDizU"]) {Some(("6.2.19",false,true))}
        else if tat && u(&["pati"]) && artha(SA::Sovereignty) && a(&["Buvana"]) {Some(("6.2.20",true,false))}
        else if tat && a(&["Izat"]) && u(&["kaqAra","piNgala"]) {Some(("6.2.54",true,false))}
        else if karma && a(&["praTama"]) && artha(SA::RecentAcquisition) {Some(("6.2.56",true,false))}
        else if karma && a(&["katara","katama"]) {Some(("6.2.57",true,false))}
        else if karma && a(&["Arya"]) && u(&["brAhmaRa","kumAra"]) {Some(("6.2.58",true,false))}
        else if karma && a(&["rAjan","rAja"]) && u(&["brAhmaRa","kumAra"]) {Some(("6.2.59",true,false))}
        else if tat && case(T::V6) && a(&["rAjan","rAja"]) && u(&["pratyenas"]) {Some(("6.2.60",true,false))}
        
        else if tat && a(&["grAma"]) && craft {Some(("6.2.62",true,false))}
        else if tat && a(&["rAjan","rAja"]) && craft && artha(SA::Praise) {Some(("6.2.63",true,false))}
        else if dvigu && u(&["dizwi","vitasti"]) {Some(("6.2.31",true,false))}
        else if dvigu && a(&["bahu"]) && u(&["kapAla","BagAla","SarAva","varza"]) {Some(("6.2.30",true,false))}
        else if dvigu && u(&["kapAla","BagAla","SarAva","varza"]) {Some(("6.2.29",false,false))}
        else if tat && case(T::V7) && u(&["sidDa","Suzka","pakva","banDa"]) && artha(SA::NonTemporalLocation) {Some(("6.2.32",false,false))}
        else if avyaya && ((a(&["pari","apa"])&&artha(SA::ExcludedRegion)) || (a(&["pari","prati","upa","apa"])&&artha(SA::DayNightPart))) {Some(("6.2.33",false,false))}
        else if karma && a(&["mahat"]) && u(&["vrIhi","aparAhRa","gfzwi","izvAsa","jAbAla","BAra","BArata","hElihila","rOrava","pravfdDa"]) {Some(("6.2.38",false,false))}
        else if karma && a(&["kzullaka","mahat"]) && u(&["vESvadeva"]) {Some(("6.2.39",false,false))}
        else if tat && a(&["uzwra"]) && u(&["sAdi","vAmi"]) {Some(("6.2.40",false,false))}
        else if tat && a(&["go"]) && u(&["sAda","sAdi","sAraTi"]) {Some(("6.2.41",false,false))}
        else if tat && case(T::V4) && u(&["arTa"]) {Some(("6.2.44",false,false))}
        else if tat && case(T::V4) && u(&["hita","rakzita"]) {Some(("6.2.45",false,false))}
        else if karma && u(&["kfta"]) && a(&["SreRi","Uka","pUga","niDana"]) {Some(("6.2.46",false,false))}
        else if karma && a(&["kumAra"]) && u(&["SramaRA","kulawA","tApasI"]) {Some(("6.2.26",false,false))}
        else if tat && artha(SA::QualityIntensification) && a(&["vispazwa","vicitra"]) && u(&["kawuka","lavaRa"]) {Some(("6.2.24",false,false))}
        else if karma && artha(SA::ActionMeaning) && u(&["SrezWa","Sreyas","jyezWa","jyAyas","avama","kanizWa","kanIyas","pApizWa","pApIyas"]) {Some(("6.2.25",false,false))}
        else if tat && artha(SA::Proximity) && u(&["saviDa","sanIqa","samaryAda","saveSa","sadeSa"]) {Some(("6.2.23",false,false))}
        else if tat && artha(SA::Sovereignty) && u(&["pati"]) {Some(("6.2.18",false,false))}
        else if tat && artha(SA::OwnedProperty) && u(&["svAmin"]) {Some(("6.2.17",false,false))}
        else if tat && artha(SA::IntenseAffection) && u(&["suKa","priya"]) {Some(("6.2.16",false,false))}
        else if tat && artha(SA::FutureBenefit) && u(&["suKa","priya"]) {Some(("6.2.15",false,false))}
        else if tat && artha(SA::TradeDestinationOrGoods) && u(&["vARija"]) {Some(("6.2.13",false,false))}
        else if tat && artha(SA::Resemblance) && u(&["sadfSa","pratirUpa"]) {Some(("6.2.11",false,false))}
        else if tat && artha(SA::ClassName) && u(&["aDvaryu","kazAya"]) {Some(("6.2.10",false,false))}
        else if tat && artha(SA::FreshNonSeasonal) && u(&["SArada"]) {Some(("6.2.9",false,false))}
        else if tat && artha(SA::WindShelter) && u(&["nivAta"]) {Some(("6.2.8",false,false))}
        else if tat && artha(SA::Pretext) && u(&["pada"]) {Some(("6.2.7",false,false))}
        else if tat && artha(SA::Obstruction) && u(&["cira","kfcCra"]) {Some(("6.2.6",false,false))}
        else if tat && artha(SA::InheritanceShare) && u(&["dAyAda"]) {Some(("6.2.5",false,false))}
        else if tat && artha(SA::MeasureMeaning) && u(&["gADa","lavaRa"]) {Some(("6.2.4",false,false))}
        else if karma && a(&["kfzRa","lohita"]) && u(&["sAraNga","kalmAza"]) {Some(("6.2.3",false,false))}
        else if tat && ((karma&&a(&["tulya","sadfSa"])) || case(T::V3)||case(T::V7)||case(T::V2)||artha(SA::Resemblance)) {Some(("6.2.2",false,false))}
        else if bahu && a(&["kArzRa","yUpa","snAtaka","Srotriya","aDyApaka","manuzya"]) {Some(("6.2.1",false,false))}
        else {None};
        if let (Some((code,optional,block)),Some(accent))=(choice,lexical) {
            if block {
                sp.reset_svaras(code,i_uttara,set_antya_udatta);
            } else {
                if optional {
                    // Competing compound-final accent without claiming a rule
                    // whose general implementation remains incomplete.
                    set_anudattas(sp.p,0,sp.p.terms().len()-1);
                    sp.p.set(i_uttara,set_antya_udatta);
                    sp.p.optional_run(code,|p|{
                        set_anudattas(p,0,p.terms().len()-1);
                        p.set(i_purva,|t|t.set_svara(accent.clone()));
                    });
                } else {
                    sp.p.run(code,|p|{
                        set_anudattas(p,0,p.terms().len()-1);
                        p.set(i_purva,|t|t.set_svara(accent.clone()));
                    });
                }
            }
            return Some(());
        }
    }

    if sp.p.is_karmadharaya() {
        if purva.has_text("kumAra") && uttara.has_text("pratyenas") {
            // ku/mArapratyenAH
            sp.reset_svaras("6.2.27", i_purva, set_adi_udatta);
        }
    } else if purva.is_upasarga() && uttara.has_u("vana") {
        // pravana/H
        sp.mark_antya_udatta("6.2.178", i_uttara);
    } else if purva.has_u("antar") && uttara.has_u("vana") {
        // antarvaRa/H
        sp.reset_svaras("6.2.179", i_uttara, set_antya_udatta);
    } else if purva.is_upasarga() && uttara.has_u("antar") {
        if purva.is_any_upasarga(&[U::ni, U::vi]) {
            sp.p.step("6.2.181");
        } else {
            // prAnta/H
            sp.mark_antya_udatta("6.2.180", i_uttara);
        }
    } else if purva.is(U::aBi) && uttara.has_u("muKa") {
        // aBimuKa/H
        sp.mark_antya_udatta("6.2.185", i_uttara);
    } else if purva.is(U::apa) && uttara.has_u("muKa") {
        // apawmuKa/H
        sp.mark_antya_udatta("6.2.186", i_uttara);
    } else if purva.is(U::apa)
        && uttara.has_u_in(&[
            "sPiga", "pUta", "vIRA", "aYjas", "aDvan", "kukzi", "sIra", "nAman",
        ])
    {
        // apasPiga/m
        sp.mark_antya_udatta("6.2.187", i_uttara);
    }

    Some(())
}

pub fn run(p: &mut Prakriya) {
    phit_sutraani::run(p);

    // First pass to add basic svaras. Components are:
    // - dhatus
    // - pratipadikas
    // - pratyayas
    // - agamas (ignore?)
    for i in 0..p.terms().len() {
        let t = p.get(i).expect("ok");
        if t.is_pratyaya() {
            if t.is_sup() || t.has_tag(T::pit) {
                p.run_at("3.1.4", i, |t| t.set_svara(Anudatta));
            } else {
                p.run_at("3.1.3", i, |t| t.set_svara(Udatta(0)));
            }
        }
    }

    let mut prakriya = SvaraPrakriya::new(p);
    let sp = &mut prakriya;
    for i in 0..sp.p.terms().len() {
        // Check terms that have a vowel because svaras apply only to vowels.
        if sp.p.has(i, |t| !t.is_empty() && t.num_vowels() > 0) {
            let state = run_at(sp, i);
            if matches!(state, Some(SvaraState::Break)) {
                break;
            }
        }
    }

    run_for_samasa(sp);
    run_gati_krdanta_svara(sp);
    run_directional_vrddhi_svara(sp);

}

/// Accent of a single immediately preceding gati with a retained typed krt suffix.
/// Multiple/nested gati and compound embedding require an independent scope pass.
fn run_gati_krdanta_svara(sp: &mut SvaraPrakriya) -> Option<()> {
    if sp.p.terms().iter().any(|t|t.is_samasa() || t.is_tin()) {return None;}
    let i_d=sp.p.find_first_where(|t|t.is_dhatu())?;
    let i_g=sp.p.find_prev_where(i_d,|t|!t.is_empty())?;
    if i_g!=0 || !sp.p.has(i_g,|t|t.is_upasarga()||t.is_gati()) {return None;}
    let i_k=sp.p.find_last_where(|t|t.is_krt())?;
    let g=sp.p.get(i_g)?;
    let k=sp.p.get(i_k)?;
    let prefix=[U::pra,U::pari,U::aBi,U::anu,U::parA,U::ni,U::aDi].into_iter().find(|u|g.is(*u))?;
    let lexical:fn(&mut Term)=if matches!(prefix,U::aBi|U::aDi) {set_antya_udatta} else {set_adi_udatta};
    if k.is(K::kta) && sp.p.has_tag(PT::Karmani) && g.num_vowels()>0 {
        sp.reset_svaras("6.2.49",i_g,lexical);
    } else if k.is_any_krt(&[K::tfn.into(),K::tumun.into(),K::ktin.into()]) && g.num_vowels()>0 {
        sp.reset_svaras("6.2.50",i_g,lexical);
    } else if k.is(K::tavE) && g.num_vowels()>0 && k.num_vowels()>0 && sp.p.is_chandasi() {
        sp.p.run("6.2.51",|p|{
            set_anudattas(p,0,p.terms().len()-1);
            p.set(i_g,lexical);
            p.set(i_k,set_antya_udatta);
        });
    } else if k.is(K::kvin) && sp.p.has(i_d,|t|t.has_u_in(&["ancu~","ancu~^"])) {
        if matches!(prefix,U::pra|U::parA) {
            if g.num_vowels()>0 {
                sp.reset_svaras("6.2.52",i_g,lexical);
                if prefix==U::pra && sp.p.has(i_g,|t|t.has_tag(T::FlagAntyaAcSandhi)) {
                    sp.p.optional_run_at("8.2.6",i_g,|t|t.set_svara(Svarita(0)));
                }
            }
            else if sp.p.has(i_d,|t|t.num_vowels()>0) {sp.reset_svaras("6.2.52",i_d,set_adi_udatta);}
        } else if prefix==U::ni && g.num_vowels()==0 && sp.p.has(i_d,|t|t.num_vowels()>0) {
            sp.reset_svaras("6.2.53",i_d,set_adi_udatta);
            sp.p.run_at("8.2.4",i_d,|t|t.set_svara(Svarita(0)));
        }
    }
    Some(())
}

/// 6.2.105 requires actual uttarapada-vrddhi provenance, not merely a long vowel.
/// The bounded district forms are those admitted by 7.3.12-13 in this engine.
fn run_directional_vrddhi_svara(sp: &mut SvaraPrakriya) -> Option<()> {
    sp.p.find_first_with_tag(T::FlagDirectionalUttarapadaVrddhi)?;
    let i=sp.p.find_first_where(|t|t.num_vowels()>0)?;
    let first=sp.p.get(i)?;
    let prefix=["sarva","pUrva","apara","dakziRa"].into_iter().find(|x|first.text.starts_with(x))?;
    let vowel=prefix.chars().filter(|c|crate::sounds::is_ac(*c)).count().checked_sub(1)?;
    sp.p.run("6.2.105",|p|{
        set_anudattas(p,0,p.terms().len()-1);
        p.set(i,|t|t.set_svara(Udatta(vowel)));
    });
    Some(())
}
