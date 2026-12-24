// CERT85: productive inflection of a preselected historical stem.
// Separate research lane; no corpus annotation, target spelling, lexical
// inference, normative Paninian rule IDs, or execution authority.
use serde::Deserialize;
use serde_json::{json, Value};

const LETTERS: &str = "aAiIuUfFxXeEoOkgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshMH";
const VOWELS: &str = "aAiIuUfFxXeEoO";
const CONSONANTS: &str = "kgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh";
const TABLE: &str = include_str!("historical85-profiles.json");

#[derive(Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
enum Frame {
    Finite { stem: String, stem_kind: String, person: u8, number: u8,
        voice: String, profile: String, terminal_s: String, prefix: Option<String> },
    Nonfinite { stem: String, construction: String },
}

fn validate_stem(stem: &str) -> Result<(), String> {
    if stem.is_empty() || stem.len() > 64 || !stem.chars().all(|c| LETTERS.contains(c)) {
        return Err("invalid explicit SLP1 stem".into());
    }
    Ok(())
}

fn prefix_stem(stem: &str, prefix: Option<&str>) -> Result<(String,Value),String> {
    validate_stem(stem)?;
    let Some(p) = prefix else { return Ok((stem.to_string(),Value::Null)); };
    if !matches!(p, "anu"|"A"|"aBi"|"sam"|"ud") {return Err("unsupported prefix".into());}
    let mut realization=p;
    let mut rule="explicit_concat";
    if p=="sam" && stem.chars().next().is_some_and(|c| CONSONANTS.contains(c)) {
        realization="saM";rule="explicit_anusvara_candidate";
    }
    if p=="ud" && stem.starts_with('n') {realization="un";rule="explicit_d_n_assimilation_candidate";}
    let result=format!("{realization}{stem}");
    validate_stem(&result)?;
    let trace=json!({"prefix":p,"unprefixed_stem":stem,"realization":realization,"stem":result,"boundary_rule":rule});
    Ok((result,trace))
}

fn join(stem:&str,kind:&str,profile:&str,ending:&str)->String {
    let short=&stem[..stem.len()-1]; // validated nonempty ASCII
    if profile=="si_imperative" {return format!("{stem}{ending}");}
    if matches!(profile,"thematic_indicative"|"thematic_imperative"){
        return if ending.starts_with('e')||ending.starts_with('E') {format!("{short}{ending}")}else{format!("{stem}{ending}")};
    }
    if matches!(profile,"augmentless_root"|"root_primary_dual"){
        return if kind=="root_vowel" && ending.chars().next().is_some_and(|c|"aAeE".contains(c)){
            format!("{short}{ending}")
        }else{format!("{stem}{ending}")};
    }
    if matches!(profile,"weak_middle_plural"|"perfect_active_dual"|"metrical_imperative"){
        return format!("{stem}{ending}");
    }
    if matches!(kind,"thematic"|"root_vowel"){
        return if let Some(rest)=ending.strip_prefix('a'){format!("{short}A{rest}")}else{format!("{short}{ending}")};
    }
    format!("{stem}{ending}")
}

pub fn derive(frame:&Value)->Result<Vec<Value>,String>{
    let q:Frame=serde_json::from_value(frame.clone()).map_err(|e|e.to_string())?;
    match q {
        Frame::Nonfinite{stem,construction}=>{
            validate_stem(&stem)?;
            let suffix=match construction.as_str(){"infinitive_ase"=>"ase","infinitive_am"=>"am","active_participle_at"=>"at",_=>return Err("unsupported nonfinite construction".into())};
            Ok(vec![json!({"surface_slp1":format!("{stem}{suffix}"),"stem":stem,
                "ending":suffix,"construction":construction,"cell":null,
                "prefix_trace":null,"historical_hypothesis":true,"independently_adjudicated":false})])
        },
        Frame::Finite{stem,stem_kind,person,number,voice,profile,terminal_s,prefix}=>{
            let (stem,trace)=prefix_stem(&stem,prefix.as_deref())?;
            if !(1..=3).contains(&person)||!(1..=3).contains(&number){return Err("explicit person and number".into());}
            if !matches!(voice.as_str(),"active"|"middle")||!matches!(terminal_s.as_str(),"both"|"s"|"visarga"){return Err("explicit voice and terminal-s policy".into());}
            let p=profile.as_str();let k=stem_kind.as_str();let last=stem.chars().last().unwrap();
            let extra=matches!(p,"weak_middle_plural"|"perfect_active_dual"|"metrical_imperative");
            if extra{
                if p=="metrical_imperative" {
                    if k!="thematic"||last!='a'{return Err("thematic stem required".into());}
                }else if k!="athematic"||!CONSONANTS.contains(last){return Err("weak consonant stem required".into());}
            }else{
                if !matches!(k,"thematic"|"athematic"|"root_vowel"){return Err("unknown stem kind".into());}
                if k=="thematic"&&last!='a'{return Err("thematic stem must end in a".into());}
                if k=="root_vowel"&&last!='A'{return Err("only long-a root vowel".into());}
                if k=="athematic"&&VOWELS.contains(last)&&!matches!(p,"root_primary_dual"|"augmentless_root"|"si_imperative"){return Err("athematic consonant/glide stem required".into());}
                if matches!(p,"thematic_indicative"|"thematic_imperative")&&k!="thematic"{return Err("thematic stem required".into());}
                if matches!(p,"augmentless_root"|"root_primary_dual")&&k=="thematic"{return Err("root profile excludes thematic stem".into());}
                if p=="root_optative_middle"&&k!="athematic"{return Err("weak consonant stem required".into());}
            }
            let table:Value=serde_json::from_str(TABLE).map_err(|e|e.to_string())?;
            let options=table.get(p).ok_or("unknown profile")?;
            let cell=format!("{voice}:{person}:{number}");
            if p=="si_imperative"{
                if cell!="active:2:1"||k!="athematic"||last!='o'{return Ok(vec![]);}
                if stem!="ho"&&stem!="Sro"{return Err("unlicensed -si stem".into());}
            }
            let Some(rows)=options.get(&cell).and_then(Value::as_array) else{return Ok(vec![]);};
            let mut variants=vec![];
            for row in rows {
                let ending=row[0].as_str().ok_or("invalid profile table")?;
                let surface=join(&stem,k,p,ending);
                let mut spellings=vec![];
                if let Some(base)=surface.strip_suffix('s'){
                    if terminal_s!="visarga"{spellings.push((surface.clone(),"terminal_s_retained"));}
                    if terminal_s!="s"{spellings.push((format!("{base}H"),"terminal_visarga_option"));}
                }else{spellings.push((surface,"unchanged"));}
                for (word,orth) in spellings{
                    let mut item=json!({"surface_slp1":word,"ending":ending,"stem":stem,
                        "stem_kind":k,"orthography":orth,"profile":p,"cell":[person,number,voice],
                        "prefix_trace":trace,"historical_hypothesis":true,"independently_adjudicated":false});
                    if !extra{item["ending_type"]=row[1].clone();}
                    variants.push(item);
                }
            }
            Ok(variants)
        }
    }
}
