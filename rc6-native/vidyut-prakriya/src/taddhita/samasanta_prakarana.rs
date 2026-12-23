/*
Implements the taddhita rules in the "samAsAntAH" section of pada 5.4.

(5.4.68 - 5.4.160)
*/
use crate::args::Taddhita;
use crate::args::Taddhita::*;
use crate::args::{Artha, SamasaArtha};
use crate::core::Rule::Varttika;
use crate::core::Tag::Nadi;
use crate::core::{Prakriya, Rule, Term};
use crate::core::{PrakriyaTag as PT, PrakriyaTag};
use crate::ganapatha as gana;
use crate::it_samjna;
use crate::sounds::{s, Set};

const CU: Set = s(&["cu~"]);
const JHAY: Set = s(&["Jay"]);

impl Prakriya {
    pub(crate) fn is_bahuvrihi(&self) -> bool {
        self.has_tag(PT::Bahuvrihi)
    }

    pub(crate) fn is_tatpurusha(&self) -> bool {
        self.has_tag(PT::Tatpurusha)
    }

    pub(crate) fn is_avyayibhava(&self) -> bool {
        self.has_tag(PT::Avyayibhava)
    }

    fn is_samahara_dvandva(&self) -> bool {
        self.has_tag(PT::Dvandva) && self.has_tag(PT::Samahara)
    }
}

fn add(rule: impl Into<Rule>, p: &mut Prakriya, taddhita: Taddhita) -> bool {
    let i_antya = p
        .find_last_where(|t| t.is_pratipadika_or_nyapu())
        .expect("ok");
    let rule = rule.into();
    // Insert after pratipadika but before any subantas
    p.run(rule, |p| p.insert_after(i_antya, taddhita));
    it_samjna::run(p, i_antya + 1).expect("should never fail");
    p.add_tag_at("5.4.68", i_antya + 1, crate::core::Tag::Samasanta);

    true
}

fn optional_add(rule: impl Into<Rule>, p: &mut Prakriya, taddhita: Taddhita) -> bool {
    p.optionally(rule.into(), |rule, p| {
        add(rule, p, taddhita);
    })
}

/// Adds `kap` by one of the rules 5.4.151 - 5.4.154, unless 5.4.155 *na saṃjñāyām* blocks it.
fn add_kap(rule: &'static str, p: &mut Prakriya, optional: bool) {
    if p.has_artha(Artha::Samasa(SamasaArtha::Samjnayam)) {
        // vyUQoraska, padmanABa, ...: the samasa is a name.
        p.step("5.4.155");
    } else if optional {
        optional_add(rule, p, kap);
    } else {
        add(rule, p, kap);
    }
}

/// Stems of the *uraḥprabhṛti* entries that the gana lists only in a particular singular form
/// (pumān, anaḍvān, payaḥ, nauḥ, lakṣmīḥ, śāliḥ). These take *kap* only when the uttarapada is
/// ekavacana.
const URAH_EKAVACANA_STEMS: &[&str] = &["pums", "anaquh", "payas", "nO", "lakzmI", "SAli"];

/// The (purva, uttara) pairs that take `ac` by 5.4.77 *acaturavicaturasucatura...*.
///
/// Some of the sutra's items are listed as single words (e.g. `strIpuMsa`). Here we model each as
/// the samasa that produces it.
///
/// TODO: the other items: `upaSuna`, `goszWa`, and `Sva`.
const AC_5_4_77: &[(&[&str], &[&str])] = &[
    (&["a", "vi", "su"], &["catur"]),
    (&["strI"], &["pums"]),
    (&["fk"], &["sAman", "yajus"]),
    (&["vAc"], &["manas"]),
    (&["naktam", "rAtrim", "ahar"], &["divA"]),
    (&["akzi"], &["BrU"]),
    (&["dAra"], &["go"]),
    (&["Uru", "pAda", "pad"], &["azWIvat"]),
    (&["sa"], &["rajas"]),
    (&["nis"], &["Sreyas"]),
    (&["puruza", "dvi", "tri"], &["Ayus"]),
    (&["jAta", "mahat", "vfdDa"], &["ukzan"]),
];

fn takes_ac_by_5_4_77(purva: &Term, uttara: &Term) -> bool {
    AC_5_4_77
        .iter()
        .any(|(ps, us)| purva.has_text_in(*ps) && uttara.has_text_in(*us))
}

