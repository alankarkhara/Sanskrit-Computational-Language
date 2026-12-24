//! Shared helpers for the three RV leṬ corpus regression tests
//! (`rv_let_corpus`, `rv_let_aorist_corpus`, `rv_let_perfect_corpus`).
//!
//! Each test loads a TSV of corpus forms filtered by Hellwig's
//! morpho-lexical `tense_mode` tag, then uses the helpers here to
//! convert IAST→SLP1, find candidate dhātus by lemma, and report
//! match results.

use std::collections::HashMap;
use vidyut_prakriya::args::*;
use vidyut_prakriya::dhatupatha::Dhatupatha;
use vidyut_prakriya::Vyakarana;

pub fn iast_to_slp1(s: &str) -> String {
    let mut out = String::new();
    let chars: Vec<char> = s.chars().collect();
    let mut i = 0;
    while i < chars.len() {
        let c = chars[i];
        let next = chars.get(i + 1).copied();
        if next == Some('h') {
            let asp = match c {
                'k' => Some('K'),
                'g' => Some('G'),
                'c' => Some('C'),
                'j' => Some('J'),
                'ṭ' => Some('W'),
                'ḍ' => Some('Q'),
                't' => Some('T'),
                'd' => Some('D'),
                'p' => Some('P'),
                'b' => Some('B'),
                _ => None,
            };
            if let Some(a) = asp {
                out.push(a);
                i += 2;
                continue;
            }
        }
        let m: &str = match c {
            'ā' => "A",
            'ī' => "I",
            'ū' => "U",
            'ṛ' => "f",
            'ṝ' => "F",
            'ḷ' => "x",
            'ḹ' => "X",
            'ṅ' => "N",
            'ñ' => "Y",
            'ṭ' => "w",
            'ḍ' => "q",
            'ṇ' => "R",
            'ś' => "S",
            'ṣ' => "z",
            'ṃ' => "M",
            'ḥ' => "H",
            'a' => {
                if next == Some('i') {
                    i += 1;
                    "E"
                } else if next == Some('u') {
                    i += 1;
                    "O"
                } else {
                    "a"
                }
            }
            _ => {
                out.push(c);
                i += 1;
                continue;
            }
        };
        out.push_str(m);
        i += 1;
    }
    out
}

fn clean_upadesha(s: &str) -> String {
    let stripped: String = s
        .chars()
        .filter(|c| !matches!(*c, '~' | '^' | '\\' | '`' | '!'))
        .collect();
    // Strip Pāṇinian prefix-anubandhas so dhātupāṭha keys line up with the
    // bare-root lemmas the corpus uses:
    //   - `qu` allows the krt-pratyaya `Tuc` per 3.1.90 (`qukf\Y` → kf).
    //   - `wu` allows the krt-pratyaya `aTuc` per 3.1.89. Some `wu`-prefixed
    //     entries also carry an `o` separator before the actual root letters
    //     (`wuo~Svi` → `wuoSvi`, where the root is `Svi`), so we strip the
    //     `o` ONLY when `wu` was stripped (`o`-initial roots like `oKf~`,
    //     `oRf~`, `olaqi~` must keep their leading `o`).
    if let Some(rest) = stripped.strip_prefix("qu") {
        return rest.to_string();
    }
    if let Some(rest) = stripped.strip_prefix("wu") {
        return rest.strip_prefix('o').unwrap_or(rest).to_string();
    }
    stripped
}

pub fn match_keys(upadesha: &str) -> Vec<String> {
    let cleaned = clean_upadesha(upadesha);
    let mut keys = std::collections::HashSet::new();

    let mut bases: Vec<String> = vec![cleaned.clone()];
    // Index explicitly encoded initial it markers (1.3.2, 1.3.5,
    // 1.3.9). Keep legacy keys as well; do not remove unmarked o/u or
    // conflate short and long vocalic vowels.
    let marker_stripped = upadesha.strip_prefix("Yi")
        .or_else(|| upadesha.strip_prefix("o~"))
        .or_else(|| upadesha.strip_prefix("u~"));
    if let Some(rest) = marker_stripped {
        if !rest.is_empty() {
            // The same suffix handling applies to the remaining upadesha.
            keys.extend(match_keys(rest));
        }
    }
    let trim_cons = |s: &str| -> String {
        s.trim_end_matches(|c: char| {
            matches!(
                c,
                'Y' | 'N'
                    | 'M'
                    | 'K'
                    | 'G'
                    | 'C'
                    | 'J'
                    | 'W'
                    | 'Q'
                    | 'P'
                    | 'B'
                    | 'R'
                    | 'z'
                    | 'S'
                    | 'r'
                    | 'l'
                    | 'h'
            )
        })
        .to_string()
    };
    let mut last_base = cleaned.clone();
    loop {
        let s1 = trim_cons(&last_base);
        if s1 == last_base {
            break;
        }
        bases.push(s1.clone());
        if let Some(last) = s1.chars().last() {
            if matches!(last, 'i' | 'I' | 'u' | 'U' | 'a') && s1.len() > 1 {
                let without = s1[..s1.len() - last.len_utf8()].to_string();
                if !without.is_empty() {
                    bases.push(without.clone());
                    last_base = without;
                    continue;
                }
            }
        }
        last_base = s1;
    }

    // Strip trailing vowel-anubandhas. `f`/`F`/`x`/`X` are vocalic ṛ/ṝ/ḷ/ḹ
    // and are commonly used as marker anubandhas at the end of upadeśas
    // (e.g. `ga\mx~` → `gam`, where `x` is the `xit` anubandha per the
    // luṅ-aṅ rule 3.1.55). a/i/u/I/U also appear as anubandha-like markers
    // in some entries.
    let mut more: Vec<String> = vec![];
    for base in &bases {
        if base.len() > 1 {
            let last = base.chars().last().unwrap();
            if matches!(last, 'a' | 'i' | 'u' | 'I' | 'U' | 'f' | 'F' | 'x' | 'X') {
                let without = base[..base.len() - last.len_utf8()].to_string();
                if !without.is_empty() {
                    more.push(without);
                }
            }
        }
    }
    bases.extend(more);

    // Surface-form normalizations applied to every base.
    //
    // The corpus lemma uses the **surface** spelling of the root, while
    // Pāṇini's dhātupāṭha uses an artificial **upadeśa** spelling. We close
    // the gap by adding the surface variant alongside the upadeśa form:
    //
    //   - retroflex → dental swaps that always apply to root-initial
    //     consonants by Pāṇinian convention:
    //         R → n  (8.4.41 etc.; `Ra\Sa~`  → naś)
    //         z → s  (6.1.64;     `zWA\`    → sthā, used together with W→T)
    //         W → T  (combined with z→s,    `zWA\` → sTA — retroflex aspirated
    //                 to dental aspirated stop)
    //         Q → D, q → d, w → t — analogous retroflex→dental swaps
    //   - palatal-nasal alternation: in upadeśa the dental `n` is used before
    //     palatal stops c/j/J/Y (e.g. `anjU~` for añj); the surface form has
    //     palatal `Y` (`aYj`).
    let mut normalized: Vec<String> = vec![];
    for base in &bases {
        let has_retro = base.contains(['R', 'z', 'W', 'Q', 'q', 'w']);
        if has_retro {
            let surf: String = base
                .chars()
                .map(|c| match c {
                    'R' => 'n',
                    'z' => 's',
                    'W' => 'T',
                    'Q' => 'D',
                    'q' => 'd',
                    'w' => 't',
                    _ => c,
                })
                .collect();
            normalized.push(surf);
        }
        // NOTE: do NOT normalize F → f / X → x. The short and long
        // vocalic vowels distinguish distinct Pāṇinian roots (e.g.
        // `mf` = mṛ "to die" vs `mF` = mṝ "to kill"; `kf` = kṛ vs
        // `kF` = kṝ). Conflating them would let mismatching dhātus
        // sneak into the candidate set.
        // Palatal nasal: in upadeśa, `n` before c/j/J/Y is dental; the surface
        // root spells it palatal `Y`.
        let bytes = base.as_bytes();
        let mut palatalized = String::with_capacity(base.len());
        let mut changed = false;
        for i in 0..bytes.len() {
            let c = bytes[i] as char;
            let next = bytes.get(i + 1).map(|b| *b as char);
            if c == 'n' && matches!(next, Some('c') | Some('j') | Some('J') | Some('Y')) {
                palatalized.push('Y');
                changed = true;
            } else {
                palatalized.push(c);
            }
        }
        if changed {
            normalized.push(palatalized);
        }
        // Corpus anusvāra spelling before a sibilant can index a dental
        // nasal upadeśa (e.g. Sansu~ -> SaMs). This adds a candidate key,
        // not a derivation or a replacement for the original spelling.
        let mut anusvara = String::with_capacity(base.len());
        let mut changed = false;
        for i in 0..bytes.len() {
            let c = bytes[i] as char;
            let next = bytes.get(i + 1).map(|b| *b as char);
            if c == 'n' && matches!(next, Some('s') | Some('S') | Some('z')) {
                anusvara.push('M');
                changed = true;
            } else {
                anusvara.push(c);
            }
        }
        if changed {
            normalized.push(anusvara);
        }
    }
    bases.extend(normalized);

    for b in bases {
        keys.insert(b);
    }
    keys.into_iter().collect()
}

