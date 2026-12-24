// SCL CERT4 — explicit opt-in native grammar research adapter.
// Derivation-only, no action execution or arbitrary program evaluation.
mod relations37;
mod licensing38;
mod phonology39;
mod context40;
mod historical85;
use serde::Deserialize;
use serde_json::{json, Value};
use std::io::{self, Read, BufRead, Write};
use vidyut_prakriya::{Dhatupatha, Prakriya, Rule, SclContext, Vyakarana};
use vidyut_prakriya::args::{Artha, DhatuPada, Pada, Linga, Subanta, Lakara, LetStem, Prayoga, Purusha, Vacana, Tinanta};
use vidyut_prakriya::vyakarana_lisp_wrap::{parse, parse_vibhakti, parse_vacana, LispEvaluator, Sexp};
const REV: &str = "13beec79245b566eb5c10b2eca572945c4f3de92";
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    mode: String,
    expression: Option<String>,
    words: Option<Vec<String>>,
    dhatu_pada: Option<String>,
    #[serde(default)] chandasi: bool,
    #[serde(default)] svaras: bool,
    scl_context: Option<String>,
    frame: Option<Value>,
}
fn bounded(s: &Sexp, depth: usize, count: &mut usize) -> Result<(), String> {
    *count += 1;
    if depth > 12 || *count > 160 {return Err("expression complexity limit".into());}
    match s {
        Sexp::List(items) => {
            if items.len()>12 {return Err("list limit".into());}
            for item in items {bounded(item,depth+1,count)?;}
        }
        Sexp::Atom(a) => {
            if a.len()>100 || a=="*" {return Err("wildcard or atom limit".into());}
        }
    }
    Ok(())
}
fn variants(ps: Vec<Prakriya>) -> Result<Vec<Value>, String> {
    if ps.len()>512 {return Err("variant limit exceeded (no truncation)".into());}
    Ok(ps.iter().map(|p| {
        let steps:Vec<_>=p.history().iter().map(|s|json!({
            "source":match s.rule(){Rule::Ashtadhyayi(_)=>"Ashtadhyayi".to_string(),other=>format!("{:?}",other).split('(').next().unwrap_or("Other").to_string()},
            "code":s.rule().code(),"result_slp1":s.result().iter().map(|t|t.text()).collect::<Vec<_>>()
        })).collect();
        let choices:Vec<_>=p.rule_choices().iter().map(|c|json!({"rule":format!("{:?}",c.rule()),"decision":format!("{:?}",c.decision())})).collect();
        json!({"surface_slp1":p.text(),"history":steps,"rule_choices":choices,"artha":p.artha().map(|a|format!("{:?}",a))})
    }).collect())
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct VedicRootFrame {
    stem: String,
    profile: String,
    person: String,
    number: String,
}
fn derive_vedic_root(q: &Request) -> Result<Vec<Value>, String> {
    if !q.chandasi || q.svaras || q.words.is_some() || q.dhatu_pada.is_some() || q.scl_context.is_some() {
        return Err("closed opt-in Vedic root request".into());
    }
    let f: VedicRootFrame = serde_json::from_value(q.frame.clone().ok_or("explicit Vedic root frame required")?).map_err(|e| e.to_string())?;
    let stem = match f.stem.as_str() { "Lat" => None, "Lun"=>Some(LetStem::Lun), "Lit"=>Some(LetStem::Lit), _=>return Err("invalid stem".into()) };
    let context = match f.profile.as_str() { "legacy"=>SclContext::Unspecified, "vedic_subjunctive"=>SclContext::VedicSubjunctive, _=>return Err("invalid profile".into()) };
    let person = match f.person.as_str() { "Prathama"=>Purusha::Prathama, "Madhyama"=>Purusha::Madhyama, "Uttama"=>Purusha::Uttama, _=>return Err("invalid person".into()) };
    let number = match f.number.as_str() { "Eka"=>Vacana::Eka, "Dvi"=>Vacana::Dvi, "Bahu"=>Vacana::Bahu, _=>return Err("invalid number".into()) };
    let expr = q.expression.as_ref().ok_or("explicit root required")?;
    if expr.len()>2048 {return Err("expression length limit".into());}
    let mut balance=0;
    for b in expr.bytes(){if b==b'(' {balance+=1;if balance>12{return Err("nesting limit".into());}} else if b==b')'{balance-=1;if balance<0{return Err("unbalanced".into());}}}
    if balance!=0{return Err("unbalanced".into());}
    let root=parse(expr)?;
    bounded(&root,0,&mut 0)?;
    let items=root.as_list()?;
    if items.len()<3 || items[0].as_atom()?!=":DAtu" {return Err("explicit mula root required".into());}
    let mut opts=std::collections::BTreeSet::new();
    for opt in &items[2..] {
        let a=opt.as_list()?;
        let name=a.first().ok_or("empty root option")?.as_atom()?;
        if !opts.insert(name) || !matches!(name,"vyatyAsa"|"antargana"|"sanAdi"|"upasarga") || (name=="vyatyAsa" && a.len()!=1) {
            return Err("closed root-option set required".into());
        }
    }
    if !opts.contains("vyatyAsa") {return Err("root must be as written".into());}
    let v=Vyakarana::builder().log_steps(true).is_chandasi(true).scl_context(context).build();
    let patha=Dhatupatha::from_text("").map_err(|e|format!("{e:?}"))?;
    let ev=LispEvaluator::new(&v,&patha);
    let dhatu=ev.eval_dhatu(&root)?;
    let mut b=Tinanta::builder().dhatu(dhatu).lakara(Lakara::Let).prayoga(Prayoga::Kartari).purusha(person).vacana(number);
    if let Some(stem)=stem {b=b.let_stem(stem);}
    let t=b.build().map_err(|e|format!("{e:?}"))?;
    variants(v.derive_tinantas(&t))
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct SourceSamasaFrame { rule: String, decision: String }
fn derive_source_samasa(q: &Request) -> Result<Vec<Value>, String> {
    if q.chandasi || q.svaras || q.words.is_some() || q.dhatu_pada.is_some() || q.scl_context.is_some() {
        return Err("closed source samasa request".into());
    }
    let f: SourceSamasaFrame = serde_json::from_value(q.frame.clone().ok_or("explicit rule-choice frame required")?).map_err(|e| e.to_string())?;
    let rule = match f.rule.as_str() {
        "8.4.8.1" => Rule::Ashtadhyayi("8.4.8.1"),
        "8.4.25" => Rule::Ashtadhyayi("8.4.25"),
        _ => return Err("unreviewed forced rule".into()),
    };
    let decision = match f.decision.as_str() {
        "Accept"=>vidyut_prakriya::Decision::Accept,
        "Decline"=>vidyut_prakriya::Decision::Decline,
        _=>return Err("invalid decision".into()),
    };
    let expr=q.expression.as_ref().ok_or("expression required")?;
    if expr.len()>2048 {return Err("expression length limit".into());}
    let mut balance=0;
    for b in expr.bytes(){if b==b'(' {balance+=1;if balance>12{return Err("nesting limit".into());}} else if b==b')'{balance-=1;if balance<0{return Err("unbalanced".into());}}}
    if balance!=0{return Err("unbalanced".into());}
    let sexp=parse(expr)?;
    bounded(&sexp,0,&mut 0)?;
    if sexp.as_list()?.first().ok_or("head required")?.as_atom()?!="samAsa" {return Err("source compound required".into());}
    let v=Vyakarana::builder().log_steps(true).rule_choices(vec![vidyut_prakriya::RuleChoice{rule,decision}]).build();
    let patha=Dhatupatha::from_text("").map_err(|e|format!("{e:?}"))?;
    let ev=LispEvaluator::new(&v,&patha);
    let mut ps=Vec::new();
    for a in ev.eval_samasa(&sexp)? {ps.extend(v.derive_samasas(&a));}
    variants(ps)
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct ReduplicatedPresentFrame { lexical_root: String, person: u8, number: u8, voice: String }
fn derive_reduplicated_present(q: &Request) -> Result<Vec<Value>, String> {
    if !q.chandasi || q.svaras || q.expression.is_some() || q.words.is_some() || q.dhatu_pada.is_some() || q.scl_context.is_some() {
        return Err("closed historical reduplicated-present frame".into());
    }
    let f: ReduplicatedPresentFrame = serde_json::from_value(q.frame.clone().ok_or("frame required")?).map_err(|e|e.to_string())?;
    if !matches!(f.lexical_root.as_str(),"pIpI"|"dIdI"|"dIDI") {return Err("unlicensed historical lexical root".into());}
    let stem=format!("{}ay",f.lexical_root.strip_suffix('I').ok_or("lexical root shape")?);
    let mut results=historical85::derive(&json!({"kind":"finite","stem":stem,"stem_kind":"athematic","person":f.person,"number":f.number,
        "voice":f.voice,"profile":"subjunctive","terminal_s":"both"}))?;
    for result in &mut results {
        result["lexical_root"]=json!(f.lexical_root);
        result["stem_formation"]=json!("Whitney_676_reduplicated_present_subjunctive");
        result["subjunctive_theme"]=json!(format!("{stem}a"));
    }
    Ok(results)
}
fn derive(q: &Request) -> Result<Vec<Value>, String> {
    if q.mode=="vedic_reduplicated_present" {return derive_reduplicated_present(q);}
    if q.mode=="source_samasa" {return derive_source_samasa(q);}
    if q.mode=="vedic_root" {return derive_vedic_root(q);}
    if q.mode=="historical_inflection" {
        if !q.chandasi || q.svaras || q.expression.is_some() || q.words.is_some()
            || q.dhatu_pada.is_some() || q.scl_context.is_some() {
            return Err("closed opt-in historical inflection request".into());
        }
        return historical85::derive(q.frame.as_ref().ok_or("explicit historical stem frame required")?);
    }

    if matches!(q.mode.as_str(),"typed_relation"|"typed_license"|"typed_phonology"|"typed_context") {
        if q.expression.is_some() || q.words.is_some() || q.dhatu_pada.is_some()
            || q.scl_context.is_some() || q.chandasi || q.svaras {
            return Err("closed typed relation request".into());
        }
        let frame=q.frame.as_ref().ok_or("explicit typed frame required")?;
        return match q.mode.as_str() {"typed_license"=>licensing38::derive(frame),"typed_phonology"=>phonology39::derive(frame),"typed_context"=>context40::derive(frame),_=>relations37::derive(frame)};
    }
    if q.frame.is_some() {return Err("frame is exclusive to typed grammar modes".into());}

    let context = match q.scl_context.as_deref() {
        None => SclContext::Unspecified,
        Some("rgveda_verse_final") if q.chandasi && q.mode == "subanta" => SclContext::RgvedaVerseFinal,
        Some("rgveda_rc") if q.chandasi && matches!(q.mode.as_str(), "tinanta" | "krdanta") => SclContext::RgvedaRc,
        Some("kathaka_yajus") if q.chandasi && matches!(q.mode.as_str(), "tinanta" | "krdanta") => SclContext::KathakaYajus,
        Some("atma_priti_maituna") if matches!(q.mode.as_str(), "tinanta" | "krdanta") => SclContext::AtmaPritiMaituna,
        Some("atma_priti_lalasa") if matches!(q.mode.as_str(), "tinanta" | "krdanta") => SclContext::AtmaPritiLalasa,
        Some("study_recitation") if q.mode == "krdanta" => SclContext::StudyRecitation,
        Some("vedic_rt_variation") if q.chandasi && matches!(q.mode.as_str(), "tinanta" | "krdanta") => SclContext::VedicRtVariation,
        Some("vedic_sani_sequence") if q.chandasi && q.mode == "krdanta" => SclContext::VedicSaniSequence,
        Some("place_created_by") if q.mode == "taddhita" => SclContext::PlaceCreatedBy,
        Some("place_of_residence") if q.mode == "taddhita" => SclContext::PlaceOfResidence,
        Some("place_nearby") if q.mode == "taddhita" => SclContext::PlaceNearby,
        Some("ancestral_residence") if q.mode == "taddhita" => SclContext::AncestralResidence,
        Some("intransitive_human_speech") if q.mode == "tinanta" => SclContext::IntransitiveHumanSpeech,
        Some("agent_benefit") if q.mode == "tinanta" => SclContext::AgentBenefit,
        Some("collective_human_speech") if q.mode == "tinanta" => SclContext::CollectiveHumanSpeech,
        Some("angirasa_gotra") if q.mode == "taddhita" => SclContext::AngirasaGotra,
        Some("study_prohibited_time_place") if q.mode == "taddhita" => SclContext::StudyProhibitedTimePlace,
        Some("crossing_by_boat") if q.mode == "taddhita" => SclContext::CrossingByBoat,
        Some("ploughing") if q.mode == "taddhita" => SclContext::Ploughing,
        Some("tomorrow") if q.mode == "taddhita" => SclContext::Tomorrow,
        Some("frequent_action") if q.mode == "vakya" => SclContext::FrequentAction,
        Some("exhaustive_distribution") if q.mode == "vakya" => SclContext::ExhaustiveDistribution,
        Some("exclusion") if q.mode == "vakya" => SclContext::Exclusion,
        Some("vedic_meter_fill") if q.mode == "vakya" && q.chandasi => SclContext::VedicMeterFill,
        Some("proximity") if q.mode == "vakya" => SclContext::Proximity,
        Some("respective_allocation") if q.mode == "vakya" => SclContext::RespectiveAllocation,
        Some("recitation_gemination") if q.mode == "vakya" => SclContext::RecitationGemination,
        Some("sakatayana_recitation") if q.mode == "vakya" => SclContext::SakatayanaRecitation,
        Some("sakalya_recitation") if q.mode == "vakya" => SclContext::SakalyaRecitation,
        Some("long_vowel_recitation") if q.mode == "vakya" => SclContext::LongVowelRecitation,
        Some("shyai_solidification") if q.mode=="krdanta" => SclContext::ShyaiSolidification,
        Some("shyai_contact") if q.mode=="krdanta" => SclContext::ShyaiContact,
        Some("shyai_non_contact") if q.mode=="krdanta" => SclContext::ShyaiNonContact,
        Some("vitta_wealth_or_recognition") if q.mode=="krdanta" => SclContext::VittaWealthOrRecognition,
        Some("bitta_shard") if q.mode=="krdanta" => SclContext::BittaShard,
        Some("rna_debt") if q.mode=="krdanta" => SclContext::RnaDebt,
        Some("kshi_non_nyat") if q.mode=="krdanta" => SclContext::KshiNonNyat,
        Some("causative_agent_benefit") if q.mode=="tinanta" => SclContext::CausativeAgentBenefit,
        Some("caksh_ardhadhatuka") if q.mode=="krdanta" => SclContext::CakshArdhadhatuka,
        Some("vitta_ordinary_gain") if q.mode=="krdanta" => SclContext::VittaOrdinaryGain,
        Some("kshi_curse_or_wretchedness") if q.mode=="krdanta" => SclContext::KshiCurseOrWretchedness,
        Some("same_school") if q.mode=="taddhita" => SclContext::SameSchool,
        Some("same_womb") if q.mode=="taddhita" => SclContext::SameWomb,
        Some("kasika_dental_sha_variants") if q.mode=="sandhi" => SclContext::KasikaDentalShaVariants,
        Some("reciprocal_jan") if q.mode=="tinanta" => SclContext::ReciprocalJan,
        Some("effortless_agent") if q.mode=="krdanta" => SclContext::EffortlessAgent,
        Some("anc_motion") if q.mode=="krdanta" => SclContext::AncMotion,
        Some("anc_worship") if q.mode=="krdanta" => SclContext::AncWorship,
        _ => return Err("unsupported or incompatible explicit scl_context".into()),
    };
    let v=Vyakarana::builder().log_steps(true).is_chandasi(q.chandasi).use_svaras(q.svaras).scl_context(context).build();
    // Explicit first-particle or recitation requests use validated SLP1 words,
    // never an inferred morphological or semantic context.
    if q.mode=="vakya" && q.words.is_some() {
        use SclContext as C;
        if q.expression.is_some() || q.dhatu_pada.is_some() {return Err("closed vakya words request".into());}
        let words=q.words.as_ref().unwrap();
        if words.is_empty() || words.len()>12 || words.iter().any(|w|w.is_empty()||w.len()>80||!w.bytes().all(|b|b.is_ascii_alphabetic()||b==b'\'')){
            return Err("bounded SLP1 words required".into());
        }
        let (particle, allowed): (bool,&[&str]) = match context {
            C::Exclusion=>(true,&["8.1.5"]), C::VedicMeterFill=>(true,&["8.1.6"]),
            C::Proximity=>(true,&["8.1.7"]), C::RespectiveAllocation=>(true,&["8.1.14"]),
            C::RecitationGemination=>(false,&["8.4.46","8.4.47","8.4.49"]),
            C::SakatayanaRecitation=>(false,&["8.4.50"]), C::SakalyaRecitation=>(false,&["8.4.51"]),
            C::LongVowelRecitation=>(false,&["8.4.52"]),
            _=>return Err("explicit particle or recitation context required".into())
        };
        let padas:Vec<_>=words.iter().enumerate().map(|(i,w)|if i==0 && particle {Pada::nipata(w)}else{Pada::from_text(w)}).collect();
        let ps=v.derive_vakyas(&padas);
        if !ps.iter().any(|p|p.history().iter().any(|s|allowed.contains(&s.rule().code()))) {
            return Err("explicit context not established by native derivation".into());
        }
        return variants(ps);
    }
    if q.mode=="sandhi" {
        if q.expression.is_some()||q.dhatu_pada.is_some(){return Err("closed sandhi request".into());}
        let words=q.words.as_ref().ok_or("words required")?;
        if words.len()!=2 || words.iter().any(|w|w.is_empty()||w.len()>80||!w.bytes().all(|b|b.is_ascii_alphabetic()||b==b'\'')){return Err("two explicit SLP1 tokens required".into());}
        let ps = v.derive_vakyas(&words.iter().map(Pada::from_text).collect::<Vec<_>>());
        if context == SclContext::KasikaDentalShaVariants &&
            !ps.iter().any(|p| p.rule_choices().iter().any(|c| c.rule().code()=="8.4.40" && c.decision()==vidyut_prakriya::Decision::Decline)) {
            return Err("explicit research sandhi context not established by a supported native derivation".into());
        }
        return variants(ps);
    }
    if q.words.is_some()||q.mode!="tinanta"&&q.dhatu_pada.is_some(){return Err("incompatible request fields".into());}
    let expr=q.expression.as_ref().ok_or("expression required")?;
    if expr.len()>2048 {return Err("expression length limit".into());}
    let mut balance=0;
    for b in expr.bytes(){if b==b'(' {balance+=1;if balance>12{return Err("nesting limit".into());}} else if b==b')'{balance-=1;if balance<0{return Err("unbalanced".into());}}}
    if balance!=0{return Err("unbalanced".into());}
    let sexp=parse(expr)?;
    bounded(&sexp,0,&mut 0)?;
    let head=sexp.as_list()?.first().ok_or("head required")?.as_atom()?;
    // Empty lexicon: explicit supplied upadesha is preserved (no best-guess correction).
    let patha=Dhatupatha::from_text("").map_err(|e|format!("{e:?}"))?;
    let ev=LispEvaluator::new(&v,&patha);
    let mut ps=Vec::new();
    match (q.mode.as_str(),head) {
        ("tinanta","tiN")=>{
            let pada=match q.dhatu_pada.as_deref(){Some("Parasmaipada")=>Some(DhatuPada::Parasmaipada),Some("Atmanepada")=>Some(DhatuPada::Atmanepada),None=>None,_=>return Err("invalid pada".into())};
            let args=ev.eval_tinanta(&sexp,pada)?;
            for a in args {ps.extend(v.derive_tinantas(&a));}
        }
        ("subanta","sup")=>{
            let items=sexp.as_list()?;
            if items.len()==5 {
                // Unlike the Lisp convenience evaluator, the underlying Rust
                // Subanta API admits explicit declined slots for avyaya
                // (1.1.38 etc.). Preserve the source-requested slots.
                let l=items[2].as_atom()?;
                let linga=Linga::iter().find(|x| x.as_str()==l || format!("{:?}",x).eq_ignore_ascii_case(l)).ok_or("invalid linga")?;
                let vi=parse_vibhakti(items[3].as_atom()?)?;
                let va=parse_vacana(items[4].as_atom()?)?;
                for base in ev.eval_pratipadika(&items[1])? {ps.extend(v.derive_subantas(&Subanta::new(base,linga,vi,va)));}
            } else {for a in ev.eval_sup(&sexp,false)? {ps.extend(v.derive_subantas(&a));}}
        }
        ("krdanta","kft")=>{
            for a in ev.eval_krdanta(&sexp)? {
                let artha=a.artha();
                ps.extend(v.derive_krdantas(&a).into_iter().filter(|p| match artha{Some(x)=>p.artha()==Some(Artha::Krt(x)),None=>true}));
            }
        }
        ("taddhita","tadDita")=>{
            for a in ev.eval_taddhitanta(&sexp)? {
                let artha=a.artha();
                ps.extend(v.derive_taddhitantas(&a).into_iter().filter(|p| match artha{Some(x)=>matches!(p.artha(),Some(Artha::Taddhita(y)) if x.is_type_of(y)),None=>true}));
            }
        }
        ("samasa","samAsa")=>{for a in ev.eval_samasa(&sexp)? {ps.extend(v.derive_samasas(&a));}}
        ("stri","strI")=>{for a in ev.eval_stri(&sexp)? {ps.extend(v.derive_stryantas(a));}}
        ("vakya","vAkya")=>{for a in ev.eval_vakya(&sexp)? {ps.extend(v.derive_vakyas(&a));}}
        _=>return Err("unsupported mode or head mismatch".into())
    }
    // An explicit context cannot silently fall back to an unrelated grammar
    // path. Keep all optional variants if the operation was actually reached.
    let required_rule = match context {
        SclContext::Unspecified => None,
        SclContext::RgvedaVerseFinal => Some("7.1.57"),
        SclContext::RgvedaRc => Some("7.4.39"),
        SclContext::KathakaYajus => Some("7.4.38"),
        SclContext::AtmaPritiMaituna | SclContext::AtmaPritiLalasa => Some("7.1.51"),
        SclContext::StudyRecitation => Some("7.2.26"),
        SclContext::VedicRtVariation => Some("7.1.103"),
        SclContext::VedicSaniSequence => Some("7.2.69"),
        SclContext::PlaceCreatedBy => Some("4.2.68"),
        SclContext::PlaceOfResidence => Some("4.2.69"),
        SclContext::PlaceNearby => Some("4.2.70"),
        SclContext::AncestralResidence => Some("4.3.90"),
        SclContext::IntransitiveHumanSpeech => Some("1.3.49"),
        SclContext::AgentBenefit => Some("1.3.73"),
        SclContext::CollectiveHumanSpeech => Some("1.3.48"),
        SclContext::AngirasaGotra => Some("4.1.108"),
        SclContext::StudyProhibitedTimePlace => Some("4.4.71"),
        SclContext::CrossingByBoat => Some("4.4.91"),
        SclContext::Ploughing => Some("4.4.97"),
        SclContext::Tomorrow => Some("4.3.15"),
        SclContext::ShyaiSolidification | SclContext::ShyaiContact | SclContext::ShyaiNonContact => None,
        SclContext::VittaWealthOrRecognition | SclContext::VittaOrdinaryGain => Some("8.2.58"),
        SclContext::BittaShard => Some("8.2.59"),
        SclContext::RnaDebt => Some("8.2.60"),
        SclContext::KshiNonNyat => Some("6.4.60"),
        SclContext::CausativeAgentBenefit | SclContext::CakshArdhadhatuka => None,
        SclContext::KshiCurseOrWretchedness => Some("6.4.61"),
        SclContext::SameSchool => Some("6.3.87"),
        SclContext::SameWomb => Some("6.3.88"),
        SclContext::FrequentAction => Some("8.1.4"),
        SclContext::ExhaustiveDistribution => Some("8.1.4"),
        SclContext::Exclusion => Some("8.1.5"),
        SclContext::VedicMeterFill => Some("8.1.6"),
        SclContext::Proximity => Some("8.1.7"),
        SclContext::RespectiveAllocation => Some("8.1.14"),
        SclContext::RecitationGemination => None,
        SclContext::SakatayanaRecitation => Some("8.4.50"),
        SclContext::SakalyaRecitation => Some("8.4.51"),
        SclContext::LongVowelRecitation => Some("8.4.52"),
        SclContext::ReciprocalJan => Some("1.3.14"),
        SclContext::EffortlessAgent => Some("3.2.130"),
        SclContext::VedicSubjunctive => return Err("Rust-only research profile".into()),
        SclContext::AncMotion => Some("6.4.24"),
        SclContext::AncWorship => Some("7.2.53"),
        SclContext::KasikaDentalShaVariants => return Err("research profile requires sandhi mode".into()),

    };
    if let Some(rule) = required_rule {
        if !ps.iter().any(|p| p.history().iter().any(|s| s.rule().code() == rule)) {
            return Err("explicit context not established by a supported native derivation; clarify scope".into());
        }
    }
    if context == SclContext::CausativeAgentBenefit &&
        !ps.iter().any(|p|p.history().iter().any(|s|matches!(s.rule().code(),"1.3.89"|"1.3.89.1"))) {
        return Err("no applicable agent-benefit causative scope".into());
    }
    if context == SclContext::CakshArdhadhatuka &&
        !ps.iter().any(|p|p.history().iter().any(|s|matches!(s.rule().code(),"2.4.54"|"2.4.54.1"))) {
        return Err("no applicable caksh ardhadhatuka scope".into());
    }
    if matches!(context,SclContext::ShyaiSolidification | SclContext::ShyaiContact | SclContext::ShyaiNonContact)
        && !ps.iter().any(|p|p.history().iter().any(|s|matches!(s.rule().code(),"6.1.24"|"6.1.25"|"6.1.26"))) {
        return Err("no applicable explicit śyai context".into());
    }
    if context == SclContext::RecitationGemination &&
        !ps.iter().any(|p|p.history().iter().any(|s|matches!(s.rule().code(),"8.4.46"|"8.4.47"|"8.4.49"))) {
        return Err("no applicable explicit gemination scope".into());
    }
    variants(ps)
}
fn response(input: &str) -> Value {
    let report= if input.len()<=16384 {match serde_json::from_str::<Request>(input){
            Ok(q)=>match std::panic::catch_unwind(||derive(&q)){
                Ok(Ok(v))=>json!({"status":if v.is_empty(){"no_derivation_returned"}else{"derived"},"variants":v}),
                Ok(Err(e))=>json!({"status":"unsupported_request","reason":e,"variants":[]}),
                Err(_)=>json!({"status":"backend_error","variants":[]}),
            },
            Err(e)=>json!({"status":"unsupported_request","reason":e.to_string(),"variants":[]})
        }} else {json!({"status":"unsupported_request","reason":"input limit","variants":[]})};
    json!({"schema":"scl.rc6.native-derivation/1","source_revision":REV,"authorized":false,"executed":false,"report":report})
}
fn main(){
    if std::env::args().nth(1).as_deref()==Some("--jsonl"){
        let stdin=io::stdin();let mut out=io::stdout().lock();
        for line in stdin.lock().lines(){
            match line {Ok(s)=>{writeln!(out,"{}",response(&s)).expect("write"); out.flush().expect("flush");},Err(_)=>break}
        }
    } else {
        let mut input=String::new();
        if io::stdin().take(16385).read_to_string(&mut input).is_ok(){println!("{}",response(&input));}
    }
}
