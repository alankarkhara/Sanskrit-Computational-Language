// CERT7 research-only native discovery. No generated output is its own gold.
use serde_json::{json, Value};
use std::{collections::{BTreeSet,BTreeMap},fs,io::{BufRead,Write},panic::{catch_unwind,AssertUnwindSafe}};
use vidyut_prakriya::{Prakriya,Rule,Vyakarana,Dhatupatha};
use vidyut_prakriya::args::*;
fn enum_debug<T: Copy + std::fmt::Debug>(mut it: impl Iterator<Item=T>, name:&str)->Option<T>{
    it.find(|x|format!("{:?}",x)==name)
}
fn stem(s:&str,kind:&str)->Option<Pratipadika>{
    let x=Slp1String::from(s).ok()?;
    Some(match kind{"nyap"=>Pratipadika::nyap(x),"avyaya"=>Pratipadika::avyaya(x),_=>Pratipadika::basic(x)})
}
fn derive(v:&Vyakarana, dp:&Dhatupatha, q:&Value)->Option<Vec<Prakriya>>{
    let get=|k:&str|q[k].as_str();
    let base=||stem(get("stem")?,get("kind").unwrap_or("basic"));
    match get("mode")?{
        "taddhita"=>{
            let mut b=Taddhitanta::builder();
            let prati=if let (Some(root),Some(aff))=(get("base_root"),get("base_aff")){
                let mut kb=Krdanta::builder().dhatu(dp.get(root)?.clone()).krt(enum_debug(BaseKrt::iter(),aff)?);
                if let Some(s)=get("base_prefix"){kb=Krdanta::builder().dhatu(dp.get(root)?.clone().with_prefixes(&[s])).krt(enum_debug(BaseKrt::iter(),aff)?);}
                Pratipadika::from(kb.build().ok()?)
            }else{base()?};
            b.pratipadika(prati).taddhita(enum_debug(Taddhita::iter(),get("aff")?)?);
            if let Some(a)=get("artha"){b.artha(enum_debug(TaddhitaArtha::iter(),a)?);}
            Some(v.derive_taddhitantas(&b.build().ok()?))
        }
        "subanta"=>Some(v.derive_subantas(&Subanta::new(base()?,enum_debug(Linga::iter(),get("linga")?)?,enum_debug(Vibhakti::iter(),get("case")?)?,enum_debug(Vacana::iter(),get("number")?)?))),
        "stryanta"=>Some(v.derive_stryantas(&Stryanta::new(base()?))),
        "sandhi"=>Some(v.derive_vakyas(&[Pada::from_text(get("a")?),Pada::from_text(get("b")?)])),
        "samasa"=>{
            let p=Subanta::new(stem(get("a")?,get("a_kind").unwrap_or("basic"))?,enum_debug(Linga::iter(),get("a_gender").unwrap_or("Pum"))?,enum_debug(Vibhakti::iter(),get("case")?)?,enum_debug(Vacana::iter(),get("a_number").unwrap_or("Eka"))?);
            let b_stem=if let (Some(root),Some(aff))=(get("b_root"),get("b_aff")){
                Pratipadika::from(Krdanta::new(dp.get(root)?.clone(),enum_debug(BaseKrt::iter(),aff)?))
            }else{stem(get("b")?,get("b_kind").unwrap_or("basic"))?};
            let r=Subanta::new(b_stem,enum_debug(Linga::iter(),get("b_gender").unwrap_or("Pum"))?,enum_debug(Vibhakti::iter(),get("b_case").unwrap_or("Prathama"))?,enum_debug(Vacana::iter(),get("b_number").unwrap_or("Eka"))?);
            let ty=match get("type")? {"Avyayibhava"=>SamasaType::Avyayibhava,"Tatpurusha"=>SamasaType::Tatpurusha,"Karmadharaya"=>SamasaType::Karmadharaya,"Dvigu"=>SamasaType::Dvigu,"Ekadeshin"=>SamasaType::Ekadeshin,"Kevala"=>SamasaType::Kevala,"SamaharaDvigu"=>SamasaType::SamaharaDvigu,"Bahuvrihi"=>SamasaType::Bahuvrihi,"Dvandva"=>SamasaType::Dvandva,"SamaharaDvandva"=>SamasaType::SamaharaDvandva,_=>return None};
            let mut sam=Samasa::builder().padas(vec![p,r]).samasa_type(ty).build().ok()?;
            if q["stri"].as_bool().unwrap_or(false){sam=sam.with_stri(true);}
            if let Some(a)=get("samasa_artha"){sam=sam.with_artha(match a{"Samjnayam"=>SamasaArtha::Samjnayam,"Akrosha"=>SamasaArtha::Akrosha,_=>return None});}
            Some(v.derive_samasas(&sam))
        }
        "tinanta"|"krdanta"|"nama"=>{
            let mut d=if get("mode")?=="nama"{
                Dhatu::nama(base()?,get("sanadi").and_then(|s|enum_debug(Sanadi::iter(),s)))
            }else{dp.get(get("root")?)?.clone()};
            if let Some(p)=get("prefix"){d=d.with_prefixes(&[p]);}
            if let (Some(kind),Some(word))=(get("gati_kind"),get("gati")) {
                d=d.with_gati(match kind{"DAc"=>GatiKind::DAc,"Cvi"=>GatiKind::Cvi,"Pada"=>GatiKind::Pada,_=>return None},word);
            }
            if get("mode")? != "nama" {
                if let Some(s)=get("sanadi"){d=d.with_sanadi(&[enum_debug(Sanadi::iter(),s)?]);}
            }
            if get("mode")?=="krdanta"{
                let mut b=Krdanta::builder().dhatu(d).krt(enum_debug(BaseKrt::iter(),get("aff")?)?);
                if let Some(s)=get("upapada"){b=b.upapada(Subanta::new(stem(s,get("upapada_kind").unwrap_or("basic"))?,Linga::Pum,enum_debug(Vibhakti::iter(),get("upapada_case").unwrap_or("Dvitiya"))?,Vacana::Eka));}
                if let Some(s)=get("artha"){b=b.artha(enum_debug(KrtArtha::iter(),s)?);}
                Some(v.derive_krdantas(&b.build().ok()?))
            }else{
                let b=Tinanta::builder().dhatu(d).lakara(enum_debug(Lakara::iter(),get("lakara")?)?).prayoga(enum_debug(Prayoga::iter(),get("prayoga")?)?).purusha(enum_debug(Purusha::iter(),get("person")?)?).vacana(enum_debug(Vacana::iter(),get("number")?)?);
                Some(v.derive_tinantas(&b.build().ok()?))
            }
        }
        _=>None
    }
}
fn witness(q:&Value,p:&Prakriya,i:usize,id:&str)->Value{
    let h=p.history();
    json!({"rule_id":id,"request":q,"surface":p.text(),"step_index":i,
           "before":if i==0{None}else{Some(h[i-1].result().iter().map(|t|t.text()).collect::<Vec<_>>())},
           "after":h[i].result().iter().map(|t|t.text()).collect::<Vec<_>>(),
           "choices":p.rule_choices().iter().map(|c|json!([format!("{:?}",c.rule()),format!("{:?}",c.decision())])).collect::<Vec<_>>()})
}
fn main(){
    let args:Vec<_>=std::env::args().collect();
    let dp=Dhatupatha::from_path(&args[1]).unwrap();
    let wanted:BTreeSet<String>=fs::read_to_string(&args[2]).unwrap().lines().map(str::to_string).collect();
    let mut seen=BTreeSet::new();let mut stats:BTreeMap<String,usize>=BTreeMap::new(); let mut out=std::io::BufWriter::new(std::io::stdout().lock());
    let v=Vyakarana::builder().log_steps(true).build();
    let vc=Vyakarana::builder().log_steps(true).is_chandasi(true).build();
    let vs=Vyakarana::builder().log_steps(true).use_svaras(true).build();
    let vcs=Vyakarana::builder().log_steps(true).is_chandasi(true).use_svaras(true).build();
    for (n,line) in std::io::stdin().lock().lines().enumerate(){
        let q:Value=serde_json::from_str(&line.unwrap()).unwrap();
        let use_v=match (q["chandasi"].as_bool().unwrap_or(false),q["svaras"].as_bool().unwrap_or(false)){(true,true)=>&vcs,(true,false)=>&vc,(false,true)=>&vs,(false,false)=>&v};
        let res=catch_unwind(AssertUnwindSafe(||derive(use_v,&dp,&q)));
        let ps=match res {Ok(Some(ps))=>{*stats.entry(if ps.is_empty(){"empty"}else{"derived"}.into()).or_default()+=1;ps},Ok(None)=>{*stats.entry("invalid".into()).or_default()+=1;continue},Err(_)=>{*stats.entry("panic".into()).or_default()+=1;continue}};
        for p in &ps {
            for (i,s) in p.history().iter().enumerate(){
                if let Rule::Ashtadhyayi(id)=s.rule(){
                    if wanted.contains(id)&&!seen.contains(id){
                        let w=witness(&q,p,i,id);
                        let replay=derive(use_v,&dp,&q).unwrap_or_default();
                        if replay.iter().any(|r|r.history().get(i).is_some_and(|x|x.rule()==Rule::Ashtadhyayi(id))&&witness(&q,r,i,id)==w){
                            seen.insert(id.to_string());writeln!(out,"{}",w).unwrap();out.flush().unwrap();
                        }
                    }
                }
            }
        }
        if (n+1)%25000==0{eprintln!("processed {} new {} {:?}",n+1,seen.len(),stats);}
    }
    eprintln!("FINAL new {} stats {:?}",seen.len(),stats);
}
