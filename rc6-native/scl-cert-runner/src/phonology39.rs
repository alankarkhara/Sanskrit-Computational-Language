//! Native bounded phonology and accent operations, ported from CERT29–30.
//! SLP1 ASCII indices are byte/phoneme indices. Output is intermediate, or
//! explicitly attested-only; never a claim of unrestricted Sanskrit derivation.
use serde::Deserialize;
use serde_json::{json,Map,Value};
use std::collections::{BTreeMap,BTreeSet};
type Facts=Map<String,Value>;
const V:&str="aAiIuUfFxXeEoO";
const C:&str="kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh";
#[derive(Deserialize)]#[serde(deny_unknown_fields)]
struct Frame {domain:String,facts:Facts}
#[derive(Deserialize)]struct Rule {id:String,requires:BTreeMap<String,Value>,action:String,source:String}
fn get<'a>(f:&'a Facts,k:&str)->&'a Value{f.get(k).unwrap_or(&Value::Null)}
fn s<'a>(f:&'a Facts,k:&str)->Option<&'a str>{get(f,k).as_str()}
fn b(f:&Facts,k:&str)->bool{get(f,k)==true}
fn valid(w:&str)->bool{!w.is_empty()&&w.len()<=128&&w.chars().all(|c|V.contains(c)||C.contains(c)||"MH".contains(c))}
fn pos(w:&str)->Vec<usize>{w.char_indices().filter(|(_,c)|V.contains(*c)).map(|(i,_)|i).collect()}
fn idx(f:&Facts,k:&str,ps:&[usize])->Option<usize>{get(f,k).as_u64().and_then(|i|usize::try_from(i).ok()).filter(|i|ps.contains(i))}
fn forms(words:Vec<String>)->Value {let mut seen=BTreeSet::new();let words:Vec<_>=words.into_iter().filter(|x|seen.insert(x.clone())).collect();json!({"forms":words,"intermediate":true})}
fn one(w:impl Into<String>)->Value{forms(vec![w.into()])}
fn opt(w:&str,x:String)->Value{forms(vec![w.into(),x])}
fn flag(mut x:Value,k:&str,v:Value)->Value{x[k]=v;x}
fn change(w:&str,old:&str,new:&str,where_:&str,optional:bool)->Option<Value>{
 if old.is_empty(){return None}
 let x=match where_{"end"=>format!("{}{}",w.strip_suffix(old)?,new),"start"=>format!("{}{}",new,w.strip_prefix(old)?),_=>{if !w.contains(old){return None}w.replacen(old,new,1)}};
 // Prior tripadi replacement preserves optional alternatives, even if equal.
 Some(json!({"forms":if optional{vec![w.to_string(),x]}else{vec![x]},"intermediate":true}))
}
fn vowel_map(x:char,long:bool)->Option<char>{let (a,z)=if long{("aiufx","AIUFX")}else{("AIUFX","aiufx")};a.chars().position(|c|c==x).and_then(|i|z.chars().nth(i))}
fn morph(a:&str,f:&Facts,w:&str)->Option<Value>{
 let (op,arg)=a.split_once(':').unwrap_or((a,""));let last=w.chars().last()?;
 Some(match op{
 "surface"=>json!({"surface":arg,"attested_only":true}),"replace"=>one(arg),"optional"=>opt(w,arg.into()),
 "variants"=>forms(arg.split('|').map(str::to_string).collect()),"append"=>one(format!("{w}{arg}")),
 "prepend"=>one(format!("{arg}{w}")),"append_optional"=>opt(w,format!("{w}{arg}")),
 "retain"=>flag(one(w),"retained",json!(true)),"retain_or_an"=>flag(opt(w,"a".into()),"retained",json!(true)),
 "masculine"=>{let x=s(f,"masculine_stem")?;if x==w||!valid(x){return None}flag(one(x),"masculine_treatment",json!(true))},
 "block_masculine"=>flag(one(w),"blocked_masculine",json!(true)),
 o if o.starts_with("short")||o.starts_with("long")=>{
  if o=="long_two_a"&&(pos(w).len()!=2||last!='a')||o=="long_a"&&last!='a'||o.contains("_ik")&&!"iIuUfFxX".contains(last){return None}
  let x=format!("{}{}",&w[..w.len()-1],vowel_map(last,o.starts_with("long"))?);
  if o.contains("optional"){opt(w,x)}else{one(x)}
 },
 "ti_adri"=>one(format!("{}adri",&w[..*pos(w).last()?])),"ti_delete"=>one(&w[..*pos(w).last()?]),
 "final_ya_delete"=>{if w.ends_with("ya")&&w.len()>2&&C.contains(w.as_bytes()[w.len()-3] as char){one(format!("{}a",&w[..w.len()-2]))}
  else if w.ends_with('y')&&w.len()>1&&C.contains(w.as_bytes()[w.len()-2] as char){one(&w[..w.len()-1])}else{return None}},
 "elide_affix"=>flag(one(w),"elided_affix",json!(s(f,"following_affix")?)),
 "causative_ay_optional"=>forms(vec![format!("{w}i"),format!("{w}ay")]),
 o if o.starts_with("penultimate_")&&w.len()>1=>{let p=w.as_bytes()[w.len()-2] as char;
  if o=="penultimate_delete"&&V.contains(p){one(format!("{}{last}",&w[..w.len()-2]))}
  else {let x=format!("{}{}{last}",&w[..w.len()-2],vowel_map(p,o.contains("long"))?);if o.ends_with("optional"){opt(w,x)}else{one(x)}}},
 _=>return None})
}
fn sound(a:&str,f:&Facts,w:&str)->Option<Value>{
 let last=w.chars().last()?;
 // This function retains exact legacy intermediate-form semantics.
 Some(match a{
 "segment_long"=>{let seg=s(f,"segment")?;if !valid(seg){return None}one(format!("{}{}",&seg[..seg.len()-1],vowel_map(seg.chars().last()?,true)?))},
 "retain_first_semivowel"=>json!({"retain_sound":"v","blocked_samprasarana":true}),
 "retain_y"=>json!({"retain_sound":"y","blocked_samprasarana":true}),
 "elide_word"=>flag(one(""),"elision",json!(true)),
 "append_t_long_optional" if "AIUFXeEoO".contains(last)=>opt(w,format!("{w}t")),
 "vrddhi_optional"=>json!({"junction_options":["Ar","ordinary"],"intermediate":true}),
 o if o.starts_with("merge_following")=>{let x=if s(f,"next_word")==Some("om"){"om"}else{"A"};if o.ends_with("optional"){opt(w,x.into())}else{one(x)}},
 "vedic_plural_optional"=>forms(vec![format!("{w}s"),format!("{}yas",&w[..w.len()-1])]),
 "merge_sound"=>one("iti"),"merge_t_optional"=>forms(vec!["aw iti".into(),"a iti".into()]),
 "retain_ec" if "eo".contains(last)=>flag(one(w),"retain_junction",json!(true)),
 "nasal_retain"=>flag(one(w),"nasalized_final",json!(true)),
 o if o.starts_with("retain_")&&o.ends_with("_short")=>{let vs=if o=="retain_ik_short"{"iIuUfFxX"}else{"aAiIuUfFxX"};if !vs.contains(last){return None}
  flag(one(format!("{}{}",&w[..w.len()-1],vowel_map(last,false).unwrap_or(last))),"retain_junction",json!(true))},
 o if o.starts_with("ordinary_duration")=>json!({"morae_options":if o.ends_with("optional"){vec![2,3]}else{vec![2]},"treated_as_nonpluta":true}),
 "final_s_elide" if last=='s'=>one(&w[..w.len()-1]),"prepend_s" if w.starts_with('k')=>one(format!("s{w}")),
 "short_vowel_s" if "aiufx".contains(last)=>one(format!("{w}s")),
 _=>return morph(a,f,w)})
}
fn tripadi(a:&str,f:&Facts,w:&str)->Option<Value>{
 let last=w.chars().last()?;
 let rep=|old:&str,new:&str,loc:&str,optional:bool|change(w,old,new,loc,optional);
 Some(match a{
 "ru_end" if "smH".contains(last)=>json!({"intermediates":[format!("{}r",&w[..w.len()-1])],"marker":"u"}),
 "ru_end_n" if last=='n'=>json!({"intermediates":[format!("{}r",&w[..w.len()-1])],"marker":"u"}),
 "ru_or_r" if last=='s'=>json!({"intermediates":[format!("{}r",&w[..w.len()-1])],"marker_options":["u","none"]}),
 "retain_end"=>json!({"forms":[w],"retain_final":true}),
 "retain_s" if w.contains('s')=>json!({"forms":[w],"block_retroflex":true}),
 "retain_n" if w.contains('n')||w.contains('R')=>json!({"forms":[w],"block_retroflex":true}),
 "retain_t" if w.contains('t')=>json!({"forms":[w],"retain_t":true}),
 "light_effort"=>{let x=s(f,"sound")?;if !w.contains(x){return None}json!({"sound":x,"effort":"lighter"})},
 "elide_sound"=>return rep(s(f,"sound")?,"","first",false),
 "same_or_anusvara"=>return rep("m","M","end",true),
 "n_or_anusvara" if last=='m'=>json!({"forms":[format!("{}n",&w[..w.len()-1]),format!("{}M",&w[..w.len()-1])],"intermediate":true}),
 "v_or_u"=>json!({"forms":["u","v"],"intermediate":true}),
 o if o.ends_with("visarga_z")=>{if s(f,"next_word").and_then(|x|x.chars().next()).is_some_and(|c|!"kKgGNpPbBm".contains(c)){return None}return rep("H","z","end",o.starts_with("optional"))},
 o if o.ends_with("visarga_s")=>return rep("H","s","end",o.starts_with("optional")),
 "initial_z"=>return rep("s","z","start",false),"optional_initial_z"=>return rep("s","z","start",true),
 "first_s_to_z"=>return rep("s","z","first",false),"optional_s_to_z"=>return rep("s","z","first",true),
 "final_s_to_z"=>return rep("s","z","end",false),"optional_final_s_to_z"=>return rep("s","z","end",true),
 "first_n_to_R"=>return rep("n","R","first",false),"optional_n_to_R"=>return rep("n","R","first",true),"final_n_to_R"=>return rep("n","R","end",false),
 "block_doubling"=>json!({"forms":[w],"block_doubling":true}),"nasalize_final" if "aAiIuU".contains(last)=>json!({"forms":[w],"nasal_final_options":[true,false]}),
 "matup_m_to_v"=>return if w.ends_with("mat"){rep("mat","vat","end",false)}else{rep("matI","vatI","end",false)},
 "nut_before_affix"=>{let suf=s(f,"base_affix")?;let suf=if suf=="matup"{"mat"}else{suf};let prefix=w.strip_suffix(suf)?;json!({"intermediates":[format!("{prefix}n{suf}")],"augment":"nuw"})},
 "r_to_l_optional"=>return rep("r","l","first",true),"t_to_n"=>return rep("ta","na","end",false),_=>return None})
}
fn realize(d:&str,a:&str,f:&Facts)->Option<Value>{
 let w=s(f,"word")?;if !valid(w){return None}let ps=pos(w);
 Some(match d{
 "duplication"=>{if a=="yathayatham"{json!({"surface":"yaTAyaTam"})}else if a=="dvandvam"{json!({"surface":"dvandvam"})}else{
 let mut q=json!({"tokens":[w,w],"second_designation":"amredita","second_accent":"anudatta"});
 for k in ["bahuvrihi","karmadharaya"]{if a.ends_with(k){q["compound_treatment"]=json!(k)}}if a.starts_with("optional"){q["alternatives"]=json!([[w],[w,w]])}q}},
 "clausal_accent"=>{if matches!(a,"block_clitic"|"optional_clitic"|"ignore_for_position"|"keep_for_position"|"optional_position"){json!({"operation":a})}
 else{if get(f,"initial_foot")!=false{return None}if a.starts_with("low"){json!({"accent_by_vowel":vec!["anudatta";ps.len()],"gati_included":a.ends_with("gati")})}
 else if a.starts_with("retain"){json!({"accent":"retain_input","gati_included":a.ends_with("gati")})}
 else{json!({"alternatives":["retain_input","all_anudatta"]})}}},
 "pluta"=>{let i=if a=="first"{*ps.first()?}else if a=="selected"{let i=idx(f,"target_index",&ps)?;let c=w.as_bytes()[i] as char;
 if b(f,"target_not_r")&&"fF".contains(c)||b(f,"target_heavy")&&!"AIUFXeEoO".contains(c)&&!(i+2<w.len()&&!V.contains(w.as_bytes()[i+1] as char)&&!V.contains(w.as_bytes()[i+2] as char)){return None}i}else{*ps.last()?};
 if a=="om"{json!({"surface":format!("{}om",&w[..i]),"operation":"replace_ti"})}else{let mut q=json!({"vowel_index":i,"morae":3,"accent":if a.starts_with("low"){"anudatta"}else if a.starts_with("svarita"){"svarita"}else{"udatta"}});if a.starts_with("optional"){q["options"]=json!(["ordinary","pluta"])}q}},
 "accent6"=>{let first=*ps.first()?;let last=*ps.last()?;
 if a=="block_suffix"{json!({"block":"suffix_udatta"})}else if a=="first_last_it"{json!({"udatta_alternatives":[[first],[last],[idx(f,"it_index",&ps)?]]})}
 else{let indices=if a=="both"{vec![first,last]}else if a.ends_with("suffix")||a.starts_with("suffix_"){let i=idx(f,"suffix_vowel_index",&ps)?;vec![if a=="prior_suffix"{*ps.iter().filter(|&&x|x<i).last()?}else{i}]}
 else if a=="selected"{vec![idx(f,"target_index",&ps)?]}else if a.ends_with("penultimate"){vec![*ps.get(ps.len().checked_sub(2)?)?]}else if a.ends_with("first"){vec![first]}else{vec![last]};
 if a=="suffix_svarita"{json!({"svarita_indices":indices})}else if a=="suffix_low"{json!({"anudatta_indices":indices})}else if a.starts_with("optional"){json!({"udatta_alternatives":[indices,"retain_input"]})}else{json!({"udatta_indices":indices})}}},
 "pada82"|"pada83"|"pada84"=>return tripadi(a,f,w),"sound"=>return sound(a,f,w),"compound"|"anga"=>return morph(a,f,w),_=>return None})
}
fn match_row(r:&Rule,f:&Facts)->Option<Vec<String>>{let mut missing=Vec::new();for (k,v) in &r.requires{let x=get(f,k);if x.is_null(){missing.push(k.clone())}else if !v.as_array().map_or(x==v,|a|a.contains(x)){return None}}Some(missing)}
fn source(id:&str)->String{format!("https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/{}/{}.htm",&id[..1],id)}
fn add(branches:&mut Vec<Value>,hist:&mut Vec<Value>,id:&str,value:Value){
 branches.push(json!({"rule_id":id,"license":value}));hist.push(json!({"source":"Ashtadhyayi","code":id,"operation":"typed_phonology","result":value,"source_url":source(id),"scope":"composed from active native operations"}))
}
fn overrides(d:&str,id:&str)->Vec<String>{
 let ids:Vec<&str>=match (d,id){
 ("clausal_accent","8.1.37"|"8.1.38")=>vec!["8.1.28","8.1.36"],
 ("clausal_accent","8.1.55")=>vec!["8.1.28","8.1.19"],
 ("clausal_accent","8.1.73"|"8.1.74")=>vec!["8.1.72"],
 ("pada83","8.3.45")=>vec!["8.3.44"],("pada83","8.3.54")=>vec!["8.3.53"],
 ("compound","6.3.37"|"6.3.38"|"6.3.39"|"6.3.40"|"6.3.41")=>vec!["6.3.34"],
 ("anga","6.4.61")=>vec!["6.4.60"],("sound","6.1.74")=>vec!["6.1.76"],("sound","6.1.25")=>vec!["6.1.26"],
 ("accent6","6.1.175")=>vec!["6.1.174"],("accent6","6.1.192")=>vec!["6.1.189","6.1.190"],_=>vec![]};
 let n=id.rsplit('.').next().and_then(|x|x.parse::<usize>().ok()).unwrap_or(0);
 if d=="clausal_accent"&&(29..=70).contains(&n)&&ids.is_empty(){return vec!["8.1.28".into()]}
 if d=="accent6"&&id=="6.1.182"{return (168..182).map(|i|format!("6.1.{i}")).collect()}
 ids.into_iter().map(str::to_string).collect()
}
fn in_ids(ids:&BTreeSet<String>,r:&[&str])->bool{r.iter().any(|x|ids.contains(*x))}
fn extra(d:&str,f:&Facts,ids:&BTreeSet<String>,bs:&mut Vec<Value>,h:&mut Vec<Value>){
 let w=s(f,"word").unwrap_or("");let ps=pos(w);
 match d{
 "duplication"=>{if let Some(v)=bs.iter().find(|x|x["license"].get("tokens").is_some()).map(|x|x["license"]["tokens"].clone()){
 let k=bs.iter().any(|x|x["license"]["compound_treatment"]=="karmadharaya");add(bs,h,"8.1.1",json!({"tokens":v}));add(bs,h,"8.1.3",json!({"second_accent":"anudatta"}));if k{add(bs,h,"8.1.11",json!({"compound_treatment":"karmadharaya"}))}}},
 "clausal_accent"=>{if bs.iter().any(|x|x["license"].get("accent_by_vowel").is_some()){add(bs,h,"8.1.18",json!({"accent_by_vowel":vec!["anudatta";ps.len()]}))}},
 "pluta"=>{if b(f,"sentence_final")&&bs.iter().any(|x|x["license"].get("vowel_index").is_some()&&x["license"]["accent"]=="udatta"){if let Some(last)=ps.last(){if bs.iter().any(|x|x["license"]["vowel_index"]==json!(last)){add(bs,h,"8.2.82",json!({"ti_start":last,"morae":3,"accent":"udatta"}))}}}},
 "compound"=>{if b(f,"samhitA")&&bs.iter().any(|x|x["rule_id"].as_str().is_some_and(|x|x.starts_with("6.3.")&& x[4..].parse::<usize>().is_ok_and(|n|(115..140).contains(&n)))){add(bs,h,"6.3.114",json!({"junction":"samhita","no_pause":true}))}},
 "anga"=>{if s(f,"base_kind")==Some("anga")&&!bs.is_empty(){add(bs,h,"6.4.1",json!({"anga":w,"following_affix":get(f,"following_affix")}));
 if s(f,"following_affix_class")==Some("ardhadhatuka")&&in_ids(ids,&["6.4.53","6.4.54","6.4.57","6.4.58","6.4.59","6.4.60","6.4.61","6.4.95","6.4.99"]){add(bs,h,"6.4.46",json!({"anga":w,"suffix_class":"ardhadhatuka"}))}
 if b(f,"bha")&&matches!(s(f,"following_affix_initial_class"),Some("vowel"|"y"))&&get(f,"strong_case")==false&&in_ids(ids,&["6.4.141","6.4.142","6.4.150","6.4.151","6.4.152","6.4.153","6.4.162","6.4.170","6.4.171","6.4.172","6.4.173"]){add(bs,h,"6.4.129",json!({"anga":w,"designation":"bha"}))}}},
 "sound"=>{if b(f,"samhitA")&&bs.iter().any(|x|matches!(x["rule_id"].as_str(),Some("6.1.74"|"6.1.76"|"6.1.95"|"6.1.98"|"6.1.99"|"6.1.115"|"6.1.116"|"6.1.117"|"6.1.118"|"6.1.119"|"6.1.120"|"6.1.126"|"6.1.127"|"6.1.128"|"6.1.132"|"6.1.133"|"6.1.134"))){add(bs,h,"6.1.72",json!({"junction":"samhita","no_pause":true}))}
 if bs.iter().any(|x|x["rule_id"]=="6.1.138"||x["rule_id"]=="6.1.139"){let intermediate=w.replacen("k","sk",1);add(bs,h,"6.1.135",json!({"intermediate":intermediate,"augment":"suw","position":"before_k"}));if matches!(s(f,"intervening"),Some("aw"|"abhyasa")){add(bs,h,"6.1.136",json!({"intermediate":intermediate,"intervening":get(f,"intervening")}))}}},
 _=>()
 }
}
pub fn derive(frame:&Value)->Result<Vec<Value>,String>{
 let f:Frame=serde_json::from_value(frame.clone()).map_err(|e|e.to_string())?;let d=f.domain.as_str();
 if d=="tadraja"{return tadraja(&f.facts)}
 let data=match d{
 "duplication"=>include_str!("phonology39/duplication.json"),"clausal_accent"=>include_str!("phonology39/clausal_accent.json"),
 "pluta"=>include_str!("phonology39/pluta.json"),"pada82"=>include_str!("phonology39/pada82.json"),"pada83"=>include_str!("phonology39/pada83.json"),"pada84"=>include_str!("phonology39/pada84.json"),
 "compound"=>include_str!("phonology39/compound.json"),"anga"=>include_str!("phonology39/anga.json"),"sound"=>include_str!("phonology39/sound.json"),"accent6"=>include_str!("phonology39/accent6.json"),_=>return Err("invalid phonology domain".into())};
 let rows:Vec<Rule>=serde_json::from_str(data).map_err(|e|e.to_string())?;
 let kind=|x:&Value|if x.is_boolean(){0}else if x.as_i64().is_some(){1}else if x.is_string(){2}else{3};
 let mut types:BTreeMap<String,BTreeSet<i32>>=BTreeMap::new();for r in &rows{for (k,v) in &r.requires{let t=types.entry(k.clone()).or_default();if let Some(a)=v.as_array(){t.extend(a.iter().map(&kind))}else{t.insert(kind(v));}}}
 for k in ["word","domain"]{types.entry(k.into()).or_default().insert(2);}
 let extras:&[(&str,i32)]=match d{"clausal_accent"=>&[("initial_foot",0)],"pluta"=>&[("target_index",1),("sentence_final",0),("target_not_r",0),("target_heavy",0)],
 "compound"=>&[("masculine_stem",2)],"anga"=>&[("masculine_stem",2),("base_kind",2),("following_affix_class",2),("bha",0),("following_affix_initial_class",2),("strong_case",0),("following_affix",2)],
 "sound"=>&[("intervening",2)],"accent6"=>&[("suffix_vowel_index",1),("target_index",1),("it_index",1)],_=>&[]};
 for (k,t) in extras{types.entry((*k).into()).or_default().insert(*t);}
 for (k,v) in &f.facts{if !types.get(k).is_some_and(|ts|v.is_null()||(ts.contains(&kind(v))&&v.as_str().map_or(true,|s|s.len()<=128))){return Err(format!("unknown or mistyped premise: {k}"))}}
 if s(&f.facts,"domain").is_some_and(|x|x!=d){return Err("domain mismatch".into())}
 let mut branches=Vec::new();let mut hist=Vec::new();let mut pending=BTreeSet::new();let mut missing=BTreeSet::new();
 for r in &rows{if let Some(m)=match_row(r,&f.facts){if !m.is_empty(){pending.insert(r.id.clone());missing.extend(m)}else if let Some(v)=realize(d,&r.action,&f.facts){branches.push(json!({"rule_id":r.id,"license":v}));hist.push(json!({"source":"Ashtadhyayi","code":r.id,"operation":"typed_phonology","result":v,"conditions":r.requires,"action":r.action,"source_url":r.source}));}}}
 let ids:BTreeSet<_>=branches.iter().map(|x|x["rule_id"].as_str().unwrap().to_string()).collect();
 let blocked:BTreeSet<_>=ids.iter().flat_map(|id|overrides(d,id)).filter(|x|ids.contains(x)).collect();
 branches.retain(|x|!blocked.contains(x["rule_id"].as_str().unwrap()));hist.retain(|x|!blocked.contains(x["code"].as_str().unwrap()));
 let blocking_pending:BTreeSet<_>=pending.iter().filter(|id|overrides(d,id).iter().any(|x|ids.contains(x)&&!blocked.contains(x))).cloned().collect();
 extra(d,&f.facts,&ids,&mut branches,&mut hist);
 // Preserve provisional results, separately flag pending competing rules;
 // transformations are never applied to prose or authorized automatically.
 let status=if branches.is_empty(){if pending.is_empty(){"unsupported"}else{"needs_evidence"}}else if pending.is_empty(){"licensed"}else{"provisional"};
 Ok(vec![json!({"analysis":{"domain":d,"status":status,"value":branches,"pending":pending,"blocked":blocked,"missing":missing,"blocking_pending":blocking_pending,"exhaustive":false},"history":hist,"rule_choices":[],"evidence_kind":"native_typed_phonology"})])
}
fn tadraja(f:&Facts)->Result<Vec<Value>,String>{
 let fields=["base","affix","sense","historical_lexical_class"];
 if f.iter().any(|(k,v)|!fields.contains(&k.as_str())||!(v.is_null()||v.as_str().is_some_and(|s|s.len()<=128))){return Err("closed historical designation facts required".into())}
 let mut bs=Vec::new();let mut h=Vec::new();let missing:Vec<_>=fields.iter().filter(|k|get(f,k).is_null()).collect();
 if s(f,"base")==Some("paYcAla")&&s(f,"affix")==Some("aY")&&matches!(s(f,"sense"),Some("descent"|"king"))&&s(f,"historical_lexical_class")==Some("janapada_ksatriya"){
  add(&mut bs,&mut h,"4.1.174",json!({"designation":"tadraja","affix":"aY","surface_stem":"pAYcAla","historical_only":true}));
 }
 let status=if !bs.is_empty(){"licensed"}else if !missing.is_empty(){"needs_evidence"}else{"unsupported"};
 Ok(vec![json!({"analysis":{"domain":"tadraja","status":status,"value":bs,"pending":[],"blocked":[],"missing":missing,"blocking_pending":[],"exhaustive":false},"history":h,"rule_choices":[],"evidence_kind":"native_typed_phonology"})])
}
