use serde_json::{json,Value};
use std::io::Write;
use std::process::{Command,Stdio};
use std::path::Path;
fn run(domain:&str,facts:&Value)->Value {
    let req=json!({"mode":if domain=="affix"{"typed_license"}else{"typed_phonology"},"frame":{"domain":domain,"facts":facts}});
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
    matches!(v["evidence_kind"].as_str(),Some("native_typed_license"|"native_typed_phonology")) && v.get("surface_slp1").is_none()
}
fn witnessed(v:&Value,rid:&str)->Vec<Value> {
    v["history"].as_array().map(|a|a.iter().filter(|h| h["code"]==rid && h["source"]=="Ashtadhyayi" && matches!(h["operation"].as_str(),Some("typed_license"|"typed_phonology"))).cloned().collect()).unwrap_or_default()
}
fn target(expected:&Value,rid:&str)->Vec<Value> {
    expected["value"].as_array().unwrap().iter().filter(|b|b["rule_id"]==rid).map(|b|b["license"].clone()).collect()
}
fn batch(domain:&str) {
    let root=Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/phonology39");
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
            println!("CERT39_PROBE {}",json!({"domain":domain,"index":c["index"],"rule":rid,"passed":pass,
                "expected":expected,"actual":actual,"positive":hits,"negative":misses,
                "positive_parity":matches(v,&c["expected"]),"negative_parity":matches(bad,&c["expected_negative"])}));
            if !pass{failures.push(json!({"rid":rid,"facts":c["facts"],"actual":p,"negative":n,"expected":c["expected"],"expected_negative":c["expected_negative"]}));}
        }
    }
    for f in &failures {println!("CERT39_FAILURE {}",f);}
    assert!(failures.is_empty(),"{} failed fixture pairs",failures.len());
}

#[test]fn duplication(){batch("duplication")}
#[test]fn clausal_accent(){batch("clausal_accent")}
#[test]fn pluta(){batch("pluta")}
#[test]fn pada82(){batch("pada82")}
#[test]fn pada83(){batch("pada83")}
#[test]fn pada84(){batch("pada84")}
#[test]fn compound(){batch("compound")}
#[test]fn anga(){batch("anga")}
#[test]fn sound(){batch("sound")}
#[test]fn accent6(){batch("accent6")}
#[test]fn affix(){batch("affix")}
#[test]fn tadraja(){batch("tadraja")}
#[test]
fn uncertainty_and_precedence(){
 let a=run("pada83",&json!({"domain":"pada83","word":"sarpiH","affix":"is","compound":true,"first_member":true,"next_class":"velar_or_labial"}));
 assert!(witnessed(variant(&a),"8.3.45").len()>0);
 let a=run("pada83",&json!({"word":"sarpiH","affix":"is","compound":null,"first_member":true,"next_class":"velar_or_labial"}));
 assert!(witnessed(variant(&a),"8.3.45").is_empty());
 assert!(variant(&a)["analysis"]["pending"].as_array().unwrap().contains(&json!("8.3.45")));
 let a=run("sound",&json!({"word":"rAma","rule_id":"6.1.74"}));assert_eq!(a["report"]["status"],"unsupported_request");
 let a=run("tadraja",&json!({"base":"paYcAla","affix":"aY","sense":"descent"}));
 assert_eq!(variant(&a)["analysis"]["status"],"needs_evidence");
}