pub fn purusha_from(s: &str) -> Option<Purusha> {
    match s {
        "3" => Some(Purusha::Prathama),
        "2" => Some(Purusha::Madhyama),
        "1" => Some(Purusha::Uttama),
        _ => None,
    }
}

pub fn vacana_from(s: &str) -> Option<Vacana> {
    match s {
        "1" => Some(Vacana::Eka),
        "2" => Some(Vacana::Dvi),
        "3" => Some(Vacana::Bahu),
        _ => None,
    }
}

/// Source-specific lexical crosswalk, not a general phonetic rewrite.
/// Each route specifies the edition's entry ID and exact upadeśa; a
/// different edition or root spelling must be reviewed rather than guessed.
/// These are candidate routes only; the engine must derive the exact form.
fn lexical_aliases(code: &str, upadesha: &str) -> &'static [&'static str] {
    match (code, upadesha) {
        ("01.0561", r"o~pyAyI~\") | ("01.1119", r"pyE\N") => &["pyA"],
        ("01.1120", r"trE\N") => &["trA"],
        ("01.1124", "tF") => &["tf"],
        ("06.0149", r"pra\Ca~") => &["pracC"],
        ("06.0012", "o~vrascU~") => &["vraSc"],
        ("05.0026", "danBu~") => &["daB"],
        ("01.1131", r"zva\nja~\") => &["svaj"],
        ("06.0004", r"Bra\sja~^") => &["Bfjj"],
        _ => &[],
    }
}

/// Build a lemma→Dhatu index from vidyut's dhātupāṭha.
pub fn build_lemma_index() -> HashMap<String, Vec<Dhatu>> {
    build_lemma_index_with_extensions(true)
}

fn build_lemma_index_with_extensions(extended: bool) -> HashMap<String, Vec<Dhatu>> {
    let dp_path = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("data/dhatupatha.tsv");
    let dp = Dhatupatha::from_path(&dp_path).expect("dhatupatha load");
    let mut by_lemma: HashMap<String, Vec<Dhatu>> = HashMap::new();
    for entry in dp.iter() {
        let upad = entry
            .dhatu()
            .aupadeshika()
            .map(|s| s.to_string())
            .unwrap_or_default();
        let mut keys = match_keys(&upad);
        for key in if extended { lexical_aliases(entry.code(), &upad) } else { &[] } {
            if !keys.iter().any(|old| old == key) {
                keys.push((*key).to_string());
            }
        }
        for key in keys {
            by_lemma.entry(key).or_default().push(entry.dhatu().clone());
        }
    }
    if !extended { return by_lemma; }
    // Supplement only missing keys with the engine's own derivation of
    // a bare dhātu (e.g. the 7.1.58 nuM augmentation). Do not infer
    // arbitrary substitutions from the target corpus word or overwrite
    // the baseline's candidates.
    let v = Vyakarana::builder().is_chandasi(true).build();
    let mut derived: HashMap<String, Vec<Dhatu>> = HashMap::new();
    for entry in dp.iter() {
        for p in v.derive_dhatus(entry.dhatu()) {
            let key = p.text();
            if !key.is_empty() && !by_lemma.contains_key(&key) {
                let candidates = derived.entry(key).or_default();
                if !candidates.contains(entry.dhatu()) {
                    candidates.push(entry.dhatu().clone());
                }
            }
        }
    }
    by_lemma.extend(derived);
    by_lemma
}

/// Translate only the corpus's explicitly annotated single upasarga.
fn corpus_prefix(prefix: &str) -> Option<String> {
    match prefix {
        "ā" => Some("AN".into()),
        "ut" => Some("ud".into()),
        "anu" | "vi" | "ni" | "pra" | "sam" | "upa" | "abhi" |
        "apa" | "parā" | "pari" | "ava" => Some(iast_to_slp1(prefix)),
        _ => None,
    }
}

#[test]
fn explicit_marker_and_prefix_candidates() {
    assert!(match_keys("YiBI\\").contains(&"BI".to_string()));
    assert!(match_keys("YiinDI~\\").contains(&"inD".to_string()));
    assert!(match_keys("u~tfdi~^r").contains(&"tfd".to_string()));
    assert!(match_keys("o~hA\\N").contains(&"hA".to_string()));
    assert!(!match_keys("oKf~").contains(&"Kf".to_string()));
    assert!(match_keys("Sansu~").contains(&"SaMs".to_string()));
    assert!(match_keys("Sansu~").contains(&"Sans".to_string()));
    assert!(!match_keys("tF").contains(&"tf".to_string()));
    assert_eq!(corpus_prefix("ā").as_deref(), Some("AN"));
    assert_eq!(corpus_prefix("ut").as_deref(), Some("ud"));
    assert_eq!(corpus_prefix("parā").as_deref(), Some("parA"));
    assert_eq!(corpus_prefix("unknown"), None);
}

#[test]
fn lexical_aliases_are_edition_bound_candidates() {
    let index = build_lemma_index();
    for (key, expected) in [
        ("pyA", r"pyE\N"), ("pyA", r"o~pyAyI~\"),
        ("tf", "tF"), ("trA", r"trE\N"),
        ("pracC", r"pra\Ca~"), ("vraSc", "o~vrascU~"),
        ("daB", "danBu~"), ("svaj", r"zva\nja~\"),
        ("Bfjj", r"Bra\sja~^"),
        ("nind", "Ridi~"), ("inv", "ivi~"),
    ] {
        assert!(index[key].iter().any(|d| d.aupadeshika() == Some(expected)));
    }
    assert!(lexical_aliases("01.1123", "tF").is_empty());
    assert!(lexical_aliases("01.1124", "tf").is_empty());
    assert!(lexical_aliases("02.0071", "dIDIN").is_empty());
    assert!(!match_keys("tF").contains(&"tf".to_string()));
    assert!(!index.contains_key("kﾱp"));
}

/// Vedic-only corpus routes. These never alter the Dhātupāṭha or the
/// standard production lexicon. The independent source ledger documents
/// the distinction between edition roots and preformed lexical stems.
/// The expected surface form, person and number are deliberately absent
/// from this interface. We try these only when CERT73 had no candidates.
fn vedic_lexical_route(lemma: &str, root: &str, prefix: &str) -> Vec<(Dhatu, bool)> {
    let dp = Dhatupatha::from_path(
        std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("data/dhatupatha.tsv")
    ).expect("dhatupatha load");
    let entry = |code: &str| dp.get(code).expect("edition-bound root").clone();
    // a~ in a consonant-final synthetic upadeśa is a technical marker,
    // not a claim of attestation in the selected Dhātupāṭha edition.
    let lexical = |form: &str, gana: Gana| Dhatu::mula(
        Slp1String::from(form).expect("validated SLP1"), gana
    );
    use Gana::*;
    use Sanadi::*;
    let candidates = match (lemma, root, prefix) {
        ("sā", "", "") => vec![entry("05.0002"), entry("09.0005"), entry("04.0042")],
        ("vadh", "", "") => vec![entry("02.0002"), lexical("vaDa~", Bhvadi)],
        // Restricted repair proposal; the original source fields and
        // exact-match target remain untouched (including U+FFB1).
        ("kﾱp", "", "") => vec![entry("01.0866")],
        ("kalpay", "kﾱp", "") => vec![entry("01.0866").with_sanadi(&[Ric])],
        ("dīdī", "", "") => vec![lexical("dIdI", Adadi)],
        ("pradīdī", "dīdī", "pra") => vec![lexical("dIdI", Adadi).with_prefixes(&["pra"])],
        ("jū", "", "") => vec![lexical("jU", Kryadi), lexical("jU", Bhvadi)],
        ("śruṣ", "", "") => vec![lexical("Sruza~", Bhvadi)],
        ("nijūrv", "jūrv", "ni") => vec![lexical("jUrva~", Bhvadi).with_prefixes(&["ni"])],
        ("śnath", "", "") => vec![lexical("SnaTa~", Adadi), lexical("SnaTa~", Bhvadi)],
        ("mikṣ", "", "") => vec![lexical("mikza~", Bhvadi)],
        ("cikits", "", "") => vec![entry("01.0039").with_sanadi(&[san]),
            lexical("cikitsa~", Bhvadi)],
        ("johav", "hvā", "") => vec![entry("01.1163").with_sanadi(&[yaN]),
            entry("01.1163").with_sanadi(&[yaNluk])],
        ("marcay", "mṛc", "") => vec![lexical("mfca~", Divadi).with_sanadi(&[Ric]),
            lexical("marcaya~", Bhvadi)],
        ("kūḍay", "kūḍ", "") => vec![lexical("kUqa~", Bhvadi).with_sanadi(&[Ric]),
            lexical("kUqaya~", Bhvadi)],
        ("vīḍay", "vīḍ", "") => vec![lexical("vIqa~", Bhvadi).with_sanadi(&[Ric]),
            lexical("vIqaya~", Bhvadi)],
        ("paryaṅkhay", "aṅkh", "pari") => vec![
            lexical("aNKa~", Bhvadi).with_sanadi(&[Ric]).with_prefixes(&["pari"]),
            lexical("aNKaya~", Bhvadi).with_prefixes(&["pari"])],
        // Attested secondary thematic stems. These test inflection of a
        // lexical stem; they do NOT certify its etymology or sanādi source.
        ("sapary", "", "") => vec![lexical("saparya~", Bhvadi)],
        ("apasy", "", "") => vec![lexical("apasya~", Bhvadi)],
        ("pṛtany", "", "") => vec![lexical("pftanya~", Bhvadi)],
        ("duvasy", "", "") => vec![lexical("duvasya~", Bhvadi)],
        ("śravasy", "", "") => vec![lexical("Sravasya~", Bhvadi)],
        ("saraṇy", "", "") => vec![lexical("saraRya~", Bhvadi)],
        ("vanuṣy", "", "") => vec![lexical("vanuzya~", Bhvadi)],
        ("uruṣy", "", "") => vec![lexical("uruzya~", Bhvadi)],
        ("nīḍay", "", "") => vec![lexical("nIqaya~", Bhvadi)],
        ("vasūy", "", "") => vec![lexical("vasUya~", Bhvadi)],
        ("varey", "", "") => vec![lexical("vareya~", Bhvadi)],
        _ => vec![],
    };
    candidates.into_iter().map(|d| (d, false)).collect()
}

#[test]
fn vedic_lexical_routes_are_annotation_scoped() {
    assert!(!vedic_lexical_route("dīdī", "", "").is_empty());
    assert!(!vedic_lexical_route("pradīdī", "dīdī", "pra").is_empty());
    assert!(vedic_lexical_route("pradīdī", "dīdī", "ni").is_empty());
    assert!(vedic_lexical_route("dīdhī", "", "").is_empty());
    assert!(vedic_lexical_route("kalpay", "kﾱp", "pra").is_empty());
    assert!(vedic_lexical_route("unknown", "", "").is_empty());
    assert!(vedic_lexical_route("sapary", "sap", "").is_empty());
}

/// Source-attested present stems, separate from a claim of full secondary
/// derivation. Whitney, Sanskrit Grammar ch. XIV (intensives); MW s.v.
/// mṛḍ, naś, vas (dawn). No expected form enters candidate selection.
fn vedic_attested_present_routes(lemma: &str, root: &str, prefix: &str) -> Vec<(Dhatu, bool)> {
    use Gana::*;
    let spec = match (lemma, root, prefix) {
        ("śośuc", "śuc", "") => ("SoSuca~", Adadi),
        ("jaṅghan", "han", "") => ("jaNGana~", Adadi),
        ("carkar", "kṛ", "") => ("carkira~", Adadi),
        ("jargur", "gṛ", "") => ("jalgula~", Adadi),
        ("mṛḍay", "mṛḍ", "") => ("mfqaya~", Bhvadi),
        ("naś", "", "") => ("naSa~", Adadi),
        ("vas", "", "") => ("ucCa~", Bhvadi),
        _ => return vec![],
    };
    vec![(Dhatu::mula(Slp1String::from(spec.0).expect("validated stem"), spec.1), false)]
}

#[test]
fn vedic_attested_present_routes_require_source_tuple() {
    assert_eq!(vedic_attested_present_routes("śośuc", "śuc", "").len(), 1);
    assert!(vedic_attested_present_routes("śośuc", "śuc", "pra").is_empty());
    assert!(vedic_attested_present_routes("śośuc", "han", "").is_empty());
    assert!(vedic_attested_present_routes("jalgulaḥ", "gṛ", "").is_empty());
}

/// CERT78 present stems. The selected annotation tuple, not the target
/// inflected form, licenses these lexical alternatives.
fn vedic_cert78_present_routes(lemma: &str, root: &str, prefix: &str) -> Vec<(Dhatu, bool)> {
    use Gana::*;
    let (form, gana, prefix) = match (lemma, root, prefix) {
        ("paś", "", "") => ("paSya~", Bhvadi, ""),
        ("mī", "", "") => ("mina~", Adadi, ""),
        ("pramī", "mī", "pra") => ("mina~", Adadi, "pra"),
        ("āvivās", "van", "ā") => ("vivAsa~", Bhvadi, "AN"),
        ("vivās", "van", "") => ("vivAsa~", Bhvadi, ""),
        ("vivas", "vas", "vi") => ("ucCa~", Bhvadi, "vi"),
        ("marmṛj", "mṛj", "") => ("marmfja~", Adadi, ""),
        _ => return vec![],
    };
    let d = Dhatu::mula(Slp1String::from(form).unwrap(), gana);
    vec![(if prefix.is_empty() { d } else { d.with_prefixes(&[prefix]) }, false)]
}

/// CERT79: attested preformed intensive stems (Whitney §1008),
/// reduplicated present (§676), and desiderative (Macdonell).
fn vedic_cert79_present_routes(lemma: &str, root: &str, prefix: &str) -> Vec<(Dhatu, bool)> {
    use Gana::*;
    let (form, gana, prefix) = match (lemma, root, prefix) {
        ("carkṛṣ", "kṛṣ", "") => ("carkfza~", Adadi, ""),
        ("marmṛś", "mṛś", "") => ("marmfSa~", Adadi, ""),
        ("dardar", "dṛ", "") => ("dardira~", Adadi, ""),
        ("caniṣkad", "skand", "") => ("canizkada~", Adadi, ""),
        ("saniṣvan", "svan", "") => ("sanizvana~", Adadi, ""),
        ("vevid", "vid", "") => ("vevida~", Adadi, ""),
        ("pāpat", "pat", "") => ("pApata~", Adadi, ""),
        ("jarhṛṣ", "hṛṣ", "") => ("jarhfza~\\", Adadi, ""),
        ("nonāv", "nū", "") => ("nonuva~\\", Adadi, ""),
        ("vitantas", "taṃs", "vi") => ("tantasa~\\", Adadi, "vi"),
        ("upabarbṛh", "bṛṃh", "upa") => ("barbfha~", Adadi, "upa"),
        ("dhī", "", "") => ("dIDaya~", Bhvadi, ""),
        ("iyakṣ", "yaj", "") => ("iyakza~", Bhvadi, ""),
        _ => return vec![],
    };
    let d = Dhatu::mula(Slp1String::from(form).unwrap(), gana);
    vec![(if prefix.is_empty() { d } else { d.with_prefixes(&[prefix]) }, false)]
}

/// Whitney §§716,731: attested nasal present class and thematic transfer.
fn vedic_cert80_present_routes(lemma: &str, root: &str, prefix: &str) -> Vec<(Dhatu, bool)> {
    use Gana::*;
    let specs: &[(&str, Gana)] = match (lemma, root, prefix) {
        ("ṛch", "", "") => &[("fRu~^", Tanadi)],
        ("pṛ", "", "") => &[("pfRa~", Bhvadi)],
        _ => &[],
    };
    specs.iter().map(|(form,gana)| (Dhatu::mula(Slp1String::from(*form).unwrap(), *gana),false)).collect()
}

#[test]
fn cert80_routes_require_source_tuple() {
    assert_eq!(vedic_cert80_present_routes("ṛch", "", "").len(), 1);
    assert!(vedic_cert80_present_routes("ṛch", "", "vi").is_empty());
    assert!(vedic_cert80_present_routes("pṛ", "pṝ", "").is_empty());
}

#[test]
fn cert79_routes_require_exact_lexical_scope() {
    assert_eq!(vedic_cert79_present_routes("carkṛṣ", "kṛṣ", "").len(), 1);
    assert!(vedic_cert79_present_routes("carkṛṣ", "kṛṣ", "vi").is_empty());
    assert!(vedic_cert79_present_routes("carkṛṣ", "", "").is_empty());
}

#[test]
fn cert78_routes_are_lexically_scoped() {
    assert_eq!(vedic_cert78_present_routes("āvivās", "van", "ā").len(), 1);
    assert!(vedic_cert78_present_routes("āvivās", "van", "vi").is_empty());
    assert!(vedic_cert78_present_routes("paśyāt", "", "").is_empty());
}

#[test]
fn cert78_perfect_optative_is_separate_and_research_scoped() {
    let d = Dhatu::mula(Slp1String::from("tutura~").unwrap(), Gana::Adadi);
    let tin = Tinanta::builder().dhatu(d).lakara(Lakara::VidhiLin)
        .prayoga(Prayoga::Kartari).purusha(Purusha::Prathama).vacana(Vacana::Eka).build().unwrap();
    let derive = |v: Vyakarana| v.derive_tinantas(&tin).into_iter().map(|p| p.text()).collect::<std::collections::BTreeSet<_>>();
    let raw = derive(Vyakarana::builder().is_chandasi(true).build());
    let profile = derive(Vyakarana::builder().is_chandasi(true).scl_context(vidyut_prakriya::SclContext::VedicSubjunctive).build());
    assert!(profile.contains("tuturyAt"), "{profile:?}");
    assert!(raw.is_subset(&profile));
    assert!(!raw.contains("tuturyAt"));
    assert_eq!(derive(Vyakarana::builder().build()),
        derive(Vyakarana::builder().scl_context(vidyut_prakriya::SclContext::VedicSubjunctive).build()));
}

/// Independent competing analysis for rows with the wrong source stem tag.
/// Never enters raw exact matching or authorizes a change to the source.
fn cert78_alternate_analysis(lemma: &str, root: &str, prefix: &str, stem: Option<LetStem>,
                             by_lemma: &HashMap<String, Vec<Dhatu>>, person: Purusha, number: Vacana) -> Option<(&'static str, Vec<Dhatu>, Lakara, Option<LetStem>)> {
    use Gana::*;
    if root != "" || prefix != "" { return None; }
    let lexical = |form: &str, gana| Dhatu::mula(Slp1String::from(form).unwrap(), gana);
    match (lemma, stem) {
        ("pyā", Some(LetStem::Lit)) => Some(("Whitney §676: reduplicated present pīpaya", vec![lexical("pIpaya~", Bhvadi), lexical("pIpaya~\\", Bhvadi)], Lakara::Let, None)),
        ("dīdī", Some(LetStem::Lit)) => Some(("Whitney §676: reduplicated present dīdaya", vec![lexical("dIdaya~", Bhvadi)], Lakara::Let, None)),
        ("vid", None) => Some(("Whitney §849: a-aorist vid", by_lemma.get("vid")?.clone(), Lakara::Let, Some(LetStem::Lun))),
        ("bhū", Some(LetStem::Lit)) => Some(("Whitney §§808–809: inflect preformed perfect optative babhū", vec![lexical("baBU", Adadi)], Lakara::VidhiLin, None)),
        ("ṛch", None) if person == Purusha::Madhyama && number == Vacana::Dvi => Some(("Whitney §716: thematic ṛṇva present indicative", vec![lexical("fRva~", Bhvadi)], Lakara::Lat, None)),
        ("mṛ", None) => Some(("UZH Atharvaveda edition 4.19.7: competing thematic aorist of mṛ", by_lemma.get("mf")?.clone(), Lakara::Let, Some(LetStem::Lun))),
        ("mī", None) if person == Purusha::Prathama && number == Vacana::Eka => Some(("Whitney §731: augmentless thematic preterite minat (inflection proxy)", vec![lexical("mina~", Bhvadi)], Lakara::Lan, None)),
        ("am", Some(LetStem::Lun)) if person == Purusha::Prathama && number == Vacana::Eka => Some(("Whitney §§862,864: reduplicated aorist amama (augmentless inflection proxy)", vec![lexical("amama~", Bhvadi)], Lakara::Lan, None)),
        ("dṛś", None) => Some(("Whitney §836: root-aorist dṛś", by_lemma.get("dfS")?.clone(), Lakara::Let, Some(LetStem::Lun))),
        ("i", Some(LetStem::Lit)) if person == Purusha::Prathama && number == Vacana::Eka => Some(("Whitney Roots s.v. i: class IV present īya", vec![lexical("Iya~\\", Bhvadi)], Lakara::Lat, None)),
        ("bādh", None) if person == Purusha::Madhyama && number == Vacana::Eka => Some(("Whitney §743: augmentless present preterite bādhathās", by_lemma.get("bAD")?.clone(), Lakara::Lan, None)),
        ("muc", Some(LetStem::Lun)) if person == Purusha::Uttama && number == Vacana::Eka => Some(("Whitney §895: middle aorist optative muc", by_lemma.get("muc")?.clone(), Lakara::AshirLin, None)),
        ("rad", Some(LetStem::Lun)) if person == Purusha::Madhyama && number == Vacana::Eka => Some(("Whitney §624; Cardona 1965: si-imperative", vec![lexical("rada~", Adadi)], Lakara::Lot, None)),
        ("naś", Some(LetStem::Lun)) if person == Purusha::Madhyama && number == Vacana::Eka => Some(("Whitney §624; Cardona 1965: si-imperative", vec![lexical("naSa~", Adadi)], Lakara::Lot, None)),
        ("hu", Some(LetStem::Lun)) if person == Purusha::Madhyama && number == Vacana::Eka => Some(("Whitney §624; Cardona 1965: si-imperative", vec![lexical("hu", Adadi)], Lakara::Lot, None)),
        ("śru", None) if person == Purusha::Madhyama && number == Vacana::Eka => Some(("Whitney §624; Cardona 1965: si-imperative", vec![lexical("Sru", Adadi)], Lakara::Lot, None)),
        ("juṣ", Some(LetStem::Lun)) if person == Purusha::Madhyama && number == Vacana::Eka => Some(("Whitney §624; Cardona 1965: si-imperative", vec![lexical("juza~", Adadi)], Lakara::Lot, None)),
        ("sah", Some(LetStem::Lun)) if person == Purusha::Madhyama && number == Vacana::Eka => Some(("Whitney §624; Cardona 1965: si-imperative", vec![lexical("saha~", Adadi)], Lakara::Lot, None)),
        ("juṣ", Some(LetStem::Lit)) if person == Purusha::Madhyama && number == Vacana::Dvi => Some(("Whitney §§814–815: thematic perfect imperative jujoṣa", vec![lexical("jujoza~", Bhvadi)], Lakara::Lot, None)),
        ("tur", Some(LetStem::Lit)) => Some(("Lubotsky 1997: inflect preformed perfect optative tutur", vec![lexical("tutura~", Adadi)], Lakara::VidhiLin, None)),
        _ => None,
    }
}

fn audit_alternate(profile: &Vyakarana, description: &str, line: &str, reason: &str,
                   roots: Vec<Dhatu>, lakara: Lakara, stem: Option<LetStem>, person: Purusha, number: Vacana, surface: &str) {
    let Ok(path) = std::env::var("SCL_CERT_VEDIC_ALTERNATE_AUDIT") else { return; };
    use std::io::Write;
    let mut outputs = std::collections::BTreeSet::new();
    let mut exact = vec![];
    for d in roots {
        let mut b = Tinanta::builder().dhatu(d).lakara(lakara)
            .prayoga(Prayoga::Kartari).purusha(person).vacana(number);
        if let Some(s) = stem { b = b.let_stem(s); }
        if lakara == Lakara::Lan { b = b.skip_at_agama(true); }
        let tin = b.build().unwrap();
        for p in profile.derive_tinantas(&tin) {
            let t = p.text();
            if t == surface {
                exact.push(format!("{tin:?}"));
            }
            outputs.insert(t);
        }
    }
    let record = serde_json::json!({"group":description, "source_row":line,
        "source_reason":reason, "alternative_stem":format!("{stem:?}"), "alternative_lakara":format!("{lakara:?}"),
        "outputs":outputs, "exact_candidates":exact,
        "skip_at_agama":lakara == Lakara::Lan,
        "independently_adjudicated":false, "production_authorized":false});
    let mut file = std::fs::OpenOptions::new().create(true).append(true).open(path).unwrap();
    writeln!(file,"{record}").unwrap();
}

fn audit_row(description: &str, line: &str, status: &str, candidates: &[(Dhatu, bool)],
             scope: &str, exact_candidates: &[String], outputs: &[String]) {
    if let Ok(path) = std::env::var("SCL_CERT_VEDIC_ROW_AUDIT") {
        use std::io::Write;
        let record = serde_json::json!({
            "group": description, "source_row": line, "status": status,
            "candidate_scope": scope, "exact_candidates": exact_candidates,
            "unique_output_count": outputs.iter().collect::<std::collections::HashSet<_>>().len(),
            "new_route_outputs": if scope == "cert73" && std::env::var_os("SCL_CERT_VEDIC_ALL_OUTPUTS").is_none() { Vec::new() } else {
                let mut out = outputs.to_vec(); out.sort(); out.dedup(); out
            },
            "candidates": candidates.iter().map(|(d, nic)| format!("{d:?}/nic={nic}")).collect::<Vec<_>>()
        });
        let mut file = std::fs::OpenOptions::new().create(true).append(true).open(path).expect("row audit open");
        writeln!(file, "{record}").expect("row audit write");
    }
}

/// Run a corpus regression test for a given TSV.
///
/// `description` is shown in the panic message (e.g., "लट्-stem",
/// "लुङ्-stem", "लिट्-stem"). `stem` selects which leṬ stem to derive
/// against — `None` for default (लट्-stem), `Some(LetStem::Lun)` for
/// aorist-stem, `Some(LetStem::Lit)` for perfect-stem.
pub fn run_corpus_test(tsv: &str, description: &str, stem: Option<LetStem>) {
    let by_lemma = build_lemma_index_with_extensions(std::env::var_os("SCL_CERT_VEDIC_BASELINE").is_none());
    // All leṬ derivations are inherently Vedic. Several Pāṇinian rules that
    // produce attested RV forms (e.g. 3.1.59 *kṛ/mṛ/dṝ/ruh + aN* in chandasi)
    // are gated on the chandasi flag, so we enable it for these tests.
    let v = Vyakarana::builder().is_chandasi(true).build();
    let profile = Vyakarana::builder().is_chandasi(true).scl_context(vidyut_prakriya::SclContext::VedicSubjunctive).build();
    let use_profile = ["SCL_CERT_VEDIC_CERT74", "SCL_CERT_VEDIC_CERT73", "SCL_CERT_VEDIC_BASELINE"].iter().all(|var| std::env::var_os(var).is_none());
    let mut lines = tsv.lines();
    lines.next(); // header

    let mut total = 0;
    let mut matched = 0;
    let mut matcher_gap = 0;
    let mut failures: Vec<(String, String, String, String, String, Vec<String>)> = vec![];

    for line in lines {
        let fields: Vec<&str> = line.split('\t').collect();
        if fields.len() < 10 {
            continue;
        }
        let cit = fields[0];
        let surface_iast = fields[3];
        let lemma_iast = fields[4];
        let root_iast = fields[5];
        let p_str = fields[7];
        let n_str = fields[8];

        let Some(purusha) = purusha_from(p_str) else {
            continue;
        };
        let Some(vacana) = vacana_from(n_str) else {
            continue;
        };
        let surface_slp = iast_to_slp1(surface_iast);
        let lemma_slp = iast_to_slp1(lemma_iast);
        let root_slp = iast_to_slp1(root_iast);

        total += 1;

        // Candidate dhātus and whether we should apply explicit Ṇic.
        //
        // Hellwig's annotation gives both `lemma` (column 5, the surface
        // dictionary stem) and `root` (column 6, the underlying dhātu). For
        // ṇic-derived stems the lemma is the -ay- stem (e.g. `mṛḍay`,
        // `coday`) while the root is the base (`mṛḍ`, `cud`). If the lemma
        // alone doesn't resolve, also try the root with an explicit
        // `Sanadi::Ric` so that Curādi auto-ṇic / explicit-ṇic forms
        // (`codayāti` from `cuda~` etc.) are reachable.
        let mut candidates: Vec<(Dhatu, bool)> = vec![];
        if let Some(v) = by_lemma.get(&lemma_slp) {
            candidates.extend(v.iter().map(|d| (d.clone(), false)));
        }
        if !root_slp.is_empty() && root_slp != lemma_slp {
            if let Some(v) = by_lemma.get(&root_slp) {
                candidates.extend(v.iter().map(|d| (d.clone(), true)));
            }
        }
        // The prefix column is explicit source evidence, not a guess from
        // the expected surface form. Try the annotated root with that
        // prefix, without inventing a causative for an ordinary prefixed
        // verb. Preserve the legacy diagnostic candidate route above.
        if let Some(prefix) = corpus_prefix(fields[6]) {
            if let Some(roots) = by_lemma.get(&root_slp) {
                if !root_slp.is_empty() {
                    for root in roots {
                        let prefixed = root.clone().with_prefixes(&[prefix.as_str()]);
                        candidates.push((prefixed.clone(), false));
                        if lemma_slp.ends_with("ay") {
                            candidates.push((prefixed, true));
                        }
                    }
                }
            }
        }
        let mut scope = "cert73";
        if candidates.is_empty()
            && std::env::var_os("SCL_CERT_VEDIC_BASELINE").is_none()
            && std::env::var_os("SCL_CERT_VEDIC_CERT73").is_none()
        {
            candidates.extend(vedic_lexical_route(lemma_iast, root_iast, fields[6]));
            scope = match lemma_iast {
                "kalpay" | "kﾱp" => "source_transliteration_repair_candidate",
                "sā" | "johav" => "edition_root_candidate",
                _ => "vedic_lexical_or_secondary_candidate",
            };
        }
        let legacy_candidate_count = candidates.len();
        if use_profile && stem.is_none() && std::env::var_os("SCL_CERT_VEDIC_CERT76").is_none() {
            candidates.extend(vedic_attested_present_routes(lemma_iast, root_iast, fields[6]));
        }
        if use_profile && stem.is_none() {
            candidates.extend(vedic_cert78_present_routes(lemma_iast, root_iast, fields[6]));
            candidates.extend(vedic_cert79_present_routes(lemma_iast, root_iast, fields[6]));
            candidates.extend(vedic_cert80_present_routes(lemma_iast, root_iast, fields[6]));
        }
        if use_profile {
            if let Some((reason, roots, alternate_lakara, alternate_stem)) = cert78_alternate_analysis(lemma_iast, root_iast, fields[6], stem, &by_lemma, purusha, vacana) {
                audit_alternate(&profile, description, line, reason, roots, alternate_lakara, alternate_stem, purusha, vacana, &surface_slp);
            }
        }
        if candidates.is_empty() {
            audit_row(description, line, "matcher_gap", &[], scope, &[], &[]);
            matcher_gap += 1;
            continue;
        }

        let mut all_outputs: Vec<String> = vec![];
        let mut found = false;
        let mut exact_candidates: Vec<String> = vec![];
        for (candidate_index, (dhatu, with_nic)) in candidates.iter().enumerate() {
            let dhatu = if *with_nic {
                dhatu.clone().with_sanadi(&[Sanadi::Ric])
            } else {
                dhatu.clone()
            };
            let mut builder = Tinanta::builder()
                .dhatu(dhatu)
                .lakara(Lakara::Let)
                .prayoga(Prayoga::Kartari)
                .purusha(purusha)
                .vacana(vacana);
            if let Some(s) = stem {
                builder = builder.let_stem(s);
            }
            let tin = match builder.build() {
                Ok(t) => t,
                Err(_) => continue,
            };
            let mut derivations: Vec<_> = if candidate_index < legacy_candidate_count { v.derive_tinantas(&tin).into_iter().map(|p| (p, "legacy")).collect() } else { vec![] };
            if use_profile {
                derivations.extend(profile.derive_tinantas(&tin).into_iter().map(|p| (p, "vedic_subjunctive")));
            }
            for (p, profile_name) in derivations {
                let t = p.text();
                if t == surface_slp {
                    if let Ok(path) = std::env::var("SCL_CERT_VEDIC_AUDIT").or_else(|err| {
                        if profile_name == "vedic_subjunctive" { std::env::var("SCL_CERT_VEDIC_PROFILE_TRACE") }
                        else if scope != "cert73" { std::env::var("SCL_CERT_VEDIC_NEW_TRACE") } else { Err(err) }
                    }) {
                        use std::io::Write;
                        let history = p.history();
                        let steps: Vec<_> = history.iter().enumerate().filter_map(|(i, step)| {
                            if let vidyut_prakriya::Rule::Ashtadhyayi(id) | vidyut_prakriya::Rule::Anyatra(id) = step.rule() {
                                let before = if i > 0 { Some(history[i-1].result().iter().map(|t|t.text()).collect::<Vec<_>>()) } else { None };
                                Some(serde_json::json!({"id":id,"before":before,"after":step.result().iter().map(|t|t.text()).collect::<Vec<_>>() }))
                            } else { None }
                        }).collect();
                        let record = serde_json::json!({"description": description,"citation":cit,"surface":t,"expected":surface_slp,"lemma":lemma_slp,"root":root_slp,"candidate":format!("{:?}",tin),"profile":profile_name,"steps":steps});
                        let mut file = std::fs::OpenOptions::new().create(true).append(true).open(path).expect("audit open");
                        writeln!(file,"{}",record).expect("audit write");
                    }
                    let identity = if profile_name == "legacy" { format!("{tin:?}/nic={with_nic}") } else { format!("{tin:?}/nic={with_nic}@{profile_name}") };
                    if !exact_candidates.contains(&identity) { exact_candidates.push(identity); }
                    found = true;
                }
                all_outputs.push(t);
            }
        }

        // Log every source row once, preserving identity and independent
        // exact-match status, without changing the original assertions.
        audit_row(description, line, if found { "exact" } else { "mismatch" }, &candidates, scope, &exact_candidates, &all_outputs);
        if found {
            matched += 1;
        } else {
            all_outputs.sort();
            all_outputs.dedup();
            failures.push((
                cit.into(),
                surface_slp,
                lemma_slp,
                p_str.into(),
                n_str.into(),
                all_outputs,
            ));
        }
    }

    let testable = total - matcher_gap;
    let report_lines: Vec<String> = failures
        .iter()
        .map(|(cit, surf, lem, p, n, out)| {
            let out_str = if out.is_empty() {
                "(empty)".into()
            } else {
                out.join(", ")
            };
            format!(
                "  {:<12} expected={:<22} lemma={:<10} p={} n={} got=[{}]",
                cit, surf, lem, p, n, out_str
            )
        })
        .collect();

    if !failures.is_empty() || matcher_gap != 0 {
        let preview = report_lines
            .iter()
            .take(30)
            .cloned()
            .collect::<Vec<_>>()
            .join("\n");
        let pct = if testable == 0 {
            0.0
        } else {
            100.0 * matched as f64 / testable as f64
        };
        panic!(
            "\n\nRV leṬ corpus ({description}): {matched}/{testable} testable forms match \
             ({pct:.1}%) — {} failing forms; {matcher_gap} forms skipped due to matcher \
             gap; {total} total in corpus.\n\nFirst 30 of {} failures:\n{}\n\n\
             (Full list available by running examples/validate_let_corpus)\n",
            failures.len(),
            failures.len(),
            preview
        );
    }
}

#[test]
fn vedic_subjunctive_profile_source_examples_and_isolation() {
    use std::collections::BTreeSet;
    use vidyut_prakriya::SclContext;
    let by_lemma = build_lemma_index();
    let legacy = Vyakarana::builder().is_chandasi(true).build();
    let historical = Vyakarana::builder().is_chandasi(true)
        .scl_context(SclContext::VedicSubjunctive).build();
    let classical = Vyakarana::builder().build();
    let classical_profile = Vyakarana::builder()
        .scl_context(SclContext::VedicSubjunctive).build();
    let forms = |v: &Vyakarana, root: &str, lakara, stem, person, number| {
        let mut ret = BTreeSet::new();
        for d in &by_lemma[root] {
            let mut b = Tinanta::builder().dhatu(d.clone()).lakara(lakara)
                .prayoga(Prayoga::Kartari).purusha(person).vacana(number);
            if let Some(s) = stem { b = b.let_stem(s); }
            let tin = b.build().unwrap();
            ret.extend(v.derive_tinantas(&tin).into_iter().map(|p| p.text()));
        }
        ret
    };
    // Source examples from Whitney §893, not selected using the TSV targets.
    for (root, target) in [("vah", "vakzati"), ("pf", "parzati"), ("yaj", "yakzat")] {
        let old = forms(&legacy, root, Lakara::Let, Some(LetStem::Lun), Purusha::Prathama, Vacana::Eka);
        let new = forms(&historical, root, Lakara::Let, Some(LetStem::Lun), Purusha::Prathama, Vacana::Eka);
        assert!(new.contains(target), "{root}: {new:?}");
        assert!(!old.contains(target), "{root}: {old:?}");
        assert_eq!(
            forms(&classical, root, Lakara::Let, Some(LetStem::Lun), Purusha::Prathama, Vacana::Eka),
            forms(&classical_profile, root, Lakara::Let, Some(LetStem::Lun), Purusha::Prathama, Vacana::Eka)
        );
        for lakara in [Lakara::Lat, Lakara::Lun, Lakara::Lit] {
            assert_eq!(
                forms(&legacy, root, lakara, None, Purusha::Prathama, Vacana::Eka),
                forms(&historical, root, lakara, None, Purusha::Prathama, Vacana::Eka),
                "{root} {lakara:?}"
            );
        }
    }
    // Strong-grade perfect (§§809–811); retain the weak alternative rather
    // than interpreting either output as an independently adjudicated parse.
    let perfect = forms(&historical, "juz", Lakara::Let, Some(LetStem::Lit), Purusha::Prathama, Vacana::Eka);
    assert!(perfect.contains("jujozat"), "{perfect:?}");
    assert!(perfect.contains("jujuzat"), "{perfect:?}");
    let old_perfect = forms(&legacy, "juz", Lakara::Let, Some(LetStem::Lit), Purusha::Prathama, Vacana::Eka);
    assert!(!old_perfect.contains("jujozat"));
    // Source §893: stoshāma is an active s-aorist with secondary ending.
    let stu = forms(&historical, "stu", Lakara::Let, Some(LetStem::Lun), Purusha::Uttama, Vacana::Bahu);
    assert!(stu.contains("stozAma"), "{stu:?}");
    // CERT76: source attested historical root-aorist and perfect forms.
    for (root, stem, person, number, target) in [
        ("man", LetStem::Lun, Purusha::Uttama, Vacana::Bahu, "manAmahe"),
        ("Sru", LetStem::Lun, Purusha::Prathama, Vacana::Eka, "Sravat"),
        ("yam", LetStem::Lun, Purusha::Prathama, Vacana::Eka, "yamat"),
        ("cit", LetStem::Lit, Purusha::Prathama, Vacana::Eka, "ciketat"),
        ("kan", LetStem::Lit, Purusha::Prathama, Vacana::Eka, "cAkanat"),
        ("rA", LetStem::Lun, Purusha::Prathama, Vacana::Eka, "rAsate"),
        ("yam", LetStem::Lun, Purusha::Prathama, Vacana::Eka, "yaMsate"),
        ("praT", LetStem::Lit, Purusha::Madhyama, Vacana::Eka, "papraTaH"),
    ] {
        let new = forms(&historical, root, Lakara::Let, Some(stem), person, number);
        let old = forms(&legacy, root, Lakara::Let, Some(stem), person, number);
        assert!(new.contains(target), "{root}: {new:?}");
        assert!(!old.contains(target), "{root}: {old:?}");
        assert_eq!(
            forms(&classical, root, Lakara::Let, Some(stem), person, number),
            forms(&classical_profile, root, Lakara::Let, Some(stem), person, number)
        );
        for lakara in [Lakara::Lat, Lakara::Lun, Lakara::Lit] {
            assert_eq!(forms(&legacy, root, lakara, None, person, number),
                forms(&historical, root, lakara, None, person, number));
        }
    }

    // CERT77 breadth: independently documented examples in §§248c, 810,
    // 836, 849a, 893. Check scope against the classical and non-leṬ paths.
    for (root, stem, person, number, target) in [
        ("riz", LetStem::Lun, Purusha::Uttama, Vacana::Bahu, "rizAmA"),
        ("riz", LetStem::Lun, Purusha::Madhyama, Vacana::Bahu, "rizATana"),
        ("Bid", LetStem::Lun, Purusha::Prathama, Vacana::Eka, "Bedati"),
        ("yuj", LetStem::Lun, Purusha::Prathama, Vacana::Eka, "yojate"),
        ("juz", LetStem::Lun, Purusha::Prathama, Vacana::Eka, "jozati"),
        ("sah", LetStem::Lit, Purusha::Prathama, Vacana::Eka, "sAsahat"),
        ("mad", LetStem::Lun, Purusha::Prathama, Vacana::Eka, "matsati"),
        ("pf", LetStem::Lun, Purusha::Prathama, Vacana::Eka, "pArizat"),
    ] {
        let new = forms(&historical, root, Lakara::Let, Some(stem), person, number);
        let old = forms(&legacy, root, Lakara::Let, Some(stem), person, number);
        assert!(new.contains(target), "{root}: {new:?}");
        // The corpus executes a union of default and historical routes.
        // Their row-level union is checked against CERT76 by verify_rows.py.
        assert!(!old.contains(target), "{root}: {old:?}");
        assert_eq!(forms(&classical, root, Lakara::Let, Some(stem), person, number),
            forms(&classical_profile, root, Lakara::Let, Some(stem), person, number));
        for lakara in [Lakara::Lat, Lakara::Lun, Lakara::Lit] {
            assert_eq!(forms(&legacy, root, lakara, None, person, number),
                forms(&historical, root, lakara, None, person, number));
        }
    }
    // CERT79: active aorist, historical perfect, and bare-ā first singular.
    for (root, stem, person, target) in [
        ("yuD", Some(LetStem::Lun), Purusha::Prathama, "yoDat"),
        ("pad", Some(LetStem::Lun), Purusha::Prathama, "padAti"),
        ("Svi", Some(LetStem::Lit), Purusha::Prathama, "SUSuvat"),
        ("Bf", Some(LetStem::Lit), Purusha::Prathama, "jaBarat"),
        ("mah", Some(LetStem::Lit), Purusha::Madhyama, "mAmahaH"),
        ("Sam", Some(LetStem::Lit), Purusha::Prathama, "SaSamate"),
        ("kf", None, Purusha::Uttama, "kfRavA"),
        ("hi", None, Purusha::Uttama, "hinavA"),
    ] {
        let old = forms(&legacy, root, Lakara::Let, stem, person, Vacana::Eka);
        let new = forms(&historical, root, Lakara::Let, stem, person, Vacana::Eka);
        assert!(new.contains(target), "{root}: {new:?}");
        assert!(!old.contains(target), "{root}: {old:?}");
        assert_eq!(forms(&classical, root, Lakara::Let, stem, person, Vacana::Eka),
            forms(&classical_profile, root, Lakara::Let, stem, person, Vacana::Eka));
        for lakara in [Lakara::Lat, Lakara::Lun, Lakara::Lit] {
            assert_eq!(forms(&legacy, root, lakara, None, person, Vacana::Eka),
                forms(&historical, root, lakara, None, person, Vacana::Eka));
        }
    }

    // CERT80: independent historical examples and scope checks.
    for (root, stem, person, number, target) in [
        ("DA", Some(LetStem::Lun), Purusha::Uttama, Vacana::Bahu, "DAmahe"),
        ("sah", Some(LetStem::Lun), Purusha::Uttama, Vacana::Bahu, "sAkzAma"),
        ("sah", Some(LetStem::Lun), Purusha::Prathama, Vacana::Eka, "sAkzate"),
        ("stu", None, Purusha::Uttama, Vacana::Eka, "stavA"),
        ("i", None, Purusha::Uttama, Vacana::Eka, "ayA"),
        ("vfD", Some(LetStem::Lit), Purusha::Prathama, Vacana::Eka, "vAvfDate"),
        ("dfS", Some(LetStem::Lun), Purusha::Prathama, Vacana::Bahu, "darSan"),
    ] {
        let old = forms(&legacy, root, Lakara::Let, stem, person, number);
        let new = forms(&historical, root, Lakara::Let, stem, person, number);
        assert!(new.contains(target), "{root}: {new:?}");
        if root != "dfS" { assert!(!old.contains(target), "{root}: {old:?}"); }
        assert_eq!(forms(&classical, root, Lakara::Let, stem, person, number),
                   forms(&classical_profile, root, Lakara::Let, stem, person, number));
        for lakara in [Lakara::Lat, Lakara::Lun, Lakara::Lit] {
            assert_eq!(forms(&legacy, root, lakara, None, person, number),
                       forms(&historical, root, lakara, None, person, number));
        }
    }

}

#[test]
fn cert80_si_imperative_is_research_only() {
    for (upad,target) in [("juza~", "jozi"), ("saha~", "sakzi"), ("rada~", "ratsi"), ("naSa~", "nakzi")] {
        let tin = Tinanta::builder().dhatu(Dhatu::mula(Slp1String::from(upad).unwrap(), Gana::Adadi))
            .lakara(Lakara::Lot).prayoga(Prayoga::Kartari)
            .purusha(Purusha::Madhyama).vacana(Vacana::Eka).build().unwrap();
        let forms = |v: Vyakarana| v.derive_tinantas(&tin).into_iter().map(|p|p.text()).collect::<std::collections::BTreeSet<_>>();
        let classical = forms(Vyakarana::builder().build());
        assert_eq!(classical, forms(Vyakarana::builder().scl_context(vidyut_prakriya::SclContext::VedicSubjunctive).build()));
        let old = forms(Vyakarana::builder().is_chandasi(true).build());
        let new = forms(Vyakarana::builder().is_chandasi(true).scl_context(vidyut_prakriya::SclContext::VedicSubjunctive).build());
        assert!(old.is_subset(&new));
        assert!(!old.contains(target));
        assert!(new.contains(target), "{upad}: {new:?}");
    }
}