/// Returns the text of the uttarapada that ends at `i_uttara`.
///
/// The uttarapada can have several terms (a dhatu and its krt, for example), so this joins every
/// term after the previous sup.
fn uttarapada_text(p: &Prakriya, i_uttara: usize) -> String {
    let start = (0..i_uttara)
        .rev()
        .find(|&i| p.terms()[i].is_sup())
        .map_or(0, |i| i + 1);
    p.terms()[start..=i_uttara]
        .iter()
        .map(|t| t.text.as_str())
        .collect()
}

pub fn run(p: &mut Prakriya) -> Option<()> {
    let i_uttara = p.find_last_where(|t| t.is_pratipadika_or_nyapu())?;
    let i_purva = p.find_prev_where(i_uttara, |t| t.is_pratipadika_or_nyapu())?;

    let purva = p.get(i_purva)?;
    let uttara = p.get(i_uttara)?;

    use SamasaArtha::*;
    let meaning = |context: SamasaArtha| p.has_artha(Artha::Samasa(context));
    let praise = meaning(Praise);
    let derision = meaning(Derision);
    let approx = meaning(ApproximateNumber);
    let nonaxle = meaning(NonAxle);
    let length = meaning(LongitudinalExtent);
    let principal = meaning(PrincipalMember);
    let named = meaning(Samjnayam) || meaning(ClassName);
    let inanimate = meaning(InanimateComparison);
    let eastern = meaning(EasternUsage);
    let regional = meaning(RegionalBrahmin);
    let wooden = meaning(WoodenImplement);
    let small = meaning(SmallQuantity);
    let resemblance = meaning(Resemblance);
    let stage = meaning(LifeStage);
    let mountain = meaning(NamedMountain);
    let body = meaning(BodyPart);
    let weaving = meaning(CompletedWeaving);
    let age = meaning(AgeByTeeth);
    let prefixed_path = meaning(PrefixedPath);
    let altar = meaning(AltarExtent);
    let ordinal = meaning(PrincipalOrdinal);
    let wound = meaning(HunterWound);
    let reciprocal = meaning(ReciprocalAction);
    let paired = meaning(PairedInstrument);
    let foot = meaning(NamedFeminineFoot);
    let number = purva.is_sankhya();
    let prefix = purva.is_upasarga() || purva.text.parse::<crate::args::Upasarga>().is_ok();
    let dvigu = p.has_tag(PT::Dvigu);
    let samahara = p.has_tag(PT::Samahara);
    let neuter = uttara.pada_is_napumsaka() == Some(true);
    let female = p.has_tag(PT::Stri);

    if takes_ac_by_5_4_77(purva, uttara) {
        // acatura, strIpuMsa, ...
        add("5.4.77", p, ac);
        // The sutra lists these items as complete words, so the `s` of `Ayus` and `yajus` is `z`
        // (puruzAyuza, fgyajuza) and `pums` is `puMs` (strIpuMsa).
        let uttara = p.get(i_uttara)?;
        let purva = p.get(i_purva)?;
        if uttara.has_text_in(&["Ayus", "yajus"]) {
            p.set(i_uttara, |t| t.set_antya("z"));
        } else if uttara.has_text("pums") {
            p.set(i_uttara, |t| t.set_text("puMs"));
        } else if purva.has_text("pAda") {
            p.set(i_purva, |t| t.set_text("pad"));
            p.set(i_uttara, |t| t.set_text("azWIv"));
        } else if uttara.has_text("azWIvat") {
            p.set(i_uttara, |t| t.set_text("azWIv"));
        }
    } else if !p.is_bahuvrihi() && praise && purva.has_text_in(&["su","ati"])
        && uttara.has_text_in(&["rAjan","go","saKi"]) {
        p.step("5.4.69");
    } else if !p.is_bahuvrihi()
        && (derision || (p.artha().is_none() && p.has_tag(PT::Karmadharaya)))
        && purva.has_text("kim")
        && uttara.has_text_in(&["rAjan","go","saKi"])
    {
        // The explicit kim-karmadharaya construction is selected by 2.1.64.
        // Its conventional derisive reading licenses this local exception;
        // do not attach a semantic tag or override a supplied other sense.
        p.step("5.4.70");
    } else if p.is_tatpurusha() && (purva.has_u("naY") || purva.has_text("a"))
        && uttara.has_text_in(&["rAjan","go","saKi","paTin"]) {
        if uttara.has_text("paTin") {
            if !p.optionally("5.4.72", |rule,p| p.step(rule)) { add("5.4.74",p,ac); }
        } else { p.step("5.4.71"); }
    } else if p.is_bahuvrihi() && approx && uttara.is_sankhya()
        && !uttara.has_text_in(&["bahu","gaRa"]) {
        add("5.4.73",p,qac);
    } else if nonaxle && uttara.has_text_in(&["fk","pur","ap","Dur","paTin"]) {
        add("5.4.74",p,ac);
    } else if p.is_avyayibhava() && purva.has_text("prati") && uttara.has_text("uras") {
        add("5.4.82",p,ac);
    } else if p.is_avyayibhava() && length && purva.has_text("anu") && uttara.has_text("go") {
        add("5.4.83",p,ac);
    } else if altar && purva.has_text_in(&["dvis","tris"]) && uttara.has_text("tAvat") {
        add("5.4.84",p,ac);
        p.run_at("5.4.84",i_uttara,|t| t.set_text("tAv"));
    } else if prefixed_path && prefix && uttara.has_text("aDvan") {
        add("5.4.85",p,ac);
    } else if p.is_tatpurusha() && (number || purva.is_avyaya() || purva.is_upasarga())
        && uttara.has_text("aNguli") {
        add("5.4.86",p,ac);
    } else if (p.is_tatpurusha() || p.has_tag(PT::Dvandva)) && uttara.has_text("rAtri")
        && (number || purva.is_avyaya() || purva.is_upasarga() || purva.has_text_in(&["ahan","ahar","sarva","pUrva","apara","saMKyAta","puRya"])) {
        add("5.4.87",p,ac);
    } else if uttara.has_text("varcas") {
        if purva.has_text_in(&["brahman", "hastin"]) {
            // brahmavarcasa, ...
            add("5.4.78", p, ac);
        } else if purva.has_text_in(&["pallya", "rAjan"]) {
            // pallyavarcasa, ...
            add(Varttika("5.4.78.1"), p, ac);
        }
    } else if purva.has_text_in(&["ava", "sam", "anDa"]) && uttara.has_text("tamas") {
        // avatamasam, ...
        add("5.4.79", p, ac);
    } else if purva.has_text("Svas") && uttara.has_text_in(&["vasIya", "Sreyas"]) {
        // SvovasIyam, ...
        add("5.4.80", p, ac);
    } else if purva.has_text_in(&["anu", "ava", "tapta"]) && uttara.has_text("rahas") {
        // anurahasam, ...
        add("5.4.81", p, ac);
    } else if p.is_tatpurusha() {
        if uttara.has_text("ahan") && (number || purva.is_upasarga() || purva.is_avyaya() || purva.has_text_in(&["sarva","pUrva","apara","uttama","puRya","saMKyAta"])) {
            let exception90 = purva.has_text_in(&["eka","puRya","uttama"]);
            add("5.4.91",p,wac);
            if exception90 { p.step("5.4.90"); }
            else if number && samahara { p.step("5.4.89"); }
            else { p.run_at("5.4.88",i_uttara,|t| t.set_text("ahna")); }
        } else if principal && uttara.has_text("uras") {
            add("5.4.93",p,wac);
        } else if named && uttara.has_text_in(&["anas","aSman","ayas","saras"]) {
            add("5.4.94",p,wac);
        } else if inanimate && uttara.has_text("Svan") {
            add("5.4.97",p,wac);
        } else if dvigu && uttara.has_text("nO") {
            add("5.4.99",p,wac);
        } else if eastern && (dvigu || purva.has_text("arDa")) && uttara.has_text("KArI") {
            optional_add("5.4.101",p,wac);
        } else if eastern && dvigu && purva.has_text_in(&["dvi","tri"]) && uttara.has_text("aYjali") {
            add("5.4.102",p,wac);
        } else if p.is_chandasi() && neuter && uttara.has_suffix_in(&["an","as"]) && uttara.has_text_in(&["carman","sAman","Candas"]) {
            optional_add("5.4.103",p,wac);
        } else if regional && uttara.has_text("brahman") && purva.has_text_in(&["surAzwa","surAzwra","avanti"]) {
            add("5.4.104",p,wac);
        } else if purva.has_text_in(&["ku","mahat","mahA"]) && uttara.has_text("brahman") {
            optional_add("5.4.105",p,wac);
        } else if uttara.has_text("go") {
            // paramagava, paYcagava, ...
            // TODO: the sutra excludes a samasa that has lost a taddhita (paYcagu from `paYcaBiH
            // goBiH krItaH`, 5.1.37 and 5.1.28).
            add("5.4.92", p, wac);
        } else if uttara.has_text_in(&["rAjan", "ahan", "saKi"]) {
            // mahArAja, ...
            add("5.4.91", p, wac);
        } else if purva.has_text_in(&["grAma", "kOwa"]) && uttara.has_text("takzan") {
            // grAmatakza, ...
            add("5.4.95", p, wac);
        } else if purva.has_text("ati") && uttara.has_text("Svan") {
            // atiSva
            add("5.4.96", p, wac);
        } else if uttara.has_text("sakTi") {
            // Ignore "uttama-mfga-pUrva" because by "ca" we can accept most words here.
            add("5.4.98", p, wac);
        } else if purva.has_text("arDa") && uttara.has_text("nO") {
            // arDanAvam
            add("5.4.100", p, wac);
        }
    } else if p.is_samahara_dvandva() {
        let antya = uttara.antya()?;
        if CU.contains(antya) || matches!(antya, 'd' | 'z' | 'h') {
            add("5.4.106", p, wac);
        }
    } else if p.is_avyayibhava() {
        if purva.has_text_in(&["prati", "anu", "ava"]) && uttara.has_text_in(&["sAman", "loman"]) {
            // pratisAmam, anuloma, ...
            add("5.4.75", p, ac);
        } else if uttara.has_text_in(gana::SHARADADI) {
            add("5.4.107",p,wac);
        } else if uttara.ends_with("an") && neuter {
            optional_add("5.4.109",p,wac);
        } else if uttara.has_text_in(&["nadI","pOrRamAsI","AgrahAyaRI"]) {
            optional_add("5.4.110",p,wac);
        } else if uttara.ends_with("an") {
            // uparAjam, ...
            add("5.4.108", p, wac);
        } else if uttara.has_antya(JHAY) {
            // upasamiDa, upasamit, ...
            optional_add("5.4.111", p, wac);
        } else if uttara.has_text("giri") {
            // antargiram, antargiri, ...
            optional_add("5.4.112", p, wac);
        }
    } else if p.is_bahuvrihi() {
        if female && meaning(Samjnayam) && uttara.has_text("bAhu") {
            // Named feminine bAhu compound: retain its obligatory ūṅ path
            // (4.1.67), rather than inserting residual kap first.
            p.step("4.1.67");
        } else if ordinal && uttara.has_text_in(&["pramARI","paYcamI","daSamI"]) {
            add("5.4.116",p,ap);
        } else if wound && purva.has_text("dakziRa") && uttara.has_text("Irma") {
            p.run_at("5.4.126",i_uttara,|t| t.set_text("Irman"));
        } else if reciprocal && purva.text == uttara.text && uttara.has_text_in(&["keSa","kaca","musala","daRqa"]) {
            add("5.4.127",p,ic);
            p.run_at("5.4.127",i_purva,|t| t.set_antya("A"));
        } else if paired && number && purva.has_text("dvi") && uttara.has_text_in(&["daRqa","musala"]) {
            add("5.4.128",p,ic);
        } else if foot && female && uttara.has_text("pAda") && purva.has_text_in(&["kumBa","Sata","azwan","jAla","eka","mAlA","muni","goDA","go","kalaSI","Gfta","dAsI","nis","Ardra","kuRa","kfzRa","droRa","dru","Sakft","sUpa","paYcan","arva","stana"]) {
            p.run_at("5.4.139",i_uttara,|t| {t.set_text("pad");t.add_tag(crate::core::Tag::fdit);});
        } else if named && female && uttara.has_text("danta") {
            p.run_at("5.4.143",i_uttara,|t| {t.set_text("dat");t.add_tag(crate::core::Tag::fdit);});
        } else if named && uttara.has_text("danta") && purva.has_text_in(&["SyAva","aroka"]) {
            p.optional_run_at("5.4.144",i_uttara,|t| {t.set_text("dat");t.add_tag(crate::core::Tag::fdit);});
        } else if named && uttara.has_text("danta") && (purva.ends_with("agra") || purva.has_text_in(&["SudDa","SuBra","vfza","varAha"])) {
            p.optional_run_at("5.4.145",i_uttara,|t| {t.set_text("dat");t.add_tag(crate::core::Tag::fdit);});
        } else if uttara.has_text("akzan") {
            // puzkarAkza, ...
            // TODO: the sutra excludes the sense of "seeing" (adarSanAt).
            add("5.4.76", p, ac);
        } else if uttara.has_text_in(&["akzi", "sakTi"]) {
            // lohitAkza, dIrGasakTa, ...
            // TODO: restrict `purva` to svAGga words (the sutra says "svAGgAt").
            add("5.4.113", p, zac);
        } else if wooden && uttara.has_text("aNguli") {
            add("5.4.114",p,zac);
        } else if named && !purva.has_text("sTUla") && uttara.has_text("nAsikA") {
            add("5.4.118",p,ac);
            p.run_at("5.4.118",i_uttara,|t| t.set_text("nas"));
        } else if prefix && uttara.has_text("nAsikA") {
            add("5.4.119",p,ac);
            p.run_at("5.4.119",i_uttara,|t| t.set_text("nas"));
        } else if (purva.has_text("su") && uttara.has_text_in(&["prAtar","Svas","divA"]))
            || (purva.has_text("SAri") && uttara.has_text("kukzi"))
            || (purva.has_text("catur") && uttara.has_text("aSri"))
            || (purva.has_text_in(&["eRI","aja","prozWa"]) && uttara.has_text("pAda")) {
            let replacement = match uttara.text.as_str() {
                "prAtar" => "prAt", "Svas" => "Sv", "divA" => "div",
                "kukzi" => "kukz", "aSri" => "aSr", "pAda" => "pad", _ => unreachable!()
            };
            add("5.4.120",p,ac);
            p.run_at("5.4.120",i_uttara,|t| t.set_text(replacement));
        } else if p.is_chandasi() && purva.has_text("bahu") && uttara.has_text("prajA") {
            add("5.4.123",p,asic);
            // Nipatana requires long A in the ending.
            p.run_at("5.4.123",i_uttara+1,|t| t.set_text("As"));
        } else if female && uttara.has_text("UDas") {
            p.run_at("5.4.131",i_uttara,|t| t.set_text("UDan"));
        } else if purva.has_text_in(&["dvi", "tri"]) && uttara.has_text("mUrDan") {
            // dvimUrDa, trimUrDa
            add("5.4.115", p, za);
        } else if purva.has_text_in(&["antar", "bahis"]) && uttara.has_text("loman") {
            // antarloma, bahirloma
            add("5.4.117", p, ap);
        } else if purva.is_upasarga() && uttara.has_text("nas") {
            // unnasa, ...
            add("5.4.119", p, ac);
        } else if purva.has_text_in(&["a", "dus", "su"]) && uttara.has_text_in(&["hali", "sakTi"]) {
            // ahala, ahali, ...
            optional_add("5.4.121", p, ac);
        } else if purva.has_text_in(&["a", "dus", "su"]) && uttara.has_text_in(&["prajA", "meDas"])
        {
            // aprajAH, ...
            add("5.4.122", p, asic);
        } else if uttarapada_text(p, i_uttara) == "Darma" {
            // kalyARaDarmA, ...
            // The uttarapada can be a krdanta (`Dar` + `ma`), so compare its whole text.
            // TODO: kevala
            add("5.4.124", p, anic);
        } else if purva.has_text_in(&["su", "harita", "tfRa", "soma"]) && uttara.has_text("jamBa") {
            // sujamBA, ...
            p.run_at("5.4.125", i_uttara, |t| t.set_text("jamBan"));
        } else if uttara.has_text("jAnu") {
            if purva.has_text_in(&["pra", "sam"]) {
                // prajYuH, samYjuH
                p.run_at("5.4.129", i_uttara, |t| t.set_text("jYu"));
            } else if purva.has_text("UrDva") {
                // UrDvajAnuH, UrDvajYuH
                p.optional_run_at("5.4.130", i_uttara, |t| t.set_text("jYu"));
            }
        } else if uttara.has_text("Danus") {
            // SArNgaDanvA, ...
            if named { p.optional_run_at("5.4.133", i_uttara, |t| t.set_antya("an")); }
            else { p.run_at("5.4.132", i_uttara, |t| t.set_antya("an")); }
        } else if uttara.has_text("jAyA") {
            // The feminine first member yuvati takes pumvadbhava (6.3.34).
            if purva.has_text("yuvati") {
                p.run_at("6.3.34", i_purva, |t| t.set_text("yuva"));
            }
            // niN substitutes for the final A; 6.1.66 deletes y before n.
            p.run_at("5.4.134", i_uttara, |t| t.set_antya("ni"));
            p.run_at("6.1.66", i_uttara, |t| t.find_and_replace_text("yn", "n"));
        } else if purva.has_text_in(&["ud", "pUti", "su", "suraBi"]) && uttara.has_text("ganDa") {
            // udganDi, ...
            p.run_at("5.4.135", i_uttara, |t| t.set_antya("i"));
        } else if small && uttara.has_text("ganDa") {
            p.run_at("5.4.136",i_uttara,|t| t.set_antya("i"));
        } else if resemblance && uttara.has_text("ganDa") {
            p.run_at("5.4.137",i_uttara,|t| t.set_antya("i"));
        } else if resemblance && uttara.has_text("pAda") && !purva.has_text_in(gana::HASTYADI) {
            p.run_at("5.4.138",i_uttara,|t| t.set_text("pAd"));
        } else if (purva.is_sankhya() || purva.has_text("su")) && uttara.has_text("pAda") {
            // dvipAt, ...
            p.run_at("5.4.140", i_uttara, |t| t.set_text("pAd"));
        } else if stage && uttara.has_text("kakuda") {
            p.run_at("5.4.146",i_uttara,|t| t.set_antya(""));
        } else if mountain && purva.has_text("tri") && uttara.has_text("kakuda") {
            p.run_at("5.4.147",i_uttara,|t| t.set_antya(""));
        } else if uttara.has_text("danta") && ((age && (number || purva.has_text("su"))) || p.is_chandasi()) {
            let rule = if age && (number || purva.has_text("su")) {"5.4.141"} else {"5.4.142"};
            p.run_at(rule,i_uttara,|t| t.set_text("dat"));
        } else if uttara.has_text("kAkuda") {
            if purva.has_text_in(&["ud", "vi"]) {
                // utkAkut, ...
                p.run_at("5.4.148", i_uttara, |t| t.set_antya(""));
            } else if purva.has_text("pUrRa") {
                // pUrRakAkut, pUrRakAkuda
                p.optional_run_at("5.4.149", i_uttara, |t| t.set_antya(""));
            }
        } else if purva.has_text_in(&["su", "dur", "dus"]) && uttara.has_text("hfdaya") {
            // suhfd, durhfd
            p.optional_run_at("5.4.150", i_uttara, |t| t.set_text("hfd"));
        } else if praise && uttara.has_text("BrAtf") {
            p.step("5.4.157");
        } else if p.is_chandasi() && uttara.has_antya('f') {
            p.step("5.4.158");
        } else if body && uttara.has_text_in(&["nAqI","tantrI"]) {
            p.step("5.4.159");
        } else if weaving && purva.has_text_in(&["nis","niz"]) && uttara.has_text("pravARI") {
            p.step("5.4.160");
        } else if p.nyapu_pratipadika(i_uttara).is_some_and(|base| {
            base.has_text_in(gana::URAHPRABHRTAYAH)
                || (base.has_text_in(URAH_EKAVACANA_STEMS) && uttara.is_ekavacana())
        }) {
            // vyUQoraska, ...
            add_kap("5.4.151", p, false);
        } else if p.has_tag(PrakriyaTag::Stri)
            && p.nyapu_pratipadika(i_uttara)
                .is_some_and(|base| base.text().ends_with("in"))
        {
            // Note: This bahuvrihi samasa has a Stri prakriya because the anya pada is Strilinga
            add_kap("5.4.152", p, false);
        } else if p
            .nyapu_pratipadika(i_uttara)
            .is_some_and(|base| base.has_tag(Nadi) && base.slice().iter().any(|t| t.is(Iyasun)))
        {
            // A base that has `Iyasun` (SreyasI, ...) is an exception: it does not get kap.
            // Log the rule in the prakriya though
            p.step("5.4.156");
        } else if p
            .nyapu_pratipadika(i_uttara)
            .is_some_and(|base| base.has_tag(Nadi) || base.text().ends_with("f"))
        {
            // Note: The anuvritti is intention-only i.e. a Stri Prakriya is not intended.
            // Here uttarapada is नदी-संज्ञक or word ending in ऋ
            add_kap("5.4.153", p, false);
        } else {
            add_kap("5.4.154", p, true);
        }
    }

    Some(())
}
