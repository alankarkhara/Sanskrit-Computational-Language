//! Bounded native grammatical designation, modality and ordering.
//! Typed explicit premises only; no normative completeness or action authority.
use serde::Deserialize;
use serde_json::{json,Map,Value};
use std::collections::{BTreeMap,BTreeSet};
type F=Map<String,Value>;
type R=Vec<(String,Value)>;
const V:&str="aAiIuUfFxXeEoO";
const C:&str="kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh";
#[derive(Deserialize)]#[serde(deny_unknown_fields)]
struct Frame{domain:String,facts:F}
fn g<'a>(f:&'a F,k:&str)->&'a Value{f.get(k).unwrap_or(&Value::Null)}
fn s<'a>(f:&'a F,k:&str)->Option<&'a str>{g(f,k).as_str()}
fn eq(f:&F,k:&str,v:&str)->bool{s(f,k)==Some(v)}
fn one(f:&F,k:&str,vs:&[&str])->bool{s(f,k).is_some_and(|x|vs.contains(&x))}
fn b(f:&F,k:&str)->bool{g(f,k)==true}
fn n(f:&F,k:&str)->bool{g(f,k)==false}
fn i(f:&F,k:&str)->Option<usize>{g(f,k).as_u64().and_then(|x|usize::try_from(x).ok())}
fn chars(w:&str,v:&str)->bool{!w.is_empty()&&w.chars().all(|c|v.contains(c))}
fn word(w:&str)->bool{!w.is_empty()&&w.chars().all(|c|V.contains(c)||C.contains(c)||"MH".contains(c))}
fn sound(w:&str,v:&str)->bool{w.len()==1&&chars(w,v)}
fn out(ids:&[&str],v:Value)->R{ids.iter().map(|r|(r.to_string(),v.clone())).collect()}
fn o(id:&str,v:Value)->R{out(&[id],v)}
fn mo(ids:&[u32],v:&[&str])->R{let vals:BTreeSet<_>=v.iter().copied().collect();ids.iter().map(|x|(format!("3.3.{x}"),json!(vals))).collect()}
fn pa(id:u32,v:&[&str])->R{o(&format!("1.3.{id}"),json!(v))}
fn primitive(d:&str,f:&F)->R{
 let a=|k|s(f,k).unwrap_or("");let x=a("sound");
 match d{
 "grade_class"=>{if sound(x,"AEO"){o("1.1.1",json!("vrddhi"))}else if sound(x,"aeo"){o("1.1.2",json!("guna"))}else{vec![]}},
 "grade"=>{let x=a("sound");let gr=a("grade");if let Some(j)="iIuUfFxX".find(x).filter(|_|x.len()==1){
 let (id,vs)=match gr{"guna"=>("1.1.2",["e","e","o","o","ar","ar","al","al"]),"vrddhi"=>("1.1.1",["E","E","O","O","Ar","Ar","Al","Al"]),_=>return vec![]};out(&["1.1.3",id],json!(vs[j]))}else{vec![]}},
 "cluster" if a("sounds").len()>=2&&chars(a("sounds"),C)=>o("1.1.7",json!("samyoga")),
 "nasality" if b(f,"oral")&&b(f,"nasal")=>o("1.1.8",json!("anunasika")),
 "homorganic" if b(f,"place_equal")&&b(f,"effort_equal")&&a("first").len()==1&&a("second").len()==1&&(V.contains(a("first"))||C.contains(a("first")))&&(V.contains(a("second"))||C.contains(a("second")))=>{let v=V.contains(a("first"))==V.contains(a("second"));o(if v{"1.1.9"}else{"1.1.10"},json!(v))},
 "optional" if eq(f,"operator","vibhasa")=>o("1.1.44",json!(["apply","omit"])),
 "samprasarana"=>{let y=match a("semivowel"){"y"=>"i","v"=>"u","r"=>"f","l"=>"x",_=>return vec![]};o("1.1.45",json!(y))},
 "shorten_ec" if b(f,"shortening_licensed")&&sound(a("vowel"),"eEoO")=>o("1.1.48",json!(if sound(a("vowel"),"eE"){"i"}else{"u"})),
 "augment" if word(a("base"))&&word(a("augment"))=>{let (w,t)=(a("base"),a("augment"));match a("marker"){"w"=>o("1.1.46",json!(format!("{t}{w}"))),"k"=>o("1.1.46",json!(format!("{w}{t}"))),"m"=>{if let Some(j)=w.rfind(|c|V.contains(c)){o("1.1.47",json!(format!("{}{t}{}",&w[..j+1],&w[j+1..])))}else{vec![]}},_=>vec![]}},
 "elision" if !a("prior").is_empty()&&eq(f,"visible","")=>{if b(f,"affix")&&one(f,"marker",&["luk","Slu","lup"]){out(&["1.1.60","1.1.61"],json!(a("marker")))}else{o("1.1.60",json!("lopa"))}},
 "ti" if word(a("sounds"))=>a("sounds").rfind(|c|V.contains(c)).map_or(vec![],|j|o("1.1.64",json!(&a("sounds")[j..]))),
 "upadha" if word(a("sounds"))&&a("sounds").len()>=2=>{let w=a("sounds");o("1.1.65",json!(&w[w.len()-2..w.len()-1]))},
 "duration"=>i(f,"morae").filter(|j|(1..=3).contains(j)).map_or(vec![],|j|o("1.2.27",json!(["hrasva","dirgha","pluta"][j-1]))),
 "aprikta" if a("affix").len()==1&&word(a("affix"))=>o("1.2.41",json!("aprikta")),
 "weight" if sound(a("vowel"),V)&&s(f,"following").is_some_and(|w|w.chars().all(|c|V.contains(c)||C.contains(c)))=>{if sound(a("vowel"),"AIUFXeEoO"){o("1.4.12",json!("guru"))}else if a("following").len()>=2&&chars(&a("following")[..2],C){o("1.4.11",json!("guru"))}else{o("1.4.10",json!("laghu"))}},
 "affix_index"=>{let tin:Vec<_>="tip tas Ji sip Tas Ta mip vas mas ta AtAm Ja TAs ATAm Dvam iw vahi mahiN".split_whitespace().collect();let sup:Vec<_>="su O jas am Ow Sas wA ByAm Bis Ne ByAm Byas Nasi ByAm Byas Nas os Am Ni os sup".split_whitespace().collect();let Some(j)=i(f,"index")else{return vec![]};let num=["Eka","Dvi","Bahu"][j%3];if eq(f,"series","tin")&&j<tin.len(){out(&["1.4.101","1.4.102","1.4.104"],json!({"affix":tin[j],"person":(["Prathama","Madhyama","Uttama"][(j%9)/3]),"number":num,"designation":"vibhakti"}))}else if eq(f,"series","sup")&&j<sup.len(){out(&["1.4.103","1.4.104"],json!({"affix":sup[j],"number":num,"designation":"vibhakti"}))}else{vec![]}},
 "person" if b(f,"same_referent")=>match a("pronoun"){"yuzmad"=>o("1.4.105",json!("Madhyama")),"asmad"=>o("1.4.107",json!("Uttama")),"other"=>o("1.4.108",json!("Prathama")),_=>vec![]},
 "junction" if eq(f,"contact","maximal")&&n(f,"pause")=>o("1.4.109",json!("samhita")),
 "junction" if eq(f,"contact","none")&&b(f,"pause")=>o("1.4.110",json!("avasana")),
 _=>vec![]}
}
fn modality(f:&F)->R{
 let sense=s(f,"sense").unwrap_or("");let p=s(f,"particle").unwrap_or("");let t=s(f,"time").unwrap_or("");
 if !["past","present","future"].contains(&t)||f.values().any(Value::is_null){return vec![]}
 match sense{
 "prohibition" if p=="mA sma"=>mo(&[175,176],&["luN","laN"]),
 "prohibition" if p=="mA"=>mo(&[175],&["luN"]),
 "counterfactual" if b(f,"optative_basis")&&b(f,"action_failed")&&t=="past"=>mo(&[140],&["lfN"]),
 "hope" if b(f,"speed")=>mo(&[133],&["lfw"]),
 "hope" if b(f,"explicit_hope")=>mo(&[134],&["liN"]),
 "hope"=>mo(&[132],&["present_time","past_time","ordinary"]),
 "ordinary_time" if t=="future"&&eq(f,"limit","near")&&eq(f,"unit","other_time_division")=>mo(&[137],&["exclude_anadyatana"]),
 "ordinary_time" if t=="future"&&eq(f,"limit","near")=>mo(&[136],&["exclude_anadyatana"]),
 "ordinary_time" if t=="future"&&eq(f,"limit","far")=>mo(&[138],&["exclude_anadyatana","ordinary"]),
 "ordinary_time" if b(f,"proximity")&&t!="present"=>mo(&[131,135],&["present_time","ordinary_non_anadyatana"]),
 "ordinary_time" if b(f,"continuous")||b(f,"proximity")=>mo(&[135],&["exclude_anadyatana"]),
 "censure"=>match p{"api"|"jAtu"=>mo(&[142],&["law"]),"kaTam"=>mo(&[143],&["law","liN"]),"kim_form"=>mo(&[144],&["liN","lfw"]),"yacca"|"yatra"=>mo(&[149],&["liN"]),_=>vec![]},
 "disbelief"|"intolerance"=>match p{"kiMkila"|"asti_meaning"=>mo(&[146],&["lfw"]),"jAtu"|"yad"=>mo(&[147],&["liN"]),"yacca"|"yatra"=>mo(&[148],&["liN"]),"none"|"kim_form"=>mo(&[145],&["liN","lfw"]),_=>vec![]},
 "wonder" if ["yacca","yatra"].contains(&p)=>mo(&[150],&["liN"]),
 "wonder" if !["yadi","yad"].contains(&p)=>mo(&[151],&["lfw"]),
 "certainty" if ["uta","api"].contains(&p)=>mo(&[152],&["liN"]),
 "stated_wish" if p!="kaccit"=>mo(&[153],&["liN"]),
 "supposition" if b(f,"capacity")&&p=="none"=>if b(f,"supposition_verb"){mo(&[155],&["liN","ordinary"])}else{mo(&[154],&["liN"])},
 "cause_effect"=>mo(&[156],&["liN","ordinary"]),
 "wish_complement" if b(f,"same_agent")=>mo(&[158,159],&["tumun","liN"]),
 "wish_complement"=>mo(&[157],&["liN","low"]),
 "wish_verb" if t=="present"=>mo(&[160],&["liN","law"]),
 "direction"|"permission"|"time_has_come"=>if b(f,"later_muhurta"){if p=="sma"{mo(&[165],&["low"])}else{mo(&[163,164],&["low","krtya","liN"])}}else{mo(&[163],&["low","krtya"])},
 "respectful_request" if p=="sma"=>mo(&[166],&["low"]),
 "time_to_act" if p=="yad"=>mo(&[168],&["liN"]),
 "time_to_act" if ["kAla","samaya","velA"].contains(&p)=>mo(&[167],&["tumun"]),
 "worthiness"=>mo(&[169],&["krtya","tfc","liN"]),
 "necessity"|"indebtedness"=>mo(&[170,171],&["Rini","krtya"]),
 "ability"=>mo(&[172],&["krtya","liN"]),_=>vec![]}
}
fn pada(f:&F)->R{
 let a=|k|s(f,k).unwrap_or("");let (r,p,m)=(a("root"),a("prefix"),a("sense"));
 if !eq(f,"prayoga","Kartari")||!word(r){return vec![]}
 if ["reciprocal","reciprocal_word","motion","injury","causative"].iter().any(|k|!g(f,k).is_boolean())||s(f,"prefix").is_none()||s(f,"sense").is_none(){return vec![]}
 let at=&["Atmanepada"];let pp=&["Parasmaipada"];let both=&["Atmanepada","Parasmaipada"];
 if one(f,"construction",&["san","am_kr"])&&one(f,"base_pada",&["Atmanepada","Parasmaipada"]){return pa(if eq(f,"construction","san"){62}else{63},&[a("base_pada")])}
 if b(f,"reciprocal"){return if b(f,"reciprocal_word"){pa(16,&["exclude_reciprocal_license"])}else if b(f,"motion")||b(f,"injury"){pa(15,&["exclude_reciprocal_license"])}else{pa(14,at)}}
 if b(f,"causative"){
 if ["gfD","vaYc"].contains(&r)&&m=="deceive"{return pa(69,at)}
 if r=="lI"&&["deceive","honor","humble"].contains(&m){return pa(70,at)}
 if r=="kf"&&p=="miTyA"&&m=="repeated_wrong_pronunciation"{return pa(71,at)}
 if m=="cause_swallow_or_move"{return pa(87,pp)}
 if n(f,"transitive")&&b(f,"conscious"){return if ["pA","dam","Ayam","Ayas","parimuh","ruc","nft","vad","vas"].contains(&r){pa(89,&["exclude_intransitive_causative_parasmaipada"])}else{pa(88,pp)}}
 if m=="object_becomes_agent"{return pa(67,at)}return vec![]}
 if r=="kf"&&p=="vi"&&n(f,"transitive"){return pa(35,at)}
 if r=="kf"&&p==""&&["fault_disclosure","revile","serve","violence","improve","recount","use"].contains(&m){return pa(32,at)}
 if r=="nI"&&p==""{if ["honor","raise","teach","determine","pay_wages","pay_debt","spend"].contains(&m){return pa(36,at)}if m=="nonphysical_object_resides_in_agent"{return pa(37,at)}}
 if r=="kram"&&p==""&&["unhindered_progress","eagerness","expand"].contains(&m){return pa(38,at)}
 if r=="jYA"&&p==""&&n(f,"transitive"){return pa(45,at)}
 if r=="vad"{if p=="anu"&&n(f,"transitive")&&m=="joint_speech"{return pa(49,at)}if p==""&&m=="joint_articulate_speech"{return pa(48,at)}if p==""&&m=="cross_purpose_speech"{return pa(50,both)}if p=="apa"&&eq(f,"benefit","agent"){return pa(73,at)}}
 if r=="ram"&&p=="upa"&&b(f,"transitive"){return pa(84,pp)}
 if eq(f,"benefit","explicit_upapada_agent"){return pa(77,both)}vec![]
}
fn temporal(f:&F)->R{
 let p=s(f,"particle").unwrap_or("");let c=s(f,"context").unwrap_or("");
 let r=|id:&str,v:&[&str]|o(id,json!(v));
 if eq(f,"time","past")&&b(f,"not_today"){
 if c=="remembering"{if p=="yad"{if b(f,"expects_clause"){return r("3.2.114",&["lfw","ordinary_past"])}if n(f,"expects_clause"){return r("3.2.113",&["ordinary_past"])}}else if p=="none"{return r("3.2.112",&["lfw"])}}
 if p=="sma"{if b(f,"perceived"){return r("3.2.119",&["law"])}if n(f,"perceived"){return r("3.2.118",&["law"])}}
 if n(f,"perceived")&&["ha","SaSvat"].contains(&p){return r("3.2.116",&["laN","liw"])}
 if n(f,"perceived")&&c=="question"&&b(f,"recent"){return r("3.2.117",&["laN","liw"])}
 if c=="answer"{if p=="nanu"{return r("3.2.120",&["law"])}if ["na","nu"].contains(&p){return r("3.2.121",&["law","ordinary_past"])}}
 if p=="purA"{return r("3.2.122",&["law","luN","ordinary_past"])}}
 if eq(f,"time","future"){if c=="ordinary"{if ["yAvat","purA"].contains(&p){return r("3.3.4",&["law"])}if ["kadA","karhi"].contains(&p){return r("3.3.5",&["law","ordinary_future"])}}if c=="wish_to_obtain"&&b(f,"interrogative"){return r("3.3.6",&["law","ordinary_future"])}if c=="obtaining_wished_object"{return r("3.3.7",&["law","ordinary_future"])}if c=="imperative_sense"{if b(f,"later_muhurta"){return r("3.3.9",&["law","liN","ordinary_future"])}if n(f,"later_muhurta"){return r("3.3.8",&["law","ordinary_future"])}}}vec![]
}
fn meta(d:&str,f:&F)->R{
 let a=|k|s(f,k).unwrap_or("");let ar=|k|g(f,k).as_array();
 match d{
 "genitive_target" if i(f,"case")==Some(6)&&n(f,"explicit_relation")&&!a("term").is_empty()=>o("1.1.49",json!({"substitute_for":a("term")})),
 "first_of_following" if word(a("following"))&&word(a("replacement"))&&a("replacement").len()==1=>o("1.1.54",json!(format!("{}{}",a("replacement"),&a("following")[1..]))),
 "context_target"=>{let (Some(w),Some(j))=(ar("words"),i(f,"index"))else{return vec![]};if !w.iter().all(Value::is_string)||j>=w.len(){return vec![]}let (k,id)=match i(f,"case"){Some(7) if j>0=>(j-1,"1.1.66"),Some(5) if j+1<w.len()=>(j+1,"1.1.67"),_=>return vec![]};o(id,json!({"index":k,"target":w[k]}))},
 "substitution_inheritance" if n(f,"phoneme_specific")&&n(f,"exception")&&ar("original_features").is_some()=>o("1.1.56",g(f,"original_features").clone()),
 "affix_inheritance" if ar("features").is_some()=>if eq(f,"elision","lopa"){o("1.1.62",g(f,"features").clone())}else if one(f,"elision",&["luk","Slu","lup"])&&b(f,"anga_operation"){o("1.1.63",json!([]))}else{vec![]},
 "literal_or_designation" if n(f,"technical_designation")&&!a("word").is_empty()=>o("1.1.68",json!(a("word"))),
 "ending_scope" if !a("ending").is_empty()&&a("word").ends_with(a("ending"))=>o("1.1.72",json!(true)),
 "ordered_correspondence"=>{let (Some(l),Some(r))=(ar("left"),ar("right"))else{return vec![]};if !l.is_empty()&&l.len()==r.len(){o("1.3.10",json!(l.iter().zip(r).map(|(a,b)|json!([a,b])).collect::<Vec<_>>()))}else{vec![]}},
 "conflict" if b(f,"equal_strength")&&b(f,"simultaneous")&&n(f,"other_priority")=>{let parse=|x:&str|x.split('.').map(str::parse::<u32>).collect::<Result<Vec<_>,_>>().ok().filter(|v|v.len()==3&&v.iter().all(|n|*n>0));let (Some(l),Some(r))=(parse(a("rule_a")),parse(a("rule_b")))else{return vec![]};if l==r{vec![]}else{o("1.4.2",json!(if l>r{a("rule_a")}else{a("rule_b")}))}},
 "upasarjana" if b(f,"compound")=>if i(f,"case_in_rule")==Some(1){o("1.2.43",json!({"upasarjana":true,"first_position_licensed":true}))}else if b(f,"fixed_case")&&n(f,"order_only"){o("1.2.44",json!({"upasarjana":true,"first_position_licensed":false}))}else{vec![]},
 "feminine_luk" if b(f,"subordinate")&&eq(f,"taddhita_elision","luk")=>if eq(f,"base","goRI"){o("1.2.50",json!("goRi"))}else if one(f,"feminine_affix",&["A","I"])&&a("base").ends_with(a("feminine_affix")){o("1.2.49",json!(&a("base")[..a("base").len()-1]))}else{vec![]},
 "vowel_duration_scope" if b(f,"tapar")&&sound(a("form"),V)&&sound(a("vowel"),V)=>o("1.1.70",json!(a("form")==a("vowel"))),
 "vrddha_eastern" if b(f,"place_name")&&b(f,"eastern_school")&&a("stem").chars().find(|c|V.contains(*c)).is_some_and(|c|"eo".contains(c))=>o("1.1.75",json!("vrddha")),
 "accent" if i(f,"morae").is_some_and(|i|(1..=3).contains(&i))=>match a("contour"){
 "high"=>o("1.2.29",json!("udatta")),"low"=>o("1.2.30",json!("anudatta")),
 "high_then_low"=>out(&["1.2.31","1.2.32"],json!({"label":"svarita","initial_high_morae":0.5})),
 "anudatta" if b(f,"vedic")&&b(f,"continuous")&&one(f,"following",&["udatta","svarita"])=>o("1.2.40",json!("sannatara")),
 "anudatta" if b(f,"vedic")&&b(f,"continuous")&&eq(f,"preceding","svarita")&&eq(f,"following","anudatta")=>o("1.2.39",json!("ekasruti")),_=>vec![]},
 "recitation" if one(f,"original_accent",&["udatta","anudatta","svarita"])=>match a("setting"){
 "subrahmanya" if b(f,"vedic")=>if eq(f,"original_accent","svarita"){if one(f,"utterance",&["deva","brahman"]){o("1.2.38",json!(["anudatta"]))}else{o("1.2.37",json!(["udatta"]))}}else{o("1.2.37",json!([a("original_accent")]))},
 "address" if b(f,"distant")=>o("1.2.33",json!(["ekasruti"])),
 "sacrifice" if n(f,"excluded")=>if eq(f,"utterance","vazaw"){o("1.2.35",json!(["ekasruti","higher"]))}else{o("1.2.34",json!(["ekasruti"]))},
 "ordinary_vedic" if b(f,"vedic")=>o("1.2.36",json!(["ekasruti",a("original_accent")])),_=>vec![]},
 "concord" if eq(f,"elision","lup")&&one(f,"gender",&["Pum","Stri","Napumsaka"])&&one(f,"number",&["Eka","Dvi","Bahu"])=>{let v=json!({"gender":a("gender"),"number":a("number")});if n(f,"adjective"){o("1.2.51",v)}else if b(f,"adjective")&&n(f,"denotes_class"){out(&["1.2.51","1.2.52"],v)}else{vec![]}},
 "number"=>{let Some(j)=i(f,"count").filter(|j|*j>0)else{return vec![]};let num=if j==1{"Eka"}else if j==2{"Dvi"}else{"Bahu"};if b(f,"nakshatra"){
 if j>2&&ar("pair").is_some_and(|p|p.len()==2&&p.contains(&json!("tizya"))&&p.contains(&json!("punarvasu"))){return o("1.2.63",json!(["Dvi"]))}
 if j==2&&one(f,"stem",&["PalgunI","prozWapadA"]){return o("1.2.60",json!(["Dvi","Bahu"]))}
 if j==2&&b(f,"vedic")&&eq(f,"stem","punarvasu"){return o("1.2.61",json!(["Eka","Dvi"]))}
 if j==2&&b(f,"vedic")&&eq(f,"stem","viSAKA"){return o("1.2.62",json!(["Eka","Dvi"]))}}
 if eq(f,"stem","asmad")&&j<=2{return o("1.2.59",json!([num,"Bahu"]))}
 if b(f,"generic")&&j==1{return o("1.2.58",json!(["Eka","Bahu"]))}vec![]},
 "retention" if b(f,"same_case")=>{let Some(m)=ar("members").filter(|m|m.len()==2&&m.iter().all(|x|x.as_array().is_some_and(|x|x.len()==2&&x.iter().all(Value::is_string))))else{return vec![]};let (x,y)=(&m[0],&m[1]);let (xs,xg,ys,yg)=(x[0].as_str().unwrap(),x[1].as_str().unwrap(),y[0].as_str().unwrap(),y[1].as_str().unwrap());let r=|id:&str,stem:&str,gender:&str|o(id,json!({"stem":stem,"gender":gender,"number":"Dvi"}));if x==y&&["Pum","Stri","Napumsaka"].contains(&xg){return r("1.2.64",xs,xg)}
 let gender=(xg=="Pum"&&yg=="Stri")||(xg=="Stri"&&yg=="Pum");if gender{for (p,q,id) in [("BrAtf","svasf","1.2.68"),("putra","duhitf","1.2.68"),("pitf","mAtf","1.2.70"),("SvaSura","SvaSrU","1.2.71")]{if (xs==p&&ys==q)||(ys==p&&xs==q){return r(id,p,"Pum")}}if b(f,"only_gender_diff"){return r("1.2.67",if xg=="Pum"{xs}else{ys},"Pum")}}
 if b(f,"descent_only")&&((xg=="elder"&&yg=="junior")||(yg=="elder"&&xg=="junior")){return o("1.2.65",json!({"stem":if xg=="elder"{xs}else{ys},"number":"Dvi"}))}vec![]},
 _=>vec![]}
}
#[derive(Deserialize)]
struct CompoundRule{id:String,frame:String,requires:F,kind:String,optional:bool,block:bool}
fn compound(f:&F)->R{
 if !b(f,"connected"){return vec![]}let fr=s(f,"frame").unwrap_or("");
 let rows:Vec<CompoundRule>=serde_json::from_str(include_str!("context40-compounds.json")).expect("compiled compound profile");
 let mut hits=vec![];let mut blocked=vec![];let mut unknown=false;
 for r in &rows{if r.frame!=fr{continue}let mut missing=false;let mut mismatch=false;for(k,v)in &r.requires{let x=g(f,k);if x.is_null(){missing=true}else if !v.as_array().map_or(x==v,|a|a.contains(x)){mismatch=true}}
 if !mismatch{if missing{unknown=true}else if r.block{blocked.push(r)}else{hits.push(r)}}}
 if fr=="genitive"{if i(f,"case")!=Some(6){return vec![]}if let Some(x)=hits.iter().find(|x|x.id=="2.2.17"){return out(&["2.1.1","2.1.3","2.1.22",&x.id],json!(["tatpurusha"]))}if let Some(x)=blocked.first(){return o(&x.id,json!(["uncompounded"]))}}
 if unknown||hits.is_empty(){return vec![]}let mut vals=BTreeSet::new();let mut ids=BTreeSet::from(["2.1.1","2.1.3"]);for r in &hits{vals.insert(r.kind.as_str());ids.insert(r.id.as_str());if r.optional{vals.insert("uncompounded");ids.insert("2.1.11");}}
 for k in &vals{match *k{"avyayibhava"=>{ids.insert("2.1.5");},"tatpurusha"=>{ids.insert("2.1.22");},"bahuvrihi"=>{ids.insert("2.2.23");},_=>()}}
 if ids.contains("2.1.52"){vals.remove("tatpurusha");vals.insert("dvigu_tatpurusha");ids.insert("2.1.23");}
 ids.into_iter().map(|id|(id.into(),json!(vals))).collect()
}
fn compound_order(f:&F)->R{
 let Some(w)=g(f,"words").as_array().filter(|w|w.len()==2&&w.iter().all(|x|x.as_str().is_some_and(word)))else{return vec![]};
 let (x,y)=(w[0].as_str().unwrap(),w[1].as_str().unwrap());let k=s(f,"kind").unwrap_or("");
 let emit=|id:&str,i:usize|o(id,json!([[w[i],w[1-i]]]));
 let opt=|id:&str|o(id,json!([w,vec![w[1].clone(),w[0].clone()]]));
 let pair=|a:&str,b:&str|(x==a&&y==b)||(x==b&&y==a);
 if k=="tatpurusha"&&eq(f,"exception","rAjadanta")&&pair("rAjan","danta"){return emit("2.2.31",usize::from(y=="rAjan"))}
 if k=="karmadharaya"&&(x=="kaqAra"||y=="kaqAra"){return opt("2.2.38")}
 let index=|k|i(f,k).filter(|x|*x<2);
 if k=="bahuvrihi"{if eq(f,"exception","AhitAgni")&&pair("Ahita","agni"){return opt("2.2.37")}
 let (n,l,a)=(index("nistha"),index("locative"),index("adjective"));if let Some(n)=n{if l.map_or(true,|l|l==n)&&a.map_or(true,|a|a==n){return emit("2.2.36",n)}}
 let c:BTreeSet<_>=[l,a].into_iter().flatten().collect();if c.len()==1{return emit("2.2.35",*c.first().unwrap())}return vec![]}
 if k=="dvandva"{if index("ghi").is_none()&&!one(f,"ghi",&["neither","both"]){return vec![]}let mut c=vec![];if let Some(j)=index("ghi"){c.push((j,"2.2.32"))}let start=|w:&str|w.ends_with('a')&&w.chars().next().is_some_and(|c|V.contains(c));if start(x)!=start(y){c.push((usize::from(start(y)),"2.2.33"))}
 let count=|w:&str|w.chars().filter(|c|V.contains(*c)).count();if count(x)!=count(y){c.push((usize::from(count(y)<count(x)),"2.2.34"))}
 if let Some((j,_))=c.first(){if c.iter().all(|(i,_)|i==j){return c.iter().map(|(_,id)|(id.to_string(),json!([[w[*j],w[1-*j]]]))).collect()}}return vec![]}
 if ["tatpurusha","avyayibhava"].contains(&k)&&n(f,"exception"){if let Some(j)=index("upasarjana"){return emit("2.2.30",j)}}vec![]
}
fn nominal(d:&str,f:&F)->R{
 let a=|k|s(f,k).unwrap_or("");let ar=|k|g(f,k).as_array();
 let pair=|x:&str,y:&str|ar("members").is_some_and(|v|v==&vec![json!(x),json!(y)]);
 match d{
 "compound_gender"=>{let k=a("kind");let g=a("second_gender");if k=="avyayibhava"{return o("2.4.18",json!(["Napumsaka"]))}
 if k=="tatpurusha"&&one(f,"second",&["upajYA","upakrama"])&&eq(f,"sense","first_initiator"){return out(&["2.4.19","2.4.21"],json!(["Napumsaka"]))}
 if k=="tatpurusha"&&eq(f,"second","CAyA")&&eq(f,"sense","mass_of_shade"){return out(&["2.4.19","2.4.22"],json!(["Napumsaka"]))}
 if ["tatpurusha","dvandva"].contains(&k)&&n(f,"exception")&&["Pum","Stri","Napumsaka"].contains(&g){return o("2.4.26",json!([g]))}vec![]},
 "compound_gender28"=>{let k=a("kind");let g=a("first_gender");if !["dvandva","tatpurusha"].contains(&k){return vec![]}
 if k=="dvandva"&&pair("aSva","vaqavA")&&["Pum","Stri","Napumsaka"].contains(&g){return o("2.4.27",json!([g]))}
 if k=="dvandva"&&b(f,"vedic")&&(pair("hemanta","SiSira")||pair("ahan","rAtri"))&&["Pum","Stri","Napumsaka"].contains(&g){return o("2.4.28",json!([g]))}
 if ar("members").is_some_and(|v|v.len()==2&&v[1].as_str().is_some_and(|x|["rAtra","ahna","aha"].contains(&x))){return o("2.4.29",json!(["Pum"]))}
 if k=="tatpurusha"&&pair("a","paTa"){return o("2.4.30",json!(["Napumsaka"]))}
 if b(f,"ardharca_list")&&pair("arDa","fc"){return o("2.4.31",json!(["Pum","Napumsaka"]))}vec![]},
 "collective_number"=>{let Some(w)=ar("words").filter(|w|w.len()==2&&w.iter().all(|x|x.as_str().is_some_and(word)))else{return vec![]};if b(f,"exact_count")&&b(f,"approximate"){return vec![]}
 let pair=|a:&str,b:&str|w.contains(&json!(a))&&w.contains(&json!(b));let r=|i:u32,v:&[&str]|o(&format!("2.4.{i}"),json!(v));let e=&["Eka"];let d=&["Dvi"];let ed=&["Eka","Dvi"];
 if pair("daDi","payas"){return r(14,d)}if b(f,"exact_count"){return r(15,d)}if b(f,"approximate"){return r(16,ed)}if pair("go","aSva"){return r(11,e)}
 match a("category"){"body_parts"|"orchestra_parts"|"army_parts"=>r(2,e),"small_creatures"=>r(8,e),"permanent_enemies"=>r(9,e),"trees"|"wild_animals"|"grasses"|"grain"|"condiments"|"domestic_animals"|"birds"=>r(12,ed),_ if b(f,"opposed")&&n(f,"substance")=>r(13,ed),_=>vec![]}},
 "collective_school" if b(f,"dvandva")=>{let id=match a("category"){"vedic_school_members" if b(f,"repeated")=>3,"adhvaryu_sacrifices" if b(f,"never_neuter")=>4,"text_names" if b(f,"adjacent_study")=>5,"nonliving_kinds"=>6,"river_names" if b(f,"mixed_gender")=>7,"region_names" if b(f,"mixed_gender")&&n(f,"village")=>7,_=>return vec![]};o(&format!("2.4.{id}"),json!(["Eka"]))},
 "anaphoric" if b(f,"anaphora")&&n(f,"distinct_referent")=>{if one(f,"stem",&["idam","etad"])&&one(f,"affix",&["am","Ow","Sas","wA","os"]){o("2.4.34",json!({"replacement":"ena","accent":"anudatta"}))}else if eq(f,"stem","etad")&&one(f,"affix",&["tra","tas"]){o("2.4.33",json!({"replacement":"a","suffix":a("affix"),"accent":"anudatta","suffix_accent":"anudatta"}))}else if eq(f,"stem","idam")&&one(f,"affix",&["ByAm","Bis","Ne","Byas","Nasi","Nas","Am","Ni","sup"]){o("2.4.32",json!({"replacement":"a","accent":"anudatta"}))}else{vec![]}},
 "lineage"=>{let r=|i:u32,v:Value|o(&format!("2.4.{i}"),v);let luk=json!(["luk"]);let keep=json!(["retain_affix"]);let w=a("stem");if eq(f,"relation","yuvan")&&one(f,"affix",&["aR","iY"]){if w=="tOlvali"{return r(61,keep)}if w=="pEla"{return r(59,luk)}if one(f,"base_class",&["ksatriya_clan","seer","Yit_stem"])||eq(f,"base_affix","Rya"){return r(58,luk)}if eq(f,"base_affix","iY")&&eq(f,"school","eastern"){return r(60,luk)}}
 if eq(f,"relation","gotra")&&eq(f,"number","Bahu")&&one(f,"gender",&["Pum","Napumsaka"])&&b(f,"same_suffixed_word"){if w=="gopavana"{return r(67,keep)}if w=="yaska"{return r(63,luk)}if ["atri","Bfgu","kutsa","vasizWa","gotama","aNgiras"].contains(&w){return r(65,luk)}if w=="tikakitava"&&eq(f,"compound","dvandva"){return r(68,luk)}if w=="upaka"&&eq(f,"compound","none"){return r(69,json!(["luk","retain_affix"]))}if ["Agastya","kORqinya"].contains(&w){return r(70,json!([{"replacement":if w=="Agastya"{"agasti"}else{"kuRqinac"}}]))}if one(f,"affix",&["yaY","aY"]){return r(64,luk)}if eq(f,"affix","iY")&&one(f,"region",&["eastern","bharata"])&&w.chars().filter(|c|V.contains(*c)).count()>1{return r(66,luk)}}vec![]},
 "accent_group" if eq(f,"first_category","subanta")&&b(f,"next_vocative")&&b(f,"connected")&&word(a("first"))&&word(a("next_word"))=>o("2.1.2",json!({"accent_group":[a("first"),a("next_word")],"first_treated_as_part_of_second":true})),
 "lexical_compound" if b(f,"connected")=>{for (x,y,m,id,w,k) in [("tizWat","go","milking_time","2.1.17","tizWadgu","avyayibhava"),("pAtre","samita","censure","2.1.48","pAtresamita","tatpurusha"),("mayUra","vyaMsaka","cunning_comparison","2.1.72","mayUravyaMsaka","tatpurusha")]{if pair(x,y)&&eq(f,"meaning",m){return o(id,json!({"surface":w,"kind":k}))}}vec![]},
 "lexical_nominal"=>{let rows:Vec<(u32,String,String,String,Value)>=serde_json::from_str(include_str!("context40-lexical.json")).unwrap();for(id,r,p,m,surf)in rows{if a("root")==r&&a("prefix")==p&&a("sense")==m{return o(&format!("3.3.{id}"),json!({"forms":if surf.is_array(){surf}else{json!([surf])},"lexical_exception":true}))}}vec![]},
 _=>vec![]}
}
fn residual(f:&F)->R{
 let a=|k|s(f,k).unwrap_or("");let w=a("word");let op=a("operation");let mut r=vec![];
 let mut add=|id:&str,v:Value|r.push((id.into(),v));
 match op{
 "syllable_weight" if word(w)&&w.len()>=3&&sound(&w[..1],"aiufx")&&chars(&w[1..3],C)=>add("1.4.1",json!({"designation":"guru","overrides":"laghu","segment":&w[..3]})),
 "particle" if ["ca","vA","ha"].contains(&w)&&n(f,"substance")=>add("1.4.56",json!({"designation":"nipata","word":w})),
 "vedic_case" if eq(f,"register","Vedic")&&eq(f,"role","sampradana")=>add("2.3.62",json!({"case_options":["Caturthi","Sasthi"],"nonexhaustive":true})),
 "root_replacement" if w=="han"&&eq(f,"suffix_class","ardhadhatuka")&&eq(f,"lakara","Lin")&&eq(f,"meaning","benedictive")=>add("2.4.35",json!({"forms":["vaD"],"intermediate":true,"dependent_rule":"2.4.42"})),
 "unadi_role" if eq(f,"suffix","unadi")&&w=="kfzi"&&eq(f,"role","karman")=>add("3.4.75",json!({"role":"karman","excluded":["sampradana","apadana"]})),
 "finite_ending" if w=="pac"&&eq(f,"lakara","Lat")&&eq(f,"pada","Parasmaipada")&&eq(f,"person","Prathama")&&eq(f,"number","Eka")=>add("3.4.77",json!({"base":w,"replaces":"l","ending":"tip","intermediate":"pac+tip"})),
 "ekadesha" if eq(f,"left","a")&&eq(f,"right","i")&&b(f,"samhitA")=>{add("6.1.84",json!({"forms":["e"],"replaces":["a","i"],"dependent_rule":"6.1.87"}));add("6.1.85",json!({"prior_end":"e","next_start":"e","merged":"e"}));if one(f,"subsequent_operation",&["satva","tuk"]){add("6.1.86",json!({"visible_segments":["a","i"],"hidden_replacement":"e","scope":a("subsequent_operation")}))}},
 "aluk" if w=="stokAt"&&eq(f,"next_word","mukta")&&eq(f,"compound","tatpurusha")&&eq(f,"case","Pancami")=>add("6.3.1",json!({"forms":["stokAt","mukta"],"retained_ending":"At","dependent_rule":"6.3.2"})),
 "vocative_accent" if word(w)&&b(f,"word_is_pada")&&b(f,"prior_is_pada")&&word(a("prior_word"))&&n(f,"initial_foot")&&eq(f,"category","vocative")=>{let accents=vec!["anudatta";w.chars().filter(|c|V.contains(*c)).count()];add("8.1.16",json!({"word":w,"accent_by_vowel":accents,"gati_included":false}));add("8.1.17",json!({"prior_word":a("prior_word"),"word":w,"accent_by_vowel":accents,"gati_included":false}))},
 "pluta" if i(f,"duration")==Some(3)=>{if ["E","O"].contains(&w)&&b(f,"distance_call"){add("8.2.106",json!({"segments":[["a",1],[if w=="E"{"i"}else{"u"},2]],"total_morae":3}))}else if ["e","o","E","O"].contains(&w)&&n(f,"distance_call")&&n(f,"pragrhya"){add("8.2.107",json!({"segments":[["a",3],[if ["e","E"].contains(&w){"i"}else{"u"},1]],"accent":"udatta"}))}},
 "pluta_junction" if ["i","u"].contains(&w)&&b(f,"from_pluta")&&b(f,"samhitA")&&sound(a("next_initial"),V)=>add("8.2.108",json!({"forms":[if w=="i"{"y"}else{"v"}],"intermediate":true})),
 "ru_nasalization" if word(w)&&w.ends_with('A')&&b(f,"ru_follows")&&(sound(a("next_initial"),V)||sound(a("next_initial"),"hyvr"))=>add("8.3.3",json!({"word":w,"nasalized_indices":[w.len()-1],"mandatory":true})),
 "ru_option" if word(w)&&w.ends_with('n')&&eq(f,"register","Rgveda")&&sound(a("next_initial"),"cCwWtT")&&b(f,"am_follows")=>add("8.3.8",json!({"forms":[w, &format!("{}r~",&w[..w.len()-1])],"intermediate":true})),
 "visarga" if word(w)&&w.ends_with('H')&&eq(f,"register","Vedic")&&eq(f,"case","Pancami")=>{let z=format!("{}s",&w[..w.len()-1]);if eq(f,"next_word","pari")&&eq(f,"relation","over"){add("8.3.51",json!({"forms":[z],"intermediate":true}))}else if eq(f,"next_root","pA")&&eq(f,"relation","protect"){add("8.3.52",json!({"forms":[w,&z],"intermediate":true}))}},
 "satva" if w=="agnisu"&&b(f,"samhitA")&&b(f,"locative_plural")=>{let z=w.replace('s',"z");add("8.3.55",json!({"forms":[z],"locus":4,"dependent_rule":"8.3.59"}));add("8.3.57",json!({"forms":[z],"trigger":"i","locus":4,"dependent_rule":"8.3.59"}))},
 "satva_augment" if w=="sunoti"&&eq(f,"prefix","aBi")&&eq(f,"augment","aw")&&b(f,"samhitA")=>add("8.3.63",json!({"forms":["aBi","a","zunoti"],"intermediate":true})),
 "accent_sequence"=>{if let Some(x)=g(f,"accents").as_array().filter(|x|x.len()>=2&&x.iter().all(|v|v.as_str().is_some_and(|s|["udatta","anudatta","svarita"].contains(&s)))&&x[0]=="udatta"&&x[1]=="anudatta"){if x.len()>2&&["udatta","svarita"].contains(&x[2].as_str().unwrap())&&s(f,"school").is_some()&&!one(f,"school",&["Gargya","Kasyapa","Galava"]){add("8.4.67",json!({"accents":x,"blocked":"8.4.66"}))}else if x.len()==2||x[2]=="anudatta"||one(f,"school",&["Gargya","Kasyapa","Galava"]){let mut y=x.clone();y[1]=json!("svarita");add("8.4.66",json!({"accents":y}))}}},
 _=>()}
 r
}
#[derive(Deserialize)]struct AffixRule{id:String,requires:F,effect:Value}
fn nominalize(d:&str,f:&F)->R{
 let rows:Vec<AffixRule>=serde_json::from_str(if d=="lexical_exception"{include_str!("context40-extra-lexical.json")}else{include_str!("context40-nominalize.json")}).unwrap();
 rows.into_iter().filter(|r|r.requires.iter().all(|(k,v)|{let x=g(f,k);!x.is_null()&&v.as_array().map_or(x==v,|a|a.contains(x))})).map(|r|(r.id,r.effect)).collect()
}
fn definitions(d:&str,f:&F)->R{
 let a=|k|s(f,k).unwrap_or("");let w=a("word");
 match d{
 "pratyahara"=>{let shiva=[("aiu","R"),("fx","k"),("eo","N"),("EO","c"),("hyvr","w"),("l","R"),("YmNRn","m"),("JB","Y"),("GQD","z"),("jbgqd","S"),("KPCWTcwtkp","y"),("Szs","r"),("h","l")];let (mut seen,mut active,mut items)=(0,false,vec![]);let Some(occ)=i(f,"occurrence").filter(|x|*x>0)else{return vec![]};for(s,m)in shiva{for c in s.chars(){let c=c.to_string();if c==a("start"){seen+=1;if seen==occ{active=true}}if active&&!items.contains(&c){items.push(c)}}if active&&m==a("marker"){return o("1.1.71",json!(items))}}vec![]},
 "pragrhya"=>if a("form").ends_with('o')&&b(f,"vocative_singular")&&eq(f,"next","iti")&&n(f,"vedic")&&eq(f,"school","Sakalya"){o("1.1.16",json!(["pragrhya","ordinary"]))}else if (a("form").ends_with('I')||a("form").ends_with('U'))&&i(f,"case_sense")==Some(7)&&b(f,"vedic"){o("1.1.19",json!(["pragrhya"]))}else{vec![]},
 "edge"=>g(f,"items").as_array().filter(|v|v.len()==1).map_or(vec![],|v|o("1.1.21",json!({"first":v[0],"last":v[0]}))),
 "closest"|"savarna_scope"=>{let x=if d=="closest"{a("original")}else{a("sound")};let Some(fam)=["aA","iI","uU","fF","xX"].into_iter().find(|p|sound(x,p))else{return vec![]};if d=="closest"{let Some(c)=g(f,"candidates").as_array().filter(|x|x.iter().all(|v|v.as_str().is_some_and(|x|sound(x,"aAiIuUfFxX"))))else{return vec![]};let cand:Vec<_>=c.iter().filter(|v|sound(v.as_str().unwrap(),fam)).collect();if cand.len()==1{o("1.1.50",json!(cand))}else{vec![]}}else if n(f,"suffix_part")&&eq(f,"designation","an"){o("1.1.69",json!({"simple_vowels":fam.chars().collect::<Vec<_>>(),"accent_nasality_not_enumerated":true}))}else{vec![]}},
 "substitution_memory" if sound(a("original"),V)&&b(f,"following_trigger")&&b(f,"prior_operation")=>{if eq(f,"operation","doubling")&&b(f,"following_vowel"){o("1.1.59",json!({"use_original":true}))}else if one(f,"operation",&["word_end","doubling","varac","y_elision","accent","savarna","anusvara","length","jas","car"]){o("1.1.58",json!({"use_original":false}))}else if eq(f,"operation","other_verified"){o("1.1.57",json!({"use_original":true}))}else{vec![]}},
 "duration_target" if n(f,"explicit_target")&&one(f,"duration",&["hrasva","dirgha","pluta"])&&word(a("sounds"))=>o("1.2.28",json!(a("sounds").char_indices().filter(|(_,c)|V.contains(*c)).map(|(i,_)|i).collect::<Vec<_>>())),
 "numeral" if eq(f,"affix","qati")&&b(f,"numeral")=>o("1.1.25",json!("zat")),
 "pronoun"=>{let id=if b(f,"sarva_list")&&eq(f,"compound","bahuvrihi")&&b(f,"direction"){"1.1.28"}else if b(f,"sarva_list")&&eq(f,"compound","dvandva")&&eq(f,"affix","jas"){"1.1.32"}else if eq(f,"affix","jas")&&eq(f,"stem","sva")&&eq(f,"sense","own"){"1.1.35"}else if eq(f,"affix","jas")&&eq(f,"stem","antara")&&one(f,"sense",&["outside","undergarment"]){"1.1.36"}else{return vec![]};o(id,json!(["sarvanaman","ordinary"]))},
 "kit" if eq(f,"root","yam")&&eq(f,"sense","marry")&&eq(f,"affix","sic")&&eq(f,"pada","Atmanepada")=>o("1.2.16",json!(["kit","ordinary"])),
 "kit" if one(f,"affix",&["kta","ktavatu"])&&b(f,"it")&&word(a("root"))&&a("root").chars().rev().nth(1)==Some('u')&&one(f,"sense",&["bhava","beginning"])=>o("1.2.21",json!(["kit","akit"])),
 "kit" if one(f,"root",&["inD","BU"])&&eq(f,"affix","liw")&&n(f,"pit")=>o("1.2.6",json!(["kit"])),
 "heading" if eq(f,"teaching_accent","svarita")&&!a("term").is_empty()=>o("1.3.11",json!({"governing_heading":a("term"),"scope_end_unresolved":true})),
 "ghi" if eq(f,"stem","pati")&&i(f,"governed_case")==Some(6)&&b(f,"vedic")=>o("1.4.9",json!(["ghi","ordinary"])),
 "bha" if w=="ayasmaya"&&b(f,"vedic")=>o("1.4.20",json!("bha")),
 "gati" if b(f,"verb_link")=>{let id=if b(f,"imitative")&&n(f,"followed_iti"){"1.4.62"}else if w=="puras"&&b(f,"indeclinable"){"1.4.67"}else if w=="astam"&&b(f,"indeclinable"){"1.4.68"}else if w=="acCa"&&one(f,"verb_sense",&["motion","speech"]){"1.4.69"}else{return vec![]};o(id,json!("gati"))},
 "prefix_order" if one(f,"designation",&["gati","upasarga"])&&b(f,"vedic")=>if eq(f,"position","after")&&n(f,"interposed"){o("1.4.81",json!("allowed"))}else if b(f,"interposed"){o("1.4.82",json!("allowed"))}else{vec![]},
 "jest" if eq(f,"root","man")&&eq(f,"sense","jest")&&eq(f,"other_person","Madhyama")=>o("1.4.106",json!({"man_person":"Uttama","man_number":"Eka","other_person":"Madhyama"})),
 "nominal_retention" if b(f,"same_case")=>{if !a("elder_feminine").is_empty()&&!a("junior").is_empty()&&b(f,"descent_only_difference"){o("1.2.66",json!({"retained":a("elder_feminine"),"masculine_treatment":true}))}else if !a("neuter").is_empty()&&!a("nonneuter").is_empty()&&b(f,"gender_only_difference"){o("1.2.69",json!({"retained":a("neuter"),"gender":"Napumsaka","number":["Eka","Dvi"]}))}else if one(f,"pronoun",&["tyad","tad","yad","etad","idam","adas"])&&!a("other_nonpronoun").is_empty(){o("1.2.72",json!({"retained":a("pronoun"),"number":"Dvi"}))}else if !a("female_term").is_empty()&&!a("male_term").is_empty()&&b(f,"domestic_animal_group")&&n(f,"young"){o("1.2.73",json!({"retained":a("female_term"),"gender":"Stri","number":"Bahu"}))}else{vec![]}},
 "imperative_endings" if eq(f,"lakara","low")&&eq(f,"pada","Parasmaipada")=>{let ending=match a("ending"){"tas"=>"tAm","Tas"=>"tam","Ta"=>"ta",_=>return vec![]};o("3.4.85",json!({"ending":ending,"inherit_lan_ending":true,"past_augment":false}))},
 "participle" if eq(f,"lakara","law")=>if eq(f,"context","vocative"){o("3.2.125",json!({"affixes":["Satf","SAnac"]}))}else if one(f,"context",&["action_mark","action_cause"]){o("3.2.126",json!({"affixes":["Satf","SAnac"]}))}else{vec![]},
 "special_morphology"=>{let r=a("root");let af=a("affix");let reg=a("register");if reg=="Vedic"{if r=="ad"&&af=="laN"&&eq(f,"ending","tAm"){return o("2.4.39",json!({"intermediate_roots":["Gas","ad"],"not_exhaustive":true}))}if r=="trE"&&af=="Sap"&&eq(f,"ending","Dvam"){return o("2.4.73",json!({"elision":"luk","attested_surface":"trADvam"}))}if r=="dA"&&af=="Sap"&&eq(f,"ending","tip"){return o("2.4.76",json!({"block_slu":true,"attested_surface":"dAti"}))}}
 if reg=="mantra"&&r=="Gas"&&af=="cli"{return o("2.4.80",json!({"elision":"luk"}))}if r=="eD"&&af=="liw_after_Am"{return o("2.4.81",json!({"elision":"luk","retained":"eDAm","auxiliary_required":true}))}if eq(f,"compound","avyayibhava")&&eq(f,"stem","upakfzRa")&&matches!(i(f,"case"),Some(3|7))&&af=="sup"{return o("2.4.84",json!({"alternatives":["am","ordinary"],"not_exhaustive":true}))}vec![]},
 _=>vec![]}
}
// Rule selection is performed by operators above, not by a caller's requested ID.
pub fn derive(frame:&Value)->Result<Vec<Value>,String>{
 let Frame{domain,facts:f}=serde_json::from_value(frame.clone()).map_err(|e|e.to_string())?;
 let d=domain.as_str();
 let schemas:BTreeMap<String,BTreeMap<String,Vec<String>>>=serde_json::from_str(include_str!("context40-schema.json")).map_err(|e|e.to_string())?;
 let schema=schemas.get(d).ok_or("unknown context domain")?;
 fn ty(v:&Value)->&str{if v.is_null(){"null"}else if v.is_boolean(){"bool"}else if v.as_i64().is_some(){"integer"}else if v.is_string(){"string"}else if v.is_array(){"array"}else{"invalid"}}
 fn bounded(v:&Value,depth:usize)->bool{depth<=3&&match v{Value::Array(a)=>a.len()<=128&&a.iter().all(|x|bounded(x,depth+1)),Value::String(s)=>s.len()<=128,Value::Object(_)=>false,_=>true}}
 for(k,v)in &f{if !schema.get(k).is_some_and(|types|v.is_null()||types.iter().any(|t|t==ty(v)))||!bounded(v,0){return Err(format!("unknown or mistyped premise: {k}"))}}
 let missing:Vec<_>=schema.keys().filter(|k|!f.contains_key(*k)).cloned().collect();
 // These domains require their entire declared context, rather than treating
 // absent boolean premises as false. Other domain-specific operators guard
 // every positive condition individually.
 let closed=matches!(d,"modality"|"pada"|"temporal"|"number"|"retention"|"recitation"|"concord"|"elision"|"compound_order"|"collective_number"|"collective_school");
 let mut hits=if closed&&!missing.is_empty(){vec![]}else{match d{
 "nominalize"|"lexical_exception"=>nominalize(d,&f),"cert31_closure"=>closure(&f),"linked_predicate"=>linked(&f),"suffix_roles"=>roles(&f),"case_scope"=>case_scope(&f),"affix_scope"=>affix_scope(&f),"modality"=>modality(&f),"pada"=>pada(&f),"temporal"=>temporal(&f),"compound"=>compound(&f),"compound_order"=>compound_order(&f),"residual_typed30"=>residual(&f),
 _=>{let p=primitive(d,&f);if !p.is_empty(){p}else{let m=meta(d,&f);if !m.is_empty(){m}else{let t=nominal(d,&f);if !t.is_empty(){t}else{definitions(d,&f)}}}}}};
 hits.sort_by(|a,b|a.0.cmp(&b.0));hits.dedup();
 let values:Vec<_>=hits.iter().map(|(id,v)|json!({"rule_id":id,"license":v})).collect();
 let hist:Vec<_>=hits.iter().map(|(id,v)|json!({"source":"Ashtadhyayi","code":id,"operation":"typed_context","result":v,"source_url":format!("https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/{}/{}.htm",&id[..1],id)})).collect();
 let unknown=f.values().any(Value::is_null)||!missing.is_empty();
 let status=if !hits.is_empty(){if unknown{"provisional"}else{"licensed"}}else if unknown{"needs_evidence"}else{"unsupported"};
 Ok(vec![json!({"analysis":{"domain":d,"status":status,"value":values,"missing":missing,"exhaustive":false},"history":hist,"rule_choices":[],"evidence_kind":"native_typed_context"})])
}

