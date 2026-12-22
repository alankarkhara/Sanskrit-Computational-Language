//! CERT37: bounded native semantic designation and vibhakti licensing.
//! The declarative conditions are ported from the reviewed CERT26 research
//! profile, not extracted from free prose. No action authority is inferred.
//! Unknown facts cannot satisfy or falsify an exception. Each rule's output
//! is a typed relation, not a fabricated morphological surface.
use serde::Deserialize;
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, BTreeSet};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Frame {
    domain: String,
    facts: Map<String, Value>,
}
#[derive(Deserialize)]
struct Rule {
    id: String,
    domain: String,
    requires: BTreeMap<String, Value>,
    results: Vec<String>,
    overrides: Vec<String>,
    source: String,
}
fn matching(r: &Rule, f: &Map<String, Value>) -> Option<Vec<String>> {
    let mut missing = Vec::new();
    for (key, expected) in &r.requires {
        match f.get(key) {
            None | Some(Value::Null) => missing.push(key.clone()),
            Some(v) if expected.as_array().map_or(v == expected, |a| a.contains(v)) => (),
            _ => return None,
        }
    }
    Some(missing)
}
fn result(status: &str, domain: &str, values: BTreeSet<String>,
          selected: &[&Rule], missing: BTreeSet<String>) -> Value {
    let history: Vec<_> = if values.is_empty() { vec![] } else {
        selected.iter().map(|r| json!({
            "source":"Ashtadhyayi","code":r.id,"operation":"typed_designation",
            "result":r.results,"conditions":r.requires,"overrides":r.overrides,
            "source_url":r.source
        })).collect()
    };
    let additional = if selected.iter().any(|r| r.id == "1.4.55") && !values.is_empty() {vec!["hetu"]} else {vec![]};
    json!({"analysis":{"domain":domain,"status":status,"values":values,"missing":missing,
          "additional_designations":additional},"history":history,"rule_choices":[],
          "evidence_kind":"native_typed_operation"})
}
fn unresolved(status: &str, domain: &str, key: &str) -> Vec<Value> {
    vec![result(status, domain, BTreeSet::new(), &[], [key.to_string()].into_iter().collect())]
}
pub fn derive(frame: &Value) -> Result<Vec<Value>, String> {
    let f: Frame = serde_json::from_value(frame.clone()).map_err(|e|e.to_string())?;
    let domain = f.domain.as_str();
    if !matches!(domain,"karaka"|"particle"|"case") {return Err("invalid relation domain".into());}
    let rules: Vec<Rule> = serde_json::from_str(include_str!("relations37.json")).map_err(|e|e.to_string())?;
    let rules: Vec<&Rule> = rules.iter().filter(|r|r.domain==domain).collect();
    // Closed field names and types inferred from the compiled rule schema,
    // with explicit gate fields. Null is the only unknown marker.
    let gate = match domain {"karaka"=>"event_relation","particle"=>"verb_prefix",_=>"expressed"};
    let mut types = BTreeMap::new();
    types.insert(gate.to_string(),true);
    for r in &rules {
        for (key,val) in &r.requires {
            let sample = val.as_array().and_then(|a|a.first()).unwrap_or(val);
            types.insert(key.clone(),sample.is_boolean());
        }
    }
    for (key,val) in &f.facts {
        match types.get(key) {
            Some(is_bool) if val.is_null() || (*is_bool && val.is_boolean()) || (!*is_bool && val.as_str().is_some_and(|s| s.len()<=128)) => (),
            _ => return Err(format!("unknown or mistyped relation premise: {key}")),
        }
    }
    let get = |key: &str| f.facts.get(key).unwrap_or(&Value::Null);
    let relation = get("relation").as_str();
    if domain != "particle" && relation.is_none() {return Ok(unresolved("needs_evidence",domain,"relation"));}
    if !(domain=="case" && matches!(relation,Some("nominal_only"|"address"))) {
        let required = domain=="karaka";
        if get(gate).as_bool()!=Some(required) {
            return Ok(unresolved(if get(gate).is_null() {"needs_evidence"} else {"unsupported"},domain,gate));
        }
    }
    if domain=="case" && relation==Some("krt_dependent") && get("ordinary_krt").as_bool()==Some(true)
        && matches!(get("affix").as_str(),Some("kta"|"ktavatu"|"Satf"|"SAnac"|"tfn"|"Kal"|"u"|"uka"|"lyap"|"ktvA"|"tumun")) {
        return Ok(unresolved("unsupported",domain,"inconsistent_krt_classification"));
    }
    let mut definite = Vec::new();
    let mut possible = Vec::new();
    for r in rules {
        if let Some(missing) = matching(r,&f.facts) {
            if missing.is_empty() {definite.push(r);} else {possible.push((r,missing));}
        }
    }
    let suppressed: BTreeSet<_> = definite.iter().flat_map(|r|r.overrides.iter().cloned()).collect();
    let selected: Vec<_> = definite.into_iter().filter(|r|!suppressed.contains(&r.id)).collect();
    let values: BTreeSet<String> = selected.iter().flat_map(|r|r.results.iter().cloned()).collect();
    let mut missing = BTreeSet::new();
    for (r,keys) in possible {
        let alternatives: BTreeSet<String> = r.results.iter().cloned().collect();
        if !suppressed.contains(&r.id) && (selected.is_empty() || alternatives != values) {
            missing.extend(keys);
        }
    }
    if !missing.is_empty() {
        return Ok(vec![result("needs_evidence",domain,BTreeSet::new(),&[],missing)]);
    }
    let status = match values.len() {0=>"unsupported",1=>"licensed",_=>"ambiguous"};
    Ok(vec![result(status,domain,values,&selected,BTreeSet::new())])
}
