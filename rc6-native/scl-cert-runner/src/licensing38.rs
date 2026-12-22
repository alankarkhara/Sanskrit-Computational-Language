//! CERT38: bounded native selection of contextual affix/nominal/nonfinite
//! licenses. This is a native typed grammar operation, not a full prakriya.
//! Conditions are inherited from the CERT28–30 developer profile. Caller
//! supplies explicit linguistic facts, never an Aṣṭādhyāyī rule selector.
use serde::Deserialize;
use serde_json::{json,Map,Value};
use std::collections::{BTreeMap,BTreeSet};
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Frame {domain:String,facts:Map<String,Value>}
#[derive(Deserialize)]
struct Rule {id:String,requires:BTreeMap<String,Value>,effect:Value,overrides:Vec<String>,source:String}
fn matching(rule:&Rule, facts:&Map<String,Value>)->Option<Vec<String>> {
    let mut missing=Vec::new();
    for (key,expected) in &rule.requires {
        match facts.get(key) {
            None|Some(Value::Null)=>missing.push(key.clone()),
            Some(v) if expected.as_array().map_or(v==expected,|a|a.contains(v))=>(),
            _=>return None,
        }
    }
    Some(missing)
}
fn rule_source(id:&str)->String {format!("https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/{}/{}.htm",id.chars().next().unwrap_or('0'),id)}
fn add_scope(branches:&mut Vec<Value>, history:&mut Vec<Value>, id:&str, parent:&str, effect:Value) {
    branches.push(json!({"rule_id":id,"license":effect}));
    history.push(json!({"source":"Ashtadhyayi","code":id,"operation":"typed_license",
        "result":effect,"derived_from":parent,"source_url":rule_source(id)}));
}
fn scopes(f:&Map<String,Value>, branches:&mut Vec<Value>, history:&mut Vec<Value>) {
    let get=|key:&str| f.get(key).unwrap_or(&Value::Null);
    let base=get("root").as_str().filter(|v|!v.is_empty()).or_else(||get("stem").as_str().filter(|v|!v.is_empty()));
    let Some(base)=base else {return;};
    for b in branches.clone() {
        let rid=b["rule_id"].as_str().unwrap();
        let Some(affixes)=b["license"]["affixes"].as_array().filter(|a|!a.is_empty()) else {continue;};
        let seq:Vec<_>=affixes.iter().map(|v|json!([base,v])).collect();
        if matches!(rid,"3.1.105"|"3.1.118"|"3.1.119"|"3.1.121"|"3.1.127"|"3.1.128"|"3.1.130"|"3.1.132"|"3.1.147"|"3.2.63"|"3.2.72"|"3.2.73"|"3.2.89"|"3.2.179"|"3.2.188") && get("base_kind")=="dhatu" {
            for id in ["3.1.1","3.1.2","3.1.91","3.1.93"] {
                add_scope(branches,history,id,rid,json!({"base":base,"affixes":affixes,"designation":if id=="3.1.1"{"pratyaya"}else{"krt"},"sequence_options":seq}));
            }
            if rid.starts_with("3.1.") && rid!="3.1.147" {
                add_scope(branches,history,"3.1.95",rid,json!({"affixes":affixes,"designation":"krtya"}));
            }
        }
        if rid=="3.2.79" && get("upapada").as_str().is_some_and(|v|!v.is_empty()) && get("base_kind")=="dhatu" {
            add_scope(branches,history,"3.1.92",rid,json!({"upapada":get("upapada"),"designation":"upapada","affixes":affixes}));
        }
        if matches!(rid,"3.2.89"|"3.2.88"|"3.2.92"|"3.2.105") && get("time")=="past" {
            add_scope(branches,history,"3.2.84",rid,json!({"time":"past","affixes":affixes}));
        }
        if rid.starts_with("4.") && matches!(get("base_kind").as_str(),Some("pratipadika"|"nyap"))
            && matches!(get("construction").as_str(),Some("taddhita"|"descent"|"feminine")) {
            add_scope(branches,history,"4.1.1",rid,json!({"sequence_options":seq,"base_kind":get("base_kind")}));
            if get("construction")=="feminine" && get("gender")=="Stri" {
                add_scope(branches,history,"4.1.3",rid,json!({"affixes":affixes,"gender":"Stri"}));
                if get("subordinate")==false {
                    add_scope(branches,history,"4.1.14",rid,json!({"affixes":affixes,"subordinate":false}));
                }
            } else if get("construction")!="feminine" {
                add_scope(branches,history,"4.1.76",rid,json!({"affixes":affixes,"designation":"taddhita"}));
                if get("connected")==true && get("first_semantic_term")==true {
                    add_scope(branches,history,"4.1.82",rid,json!({"sequence_options":seq,"alternative":"paraphrase"}));
                }
                if *affixes==vec![json!("aR")] && get("default_scope_verified")==true {
                    add_scope(branches,history,"4.1.83",rid,json!({"affixes":["aR"],"default":true}));
                }
            }
        }
    }
}
pub fn derive(frame:&Value)->Result<Vec<Value>,String> {
    let f:Frame=serde_json::from_value(frame.clone()).map_err(|e|e.to_string())?;
    let data=match f.domain.as_str(){
        "nominal"=>include_str!("licensing38/nominal.json"),
        "affix"=>include_str!("licensing38/affix.json"),
        "nonfinite"=>include_str!("licensing38/nonfinite.json"),
        "predicate"=>include_str!("licensing38/predicate.json"),
        _=>return Err("invalid typed license domain".into()),
    };
    let rules:Vec<Rule>=serde_json::from_str(data).map_err(|e|e.to_string())?;
    // Infer the admissible primitive types for every field from the scoped
    // profile. Some fields (e.g. compound) legitimately allow two types.
    let kind=|v:&Value|if v.is_boolean(){0} else if v.as_i64().is_some(){1} else if v.is_string(){2}else{3};
    let mut types:BTreeMap<String,BTreeSet<i32>>=BTreeMap::new();
    for r in &rules {
        for (k,v) in &r.requires {
            let ts=types.entry(k.clone()).or_default();
            if let Some(a)=v.as_array(){ts.extend(a.iter().map(&kind));}else{ts.insert(kind(v));}
        }
    }
    if f.domain=="affix" {
        for k in ["base_kind","construction","root","stem","time","upapada","gender"] {types.entry(k.into()).or_default().insert(2);}
        for k in ["subordinate","connected","first_semantic_term","default_scope_verified"]{types.entry(k.into()).or_default().insert(0);}
    }
    for (k,v) in &f.facts {
        if !types.get(k).is_some_and(|ts| v.is_null() || (ts.contains(&kind(v)) && v.as_str().map_or(true,|s|s.len()<=128))) {
            return Err(format!("unknown or mistyped premise: {k}"));
        }
    }
    let mut definite=Vec::new();let mut potential=Vec::new();
    for r in &rules {
        if let Some(m)=matching(r,&f.facts) {
            if m.is_empty(){definite.push(r);}else{potential.push((r,m));}
        }
    }
    let ids:BTreeSet<_>=definite.iter().map(|r|r.id.clone()).collect();
    let blocked:BTreeSet<_>=definite.iter().flat_map(|r|r.overrides.iter()).filter(|id|ids.contains(*id)).cloned().collect();
    let selected:Vec<_>=definite.into_iter().filter(|r|!blocked.contains(&r.id)).collect();
    let selected_ids:BTreeSet<_>=selected.iter().map(|r|r.id.clone()).collect();
    let mut branches=Vec::new();let mut history=Vec::new();
    for r in selected {
        let mut effect=r.effect.clone();
        if f.domain=="affix" {
            if effect["surface"]=="attested_input" {effect["surface"]=f.facts.get("word").ok_or("attested input absent")?.clone();}
            if let Some(variants)=effect["variants"].as_str(){effect["variants"]=json!(variants.split('|').collect::<Vec<_>>());}
        }
        branches.push(json!({"rule_id":r.id,"license":effect}));
        history.push(json!({"source":"Ashtadhyayi","code":r.id,"operation":"typed_license",
            "result":effect,"conditions":r.requires,"overrides":r.overrides,"source_url":r.source}));
    }
    let pending:BTreeSet<_>=potential.iter().map(|(r,_)|r.id.clone()).collect();
    let missing:BTreeSet<_>=potential.iter().flat_map(|(_,m)|m.iter().cloned()).collect();
    // A possible, not-yet-established exception cannot silently authorize
    // realization. All other definite licenses remain explicitly provisional.
    let blocking_pending:BTreeSet<_>=potential.iter().filter(|(r,_)|
         r.overrides.iter().any(|id|selected_ids.contains(id)) ||
         (!branches.is_empty() && (r.effect.get("exclude").is_some() || r.effect.get("exclude_inherited").is_some())))
         .map(|(r,_)|r.id.clone()).collect();
    if f.domain=="affix"{scopes(&f.facts,&mut branches,&mut history);}
    let status=if branches.is_empty(){if pending.is_empty(){"unsupported"}else{"needs_evidence"}}
        else if !pending.is_empty(){"provisional"}else{"licensed"};
    Ok(vec![json!({"analysis":{"domain":f.domain,"status":status,"value":branches,"pending":pending,
      "missing":missing,"blocking_pending":blocking_pending,"blocked":blocked,"exhaustive":false},
      "history":history,"rule_choices":[],"evidence_kind":"native_typed_license"})])
}