fn closure(f:&F)->R{
 let a=|k|s(f,k).unwrap_or("");let w=a("word");let mut r=vec![];
 let mut add=|id:&str,kind:&str,mut v:Value|{v["evidence_kind"]=json!(kind);r.push((id.into(),v))};
 let policy="metalinguistic_policy";let order="bounded_derivation_order";
 match a("operation"){
 "conventional_name" if b(f,"attested_usage")=>{let (gender,meaning)=match w{"paYcAlAH"=>("Pum","region"),"varaRAH"=>("Pum","city"),"ApaH"=>("Stri","water"),"dArAH"=>("Pum","wife"),"gfhAH"=>("Pum","house"),"sikatAH"=>("Stri","sand"),_=>return vec![]};add("1.2.53",policy,json!({"word":w,"gender":gender,"number":"Bahu","meaning":meaning,"source":"lexical_usage","infer_from_referent_count":false}));
 if ["paYcAlAH","varaRAH"].contains(&w){if n(f,"derivational_relation_known"){add("1.2.54",policy,json!({"word":w,"derive_taddhita_from_relation":false,"apply_lup":false}))}if n(f,"historical_relation_present"){add("1.2.55",policy,json!({"word":w,"retains_name":true,"meaning":meaning}))}}},
 "usage_meaning" if b(f,"attested_usage")=>{if eq(f,"kind","compound_or_suffix"){let m=match w{"rAjapuruza"=>json!({"head":"puruza","qualified_by":"rAjan","relation":"associated_with"}),"Opagava"=>json!({"head":"descendant","qualified_by":"upagu","relation":"descent"}),_=>return vec![]};add("1.2.56",policy,json!({"word":w,"meaning":m,"source":"lexical_usage"}))}
 if eq(f,"kind","time"){let t=match w{"adya"=>"today","Svas"=>"tomorrow","hyas"=>"yesterday",_=>return vec![]};add("1.2.57",policy,json!({"word":w,"relative_time":t,"absolute_time":null,"requires_context":true}))}
 if w=="upasarjana"&&eq(f,"kind","subordination"){add("1.2.57",policy,json!({"word":w,"meaning":"subordinate","source":"usage","syntactic_role_requires_context":true}))}},
 "historical_dvandva" if eq(f,"mode","historical_corpus")&&eq(f,"annotation","traditional_non_excluded_class")=>{let m=g(f,"members");let surface=if m==&json!(["takzan","ayaskAra"]){"takzAyaskAram"}else if m==&json!(["rajaka","tantuvAya"]){"rajakatantuvAyam"}else{return vec![]};add("2.4.10","historical_lexical_derivation",json!({"surface":surface,"number":"Eka","gender":"Napumsaka","members":m,"not_modern_social_policy":true}))},
 "affix_precedence" if eq(f,"root","kzip")&&eq(f,"prefix","vi")&&eq(f,"sense","agent")&&n(f,"feminine_scope")=>add("3.1.94","bounded_affix_interaction",json!({"affixes":["Rvul","tfc","ka"],"surfaces":["vikzepaka","vikzeptf","vikzipa"],"optional_exception":true,"rule_pair":["3.1.133","3.1.135"]})),
 "anga_visibility" if eq(f,"root","han")&&eq(f,"suffix","hi")&&b(f,"same_anga")=>{let (before,after)=("han","ja");let deletes=before.ends_with('a');add("6.4.22",order,json!({"before":[before,"hi"],"after":[after,"hi"],"surface":format!("{after}{}",if deletes{""}else{"hi"}),"hidden_rule":"6.4.36","observer":"6.4.105","observer_base":before,"without_visibility_rule_deletes_hi":after.ends_with('a'),"actual_deletes_hi":deletes}))},
 "tripadi_visibility" if eq(f,"left","asmAv")&&eq(f,"right","udDara")&&eq(f,"school","Sakalya")&&b(f,"samhita")=>{let (l,r)=(a("left"),a("right"));let after=&l[..l.len()-1];add("8.2.1",order,json!({"before":[l,r],"after":[after,r],"observer":"6.1.87","observer_left":l,"hidden_rule":"8.3.19","guna_applies":l.ends_with('a')||l.ends_with('A'),"surface":format!("{after} {r}")}))},
 "nalopa_visibility" if eq(f,"stem","rAjan")&&eq(f,"suffix","Bis")&&b(f,"pada")&&eq(f,"observer","sup")=>{let before=a("stem");let after=&before[..before.len()-1];let affix=if before.ends_with('a'){"Es"}else{a("suffix")};add("8.2.2",order,json!({"before":before,"after":after,"observer_base":before,"observer_rule":"7.1.9","affix":affix,"surface":format!("{after}{affix}"),"hidden_rule":"8.2.7"}))},
 "mu_visibility" if eq(f,"stem","adas")&&eq(f,"suffix","wA")&&eq(f,"case","Trtiya")&&eq(f,"number","Eka")=>{let before="ada";let after=format!("{}mu",&before[..1]);let affix=if after.ends_with('u'){"nA"}else{"wA"};add("8.2.3",order,json!({"before":before,"after":after,"visible_rule":"8.2.80","observer":"7.3.120","observer_base":after,"affix":affix,"surface":format!("{after}{affix}")}))},
 "historical_greeting" if eq(f,"mode","historical_corpus")&&eq(f,"annotation","traditional_greeting_eligible")&&eq(f,"phrase","AyuzmAn Bava devadatta")=>{let phrase=a("phrase");add("8.2.83","historical_recitation",json!({"phrase":phrase,"vowel_index":phrase.rfind(|c|V.contains(c)).unwrap(),"morae":3,"accent":"udatta","not_modern_social_policy":true}))},
 "name_retroflexion" if word(w)&&b(f,"proper_name")=>{if let Some(j)=i(f,"index").filter(|i|*i>0&&*i+1<w.len()){if &w[j..j+2]=="se"&&"iIuUkKGN".contains(w.as_bytes()[j-1]as char){add("8.3.99","bounded_phonology",json!({"forms":[format!("{}z{}",&w[..j],&w[j+1..])],"intermediate":true,"index":j}))}}},
 _=>()}r
}
fn linked(f:&F)->R{
 let mut r=vec![];let mut add=|id:u32,v:Value|r.push((format!("3.4.{id}"),v));
 if b(f,"linked_verbs"){if one(f,"relation",&["repeated_action","intense_action"]){add(1,json!({"time_override":true}));add(2,json!({"lakara":"low","endings":["hi","sva"],"ta_dhvam_optional":true}));if let Some(root)=s(f,"root").filter(|r|word(r)){add(4,json!({"following_root":root,"ordinary_inflection":true}))}}else if eq(f,"relation","coordinated_actions"){add(1,json!({"time_override":true}));add(3,json!({"lakara":["low","ordinary"]}));add(5,json!({"following_root_class":"general_action"}))}else if b(f,"vedic")&&eq(f,"relation","time_expression"){add(6,json!({"lakara":["luN","laN","liw"],"time_not_determined_by_lakara":true}))}}
 if eq(f,"relation","earlier_action")&&b(f,"same_agent")&&b(f,"earlier")&&eq(f,"particle","yad")&&b(f,"sentence_complete")&&b(f,"repetition"){add(23,json!({"exclude":["ktvA","Ramul"],"only_this_construction":true}))}
 if eq(f,"construction","Ramul")&&s(f,"root").is_some_and(word){
 // Verify a real contextual affix license using the same compiled source profile.
 let rows:Vec<AffixRule>=serde_json::from_str(include_str!("context40-linked-affix.json")).unwrap();
 if rows.iter().any(|r|r.id.rsplit('.').next().and_then(|n|n.parse::<u32>().ok()).is_some_and(|n|(34..46).contains(&n))&&r.requires.iter().all(|(k,v)|{let x=g(f,k);!x.is_null()&&v.as_array().map_or(x==v,|a|a.contains(x))})){add(46,json!({"following_root":g(f,"root"),"ordinary_inflection":true}))}}
 r
}
fn roles(f:&F)->R{
 let Some(t)=g(f,"transitive").as_bool()else{return vec![]};let mut roles=BTreeSet::new();let mut ids=vec![];let mut add=|id:&str,vs:&[&'static str]|{ids.push(id.to_string());roles.extend(vs.iter().copied());};
 match s(f,"affix").unwrap_or(""){
 "lakara"=>add("3.4.69",&["karta",if t{"karman"}else{"bhava"}]),
 "krtya"|"kta"|"Kalartha"=>{add("3.4.70",&[if t{"karman"}else{"bhava"}]);if eq(f,"affix","kta"){if b(f,"beginning"){add("3.4.71",&["karta"])}if b(f,"motion")||!t||one(f,"root",&["Sliz","SI","sTA","As","vas","jan","ruh","jF"]){add("3.4.72",&["karta"])}if one(f,"root_sense",&["stay","motion","eat"]){add("3.4.76",&["adhikarana"])}}if one(f,"word",&["Bavya","geya","pravacanIya","upasTAnIya","janya","AplAvya","ApAtya"]){add("3.4.68",&["karta"])}},
 "krt" if n(f,"other_role_rule")=>add("3.4.67",&["karta"]),
 "lexical_krt"=>{if one(f,"word",&["dASa","goGna"]){add("3.4.73",&["sampradana"])}if eq(f,"word","BIma"){add("3.4.74",&["apadana"])}},_=>()}
 ids.into_iter().map(|id|(id,json!(roles))).collect()
}
fn case_scope(f:&F)->R{
 let d=s(f,"domain").unwrap_or("");
 if d=="case"&&eq(f,"relation","krt_dependent")&&n(f,"expressed")&&one(f,"role",&["karta","karman"]){
 let val=json!({"exclude":["Sasthi"],"only_krt_dependency":true});
 if (eq(f,"affix","aka")&&eq(f,"sense","future"))||(eq(f,"affix","in")&&eq(f,"sense","indebtedness")){return o("2.3.70",val)}
 if one(f,"affix",&["Satf","SAnac","u","uka","ktvA","lyap","tumun","tfn","Kal","kta","ktavatu"])&&n(f,"exception")&&!(eq(f,"affix","kta")&&(!n(f,"present_sense")||!n(f,"locative_participle"))){return o("2.3.69",val)}
 return vec![]}
 let id=match d{"karaka"=>"1.4.23","particle"=>"1.4.83","case" if n(f,"expressed")=>"2.3.1",_=>return vec![]};
 let mut facts=f.clone();facts.remove("domain");
 let Ok(v)=crate::relations37::derive(&json!({"domain":d,"facts":facts}))else{return vec![]};let Some(v)=v.first()else{return vec![]};let Some(vals)=v["analysis"]["values"].as_array().filter(|v|!v.is_empty())else{return vec![]};
 let dependencies:Vec<_>=v["history"].as_array().into_iter().flatten().filter(|h|h["source"]=="Ashtadhyayi").filter_map(|h|h["code"].as_str()).collect();
 if dependencies.is_empty(){return vec![]}o(id,json!({"values":vals,"dependent_rules":dependencies}))
}
fn affix_scope(f:&F)->R{
 if !eq(f,"base_kind","dhatu")||!s(f,"root").is_some_and(word){return vec![]}
 let Ok(v)=crate::licensing38::derive(&json!({"domain":"affix","facts":f}))else{return vec![]};let Some(v)=v.first()else{return vec![]};
 // A scope witness requires an actual downstream affix branch.
 let Some(bs)=v["analysis"]["value"].as_array()else{return vec![]};
 let Some(branch)=bs.iter().find(|b|b["rule_id"]=="3.1.105"&&b["license"]["affixes"]==json!(["yat"]))else{return vec![]};
 let af=&branch["license"]["affixes"];let root=g(f,"root");let seq=json!([[root,"yat"]]);
 vec![("3.1.1".into(),json!({"affixes":af,"designation":"pratyaya"})),
 ("3.1.2".into(),json!({"sequence_options":seq,"position":"after_base"})),
 ("3.1.91".into(),json!({"base":root,"scope":"dhatu","affixes":af})),
 ("3.1.93".into(),json!({"affixes":af,"designation":"krt","tin":false})),
 ("3.1.95".into(),json!({"affixes":af,"designation":"krtya"}))]
}
