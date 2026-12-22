use serde_json::{json,Value};
use std::collections::BTreeSet;
use std::io::Write;
use std::process::{Command,Stdio};
fn run(domain:&str, facts:&Value)->Value {
    let mut p=Command::new(env!("CARGO_BIN_EXE_scl-cert-runner")).stdin(Stdio::piped()).stdout(Stdio::piped()).spawn().unwrap();
    let req=json!({"mode":"typed_relation","frame":{"domain":domain,"facts":facts}});
    p.stdin.take().unwrap().write_all(req.to_string().as_bytes()).unwrap();
    let o=p.wait_with_output().unwrap();
    assert!(o.status.success());
    let out:Value=serde_json::from_slice(&o.stdout).unwrap();
    assert_eq!(out["authorized"],false); assert_eq!(out["executed"],false);
    out
}
fn ids(v:&Value)->BTreeSet<String> {
    v["history"].as_array().unwrap().iter().map(|h| {
        assert_eq!(h["source"],"Ashtadhyayi");
        assert_eq!(h["operation"],"typed_designation");
        h["code"].as_str().unwrap().to_string()
    }).collect()
}
fn vals(v:&Value)->BTreeSet<String>{
    v.as_array().unwrap().iter().map(|x|x.as_str().unwrap().to_string()).collect()
}
#[test]
fn native_relations_case_pairs(){
    let rows:Vec<Value>=serde_json::from_str(include_str!("relations37-fixtures.json")).unwrap();
    let mut failed=Vec::new();
    for c in rows {
        let rid=c["id"].as_str().unwrap(); let domain=c["domain"].as_str().unwrap();
        let p=run(domain,&c["facts"]); let n=run(domain,&c["negative"]);
        let v=&p["report"]["variants"][0]; let bad=&n["report"]["variants"][0];
        let actual=vals(&v["analysis"]["values"]); let expected=vals(&c["expected"]);
        let positive_ids=ids(v); let negative_ids=ids(bad);
        let pass=actual==expected && positive_ids.contains(rid) && negative_ids.is_empty()
            && vals(&bad["analysis"]["values"]).is_empty()
            && v.get("surface_slp1").is_none()
            && v["analysis"]["status"]==if expected.len()==1 {"licensed"}else{"ambiguous"};
        println!("CERT37_PROBE {}",json!({"rule":rid,"passed":pass,"request":c["facts"],"domain":domain,
            "expected":expected,"actual":actual,"positive_ids":positive_ids,"negative_ids":negative_ids,
            "positive":v,"negative":bad}));
        if !pass {failed.push(rid.to_string());}
    }
    assert!(failed.is_empty(),"{failed:?}");
}
#[test]
fn incomplete_scopes_and_conflicting_analyses(){
    let v=run("karaka",&json!({"event_relation":true,"relation":"principal_means"}));
    assert_eq!(v["report"]["variants"][0]["analysis"]["status"],"needs_evidence");
    assert!(ids(&v["report"]["variants"][0]).is_empty());
    let a=run("karaka",&json!({"event_relation":true,"relation":"anger_target","root":"kruD","event":"anger","prefixed":true}));
    assert_eq!(a["report"]["variants"][0]["analysis"]["values"],json!(["karman"]));
    assert!(!ids(&a["report"]["variants"][0]).contains("1.4.37"));
    let a=run("karaka",&json!({"event_relation":true,"relation":"anger_target","root":"kruD","event":"anger"}));
    assert_eq!(a["report"]["variants"][0]["analysis"]["status"],"needs_evidence");
    let a=run("particle",&json!({"verb_prefix":false,"particle":"aDi","root":"kf","sense":"make"}));
    assert_eq!(a["report"]["variants"][0]["analysis"]["values"],json!(["gati","karmapravacaniya"]));
    let a=run("karaka",&json!({"event_relation":true,"relation":"causer","causative":true}));
    assert_eq!(a["report"]["variants"][0]["analysis"]["additional_designations"],json!(["hetu"]));
    let a=run("karaka",&json!({"event_relation":true,"relation":"causer","causative":"false"}));
    assert_eq!(a["report"]["status"],"unsupported_request");
    let a=run("karaka",&json!({"event_relation":true,"relation":"causer","invented":true}));
    assert_eq!(a["report"]["status"],"unsupported_request");
    let a=run("case",&json!({"expressed":true,"relation":"verbal_role","role":"karman"}));
    assert_eq!(a["report"]["variants"][0]["analysis"]["status"],"unsupported");
}
