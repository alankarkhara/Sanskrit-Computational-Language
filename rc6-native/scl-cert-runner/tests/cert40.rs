use serde_json::{json,Value};
use std::{io::Write,process::{Command,Stdio},path::Path};
fn run(d:&str,f:&Value)->Value{
 let req=json!({"mode":"typed_context","frame":{"domain":d,"facts":f}});
 let mut p=Command::new(env!("CARGO_BIN_EXE_scl-cert-runner")).stdin(Stdio::piped()).stdout(Stdio::piped()).spawn().unwrap();
 p.stdin.take().unwrap().write_all(req.to_string().as_bytes()).unwrap();let r=p.wait_with_output().unwrap();assert!(r.status.success());
 let a:Value=serde_json::from_slice(&r.stdout).unwrap();assert_eq!(a["authorized"],false);assert_eq!(a["executed"],false);a
}
fn var(a:&Value)->&Value{&a["report"]["variants"][0]}
fn branches(a:&Value)->Vec<Value>{var(a)["analysis"]["value"].as_array().cloned().unwrap_or_default()}
fn hist(a:&Value,id:&str)->Vec<Value>{var(a)["history"].as_array().map(|h|h.iter().filter(|x|x["code"]==id&&x["operation"]=="typed_context"&&x["source"]=="Ashtadhyayi").cloned().collect()).unwrap_or_default()}
fn sorted(mut a:Vec<Value>)->Vec<Value>{a.sort_by_key(|x|x["rule_id"].as_str().unwrap().to_string());a}
#[test]
fn paired_context_operations(){
 let dir=Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/context40");
 let mut paths:Vec<_>=std::fs::read_dir(dir).unwrap().map(|e|e.unwrap().path()).collect();paths.sort();let mut errors=vec![];
 for p in paths{let stem=p.file_stem().unwrap().to_str().unwrap();let d=stem.split('-').next().unwrap();let cs:Vec<Value>=serde_json::from_str(&std::fs::read_to_string(&p).unwrap()).unwrap();for c in cs{
 let id=c["id"].as_str().unwrap();let pos=run(d,&c["facts"]);let neg=run(d,&c["negative"]);let h=hist(&pos,id);let n=hist(&neg,id);
 let expected=c["expected"].clone();let actual:Vec<_>=h.iter().map(|x|x["result"].clone()).collect();
 let positive_parity=sorted(branches(&pos))==sorted(c["expected_positive"].as_array().unwrap().clone());let negative_parity=sorted(branches(&neg))==sorted(c["expected_negative"].as_array().unwrap().clone());
 // No credit from an envelope error on a counterexample.
 let ok=positive_parity&&negative_parity&&actual==vec![expected.clone()]&&n.is_empty()&&var(&pos)["analysis"]["exhaustive"]==false&&var(&neg)["analysis"]["exhaustive"]==false;
 println!("CERT40_PROBE {}",json!({"domain":d,"index":c["index"],"rule":id,"passed":ok,"expected":expected,"actual":actual,"positive":h,"negative":n,"positive_parity":positive_parity,"negative_parity":negative_parity}));
 if !ok{errors.push(json!({"domain":d,"id":id,"index":c["index"],"actual_positive":branches(&pos),"actual_negative":branches(&neg),"expected_positive":c["expected_positive"],"expected_negative":c["expected_negative"],"status":pos["report"]["status"],"negative_status":neg["report"]["status"]}));}
 }}
 for e in &errors{println!("CERT40_FAILURE {e}");}assert!(errors.is_empty(),"{} fixture pairs failed",errors.len());
}
#[test]fn explicit_unknown_and_unauthorized(){
 let a=run("grade",&json!({"sound":"i","grade":"guna","rule_id":"1.1.3"}));assert_eq!(a["report"]["status"],"unsupported_request");
 let a=run("modality",&json!({"sense":"permission","time":"future"}));assert!(branches(&a).is_empty());assert_eq!(var(&a)["analysis"]["status"],"needs_evidence");
 let a=run("augment",&json!({"base":"gam","augment":"n","marker":"m"}));assert_eq!(branches(&a)[0]["license"],"ganm");
 let a=run("augment",&json!({"base":"gam","augment":"s","marker":"k"}));assert_eq!(branches(&a)[0]["license"],"gams");
}
#[test]fn compound_exception_and_unknown(){
 let f=json!({"frame":"genitive","connected":true,"case":6,"right_class":"noun","right_affix":"aka","meaning":"game"});
 let a=run("compound",&f);assert_eq!(hist(&a,"2.2.17").len(),1);assert_eq!(hist(&a,"2.2.8").len(),0);assert_eq!(hist(&a,"2.1.11").len(),0);
 let a=run("compound",&json!({"frame":"genitive","connected":true,"case":6,"right_class":"noun","right_affix":"aka","meaning":null}));assert!(branches(&a).is_empty());assert_eq!(var(&a)["analysis"]["status"],"needs_evidence");
 let a=run("suffix_roles",&json!({"affix":"kta","root":"vas","transitive":true}));assert_eq!(hist(&a,"3.4.72").len(),1);
}
