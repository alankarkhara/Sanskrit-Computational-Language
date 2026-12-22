use serde_json::{json,Value};
use std::io::Write;
use std::process::{Command,Stdio};
use std::path::Path;
fn run(domain:&str,facts:&Value)->Value {
    let req=json!({"mode":"typed_license","frame":{"domain":domain,"facts":facts}});
    let mut p=Command::new(env!("CARGO_BIN_EXE_scl-cert-runner")).stdin(Stdio::piped()).stdout(Stdio::piped()).spawn().unwrap();
    p.stdin.take().unwrap().write_all(req.to_string().as_bytes()).unwrap();
    let o=p.wait_with_output().unwrap();assert!(o.status.success());
    let a:Value=serde_json::from_slice(&o.stdout).unwrap();
    assert_eq!(a["authorized"],false);assert_eq!(a["executed"],false);a
}
fn variant(a:&Value)->&Value {&a["report"]["variants"][0]}
fn matches(v:&Value,expected:&Value)->bool {
    v["analysis"]["value"]==expected["value"] &&
    v["analysis"]["pending"]==expected["pending"] &&
    v["analysis"]["blocked"]==expected["blocked"] &&
    v["analysis"]["exhaustive"]==false &&
    v["evidence_kind"]=="native_typed_license" && v.get("surface_slp1").is_none()
}
fn witnessed(v:&Value,rid:&str)->Vec<Value> {
    v["history"].as_array().map(|a|a.iter().filter(|h| h["code"]==rid && h["source"]=="Ashtadhyayi" && h["operation"]=="typed_license").cloned().collect()).unwrap_or_default()
}
fn target(expected:&Value,rid:&str)->Vec<Value> {
    expected["value"].as_array().unwrap().iter().filter(|b|b["rule_id"]==rid).map(|b|b["license"].clone()).collect()
}
fn batch(domain:&str) {
    let root=Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/licensing38");
    let mut files:Vec<_>=std::fs::read_dir(root).unwrap().map(|e|e.unwrap().path()).filter(|p|p.file_name().unwrap().to_string_lossy().starts_with(&format!("{domain}-"))).collect();
    files.sort();assert!(!files.is_empty());
    let mut failures=Vec::new();
    for path in files {
        let cases:Vec<Value>=serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        for c in cases {
            let rid=c["id"].as_str().unwrap();
            let p=run(domain,&c["facts"]);let n=run(domain,&c["negative"]);
            let v=variant(&p);let bad=variant(&n);
            let hits=witnessed(v,rid);let misses=witnessed(bad,rid);
            let expected=target(&c["expected"],rid);
            let actual:Vec<_>=hits.iter().map(|h|h["result"].clone()).collect();
            let pass=matches(v,&c["expected"])&&matches(bad,&c["expected_negative"])&&actual==expected&&!actual.is_empty()&&misses.is_empty();
            println!("CERT38_PROBE {}",json!({"domain":domain,"index":c["index"],"rule":rid,"passed":pass,
                "expected":expected,"actual":actual,"positive":hits,"negative":misses,
                "positive_parity":matches(v,&c["expected"]),"negative_parity":matches(bad,&c["expected_negative"])}));
            if !pass{failures.push(json!({"rid":rid,"facts":c["facts"],"actual":p,"negative":n,"expected":c["expected"],"expected_negative":c["expected_negative"]}));}
        }
    }
    for f in &failures {println!("CERT38_FAILURE {}",f);}
    assert!(failures.is_empty(),"{} failed fixture pairs",failures.len());
}
#[test]fn nominal(){batch("nominal")}
#[test]fn affix(){batch("affix")}
#[test]fn nonfinite(){batch("nonfinite")}
#[test]fn predicate(){batch("predicate")}
#[test]
fn uncertainty_precedence_and_scope(){
    let f=json!({"construction":"feminine","compound":"bahuvrihi","ending":"an","penultimate_a_elided":true});
    let a=run("nominal",&f);let v=variant(&a);
    assert_eq!(v["analysis"]["status"],"provisional");
    assert!(v["analysis"]["blocking_pending"].as_array().unwrap().contains(&json!("4.1.29")));
    assert!(v["analysis"]["missing"].as_array().unwrap().contains(&json!("register")));
    let mut f=f;f["register"]=json!("Vedic");
    let a=run("nominal",&f);let v=variant(&a);
    assert!(v["analysis"]["blocked"].as_array().unwrap().contains(&json!("4.1.28")));
    assert!(witnessed(v,"4.1.28").is_empty());assert!(!witnessed(v,"4.1.29").is_empty());
    let a=run("nominal",&json!({"rule_id":"4.1.29"}));
    assert_eq!(a["report"]["status"],"unsupported_request");
    let a=run("nominal",&json!({"penultimate_a_elided":"true"}));
    assert_eq!(a["report"]["status"],"unsupported_request");
    let a=run("affix",&json!({"root":"grah","prefix":"prati","register":"Vedic","base_kind":"dhatu"}));
    let v=variant(&a);
    let s=witnessed(v,"3.1.2");assert!(!s.is_empty());
    assert_eq!(s[0]["result"]["sequence_options"],json!([["grah","kyap"]]));
    let a=run("affix",&json!({"root":"grah","prefix":"prati","register":"Vedic","base_kind":null}));
    assert!(witnessed(variant(&a),"3.1.2").is_empty());
}
