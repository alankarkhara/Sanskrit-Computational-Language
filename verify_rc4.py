"""Check release hashes, inherited baseline, native rules, and RC4 tests."""
import argparse,hashlib,json,os,platform,shutil,subprocess,sys,tempfile
from pathlib import Path
import cryptography,tzdata
ROOT=Path(__file__).resolve().parent
def integrity(manifest,root):
    """Verify each source member named by the selected SHA-256 manifest."""
    rows=(ROOT/manifest).read_text().splitlines()
    for row in rows:
        h,name=row.split("  ",1)
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=h:raise ValueError("checksum mismatch: "+name)
    return len(rows)
def run(args,log,cwd=ROOT):
    """Run a deterministic example or test command, keeping its complete log."""
    env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"}
    with log.open("w") as f:
        p=subprocess.run([sys.executable,*args],cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT)
    if p.returncode:raise SystemExit(log.read_text())
def verify(out):
    """Check the preserved baseline, regression suite and documented examples."""
    out.mkdir(parents=True,exist_ok=False)
    hashes=integrity("RC4_SHA256",ROOT)
    with tempfile.TemporaryDirectory(prefix="scl_rc3_baseline_") as temp:
        base=Path(temp)/"rc3";base.mkdir()
        for row in (ROOT/"RC3_SHA256").read_text().splitlines():
            _,name=row.split("  ",1)
            original=ROOT/("rc3_legacy/"+name if name in ("README.md","CITATION.cff") else name)
            target=base/name;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(original,target)
        for name in ("RC3_SHA256","RC3_DIGESTS"):
            shutil.copyfile(ROOT/name,base/name)
        inherited=integrity("RC3_SHA256",base)
        run(["verify_rc3.py","--output",str(out/"baseline")],out/"baseline.log",base)
    run(["-W","error::ResourceWarning","-m","unittest","discover","-s","tests","-q"],out/"regression.log")
    run(["core080_cli.py","language/rc4_rules.scl"],out/"native-rules.log")
    run(["paragraph_rc4_cli.py","rc4_examples/scope_and_time.scl","rc4_examples/snapshot.json",
         "--answers","rc4_examples/answers.json"],out/"example.json")
    run(["paragraph_rc4_cli.py","rc4_examples/extended.scl","rc4_examples/snapshot_extended.json"],out/"extended-example.json")
    run(["paragraph_rc4_cli.py","rc4_examples/sanskrit_nested.scl","rc4_examples/snapshot_sanskrit.json"],out/"sanskrit-nested-example.json")
    fixture="rc4_examples/four_native_sandhi.scl"
    cert=str(out/"sandhi-certificate.json")
    run(["-m","grammar.sandhi_native_rc4","certify",fixture],Path(cert))
    run(["-m","grammar.sandhi_native_rc4","verify",fixture,cert],out/"sandhi-verify.log")
    run(["-m","grammar.sandhi_native_rc4","run",fixture,"--certificate",cert],out/"sandhi-results.log")
    if (out/"sandhi-results.log").read_text().splitlines()!=["dadhyatra","dadhīndraḥ","rāmeti","rāmaiva"]:
        raise SystemExit("native sandhi example output differs")
    tam={}
    for name,text,force in (
         ("present","rāmaḥ pustakam paṭhati","statement"),("imperfect","rāmaḥ pustakam apaṭhat","statement"),
         ("future","rāmaḥ pustakam paṭhiṣyati","statement"),("imperative","rāmaḥ pustakam paṭhatu","directive"),
         ("optative","rāmaḥ pustakam paṭhet","potential"),("obligation","rāmeṇa pustakam paṭhitavyam","obligation_statement")):
        preview=out/("tam-"+name+".json")
        run(["-m","grammar.clause_tam_rc4",text],preview)
        data=json.loads(preview.read_text())
        if data["force_classes"]!=[force] or len(data["analyses"])!=1:raise SystemExit("TAM example differs: "+name)
        verb=data["analyses"][0]["finite_verb"]
        tam[name]={k:verb[k] for k in ("surface","lakāra","tense","mood","force")}
    (out/"tam-summary.json").write_text(json.dumps(tam,ensure_ascii=False,indent=2)+"\n")
    second_file=out/"tam-second-person-future.json"
    run(["-m","grammar.clause_tam_rc4","yūyam gamiṣyatha"],second_file)
    second=json.loads(second_file.read_text())
    if second["force_classes"]!=["statement"] or len(second["analyses"])!=1:
        raise SystemExit("second-person future example differs")
    reading=second["analyses"][0]
    finite=reading["finite_verb"]
    if ((finite["dhātu"],finite["puruṣa"],finite["vacana"],finite["lakāra"],finite["tense"])
           !=("gam","madhyama","bahuvacana","lṛṭ","future")
           or reading["addressee"]!={"realization":"overt","vacana":"bahuvacana","identity_status":"unresolved"}):
        raise SystemExit("second-person agreement or boundary differs")
    run(["paragraph_rc4_cli.py","rc4_examples/sanskrit_directive.scl","rc4_examples/snapshot_sanskrit.json"],out/"sanskrit-directive.json")
    run(["-m","grammar.workflow_vocab_rc4"],out/"workflow-vocabulary.json")
    for name,text,force in (
       ("request","rāmaḥ patram anumodayatu","directive"),
       ("report","patram anumoditam","approval_report"),
       ("obligation","patram anumodayitavyam","approval_obligation")):
        result=out/("approval-"+name+".json")
        run(["-m","grammar.clause_tam_rc4",text],result)
        a=json.loads(result.read_text())
        if a["force_classes"]!=[force] or not all(
              b["finite_verb"]["execution_class"]=="authority_language" for b in a["analyses"]):
            raise SystemExit("approval boundary differs: "+name)
    run(["paragraph_rc4_cli.py","rc4_examples/workflow_send.scl","rc4_examples/snapshot_workflow.json"],out/"dispatch-review.json")
    math_example="rc4_examples/math_compute.scl"
    math_cert=out/"math-compute-certificate.json"
    run(["-m","core080.math_compute_rc4","vocabulary"],out/"math-compute-vocabulary.json")
    run(["-m","core080.math_compute_rc4","run",math_example],out/"math-compute-result.json")
    run(["-m","core080.math_compute_rc4","certify",math_example],math_cert)
    run(["-m","core080.math_compute_rc4","verify",math_example,str(math_cert)],out/"math-compute-replay.json")
    run(["-m","core080.math_compute_rc4","run","rc4_examples/lilavati_13.scl"],out/"lilavati-13-result.json")
    run(["paragraph_rc4_cli.py","rc4_examples/selection_guard.scl","rc4_examples/snapshot_selection.json"],out/"selection-guard-example.json")
    run(["-m","core080.math_compute_rc4","run","rc4_examples/rounding.scl"],out/"rounding-example.json")
    english=["-m","core080.english_prose_rc4","rc4_examples/english_prose.txt",
             "--operations","rc4_examples/english_operations.json"]
    draft=out/"english-translation.json"
    run(english,draft)
    translated=json.loads(draft.read_text())
    if (translated["state"]!="review_translation" or len(translated["candidates"])!=2
            or [q["kind"] for q in translated["ambiguities"]]!=["scope"]):
        raise SystemExit("English translation did not retain condition attachment alternatives")
    checked=out/"english-reviewed-plan.json"
    run(english+["--select","reading2","--translation-digest",translated["translation_digest"],
                 "--snapshot","rc4_examples/snapshot.json"],checked)
    lowered=json.loads(checked.read_text())
    plan=lowered["review"]
    if (plan["state"]!="ready" or [s["effect"] for s in plan["steps"]]!=["share","observe"]
            or plan["steps"][1]["needs"]!=["step1"] or
            plan["steps"][1]["at"]-plan["steps"][0]["at"]!=300):
        raise SystemExit("English reading did not preserve time, effect, or successful dependency")
    natural=english.copy()
    natural[2]="rc4_examples/english_natural.txt"
    natural_file=out/"english-natural-translation.json"
    run(natural,natural_file)
    natural_data=json.loads(natural_file.read_text())
    n=natural_data["candidates"]["reading1"]
    if (len(natural_data["candidates"])!=1 or n["paragraph"]["steps"][0]["at"]
            !={"local":"2026-12-07T11:05:00","zone":"America/Vancouver"}
            or not n["steps"][0]["normalizations"]):
        raise SystemExit("Natural prose example lost its anchored local clock or trace")
    run(natural+["--select","reading1","--translation-digest",natural_data["translation_digest"],
                 "--snapshot","rc4_examples/snapshot.json"],out/"english-natural-reviewed.json")
    practical=json.loads((out/"english-natural-reviewed.json").read_text())["review"]
    if (practical["state"]!="ready" or [k["effect"] for k in practical["steps"]]!=["share","observe"]
            or practical["steps"][1]["needs"]!=["step1"]):
        raise SystemExit("Natural prose did not preserve effects and dependencies")
    discourse=["-m","core080.discourse_surface_rc4"]
    focus_args=discourse+["rc4_examples/discourse_hindi_focus.txt","--profile","hi"]
    focus_file=out/"discourse-focus.json"
    run(focus_args,focus_file)
    focus=json.loads(focus_file.read_text())
    if (focus["state"]!="review_translation" or focus["source_focus"]["axis"]!="actor"
            or focus["source_marks"]["marks"][-1]["span"]["text"]!="।"):
        raise SystemExit("Hindi focus or source danda was lost")
    plan_file=out/"discourse-focus-review.json"
    run(focus_args+["--select","reading1","--review-digest",focus["review_digest"],
                    "--snapshot","rc4_examples/snapshot.json"],plan_file)
    if json.loads(plan_file.read_text())["review"]["focus_witnesses"][0]["axis"]!="actor":
        raise SystemExit("native review did not enforce exclusive role")
    quote_file=out/"discourse-quote.json"
    run(discourse+["rc4_examples/discourse_arabic_quote.txt","--profile","ar"],quote_file)
    quote=json.loads(quote_file.read_text())
    if (quote["state"],quote["reason"],quote["candidates"])!=("review_only","quotation",{}):
        raise SystemExit("quoted wording entered action review")
    composed=out/"english-composed.json"
    run(["-m","core080.english_prose_rc4","rc4_examples/english_composed.txt"],composed)
    cc=json.loads(composed.read_text())
    if (len(cc["candidates"])!=2 or [q["kind"] for q in cc["ambiguities"]]!=["reference"]
            or any(row["steps"][1]["paragraph"]!=2
                   or row["paragraph_scope_trace"][0]["stop"]["reason"]!="paragraph_boundary"
                   or row["paragraph"]["scopes"][0]["targets"]!=["step1"]
                   for row in cc["candidates"].values())):
        raise SystemExit("blank-line boundary lost object alternatives or leaked condition scope")
    connected=out/"english-composed-connected.json"
    run(["-m","core080.english_prose_rc4","rc4_examples/english_composed_connected.txt"],connected)
    continuous=json.loads(connected.read_text())
    if (len(continuous["candidates"])!=4 or
        [q["kind"] for q in continuous["ambiguities"]]!=["reference","scope"]):
        raise SystemExit("connected steps lost scope or antecedent alternatives")
    for name,decision,targets in (("actor","contrast_candidate",["Maya"]),
                                  ("object","contrast_candidate",["report"]),
                                  ("ambiguous","ambiguous",["Maya","report"]),
                                  ("neutral","abstain",[])):
        output=out/("prosody-"+name+".json")
        prefix="rc4_examples/prosody_"+name
        run(["-m","core080.prosody_rc4",prefix+".wav",prefix+".json"],output)
        audio=json.loads(output.read_text())
        if (audio["state"]!="review_only" or audio["exclusive"] or audio["decision"]!=decision
                or not set(targets)<=set(x["span"]["text"] for x in audio["possible_prominence"])
                or (decision!="ambiguous" and len(audio["possible_prominence"])!=len(targets))):
            raise SystemExit("prosody decision or boundary differs: "+name)
    clause_file=out/"english-clause-review.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_clause_review.txt"],clause_file)
    envelope=json.loads(clause_file.read_text())
    rows=envelope["clause_hypotheses"]
    if (envelope["state"]!="review_only" or envelope["executable_candidates"]
            or [r["kind"] for r in rows]!=["directive_language","example_question"]
            or rows[0]["deadlines"][0]["count"]!=30):
        raise SystemExit("clause review lost local force or event-relative evidence")
    review=out/"english-time-and-grants.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_clause_time_grants.txt"],review)
    t=json.loads(review.read_text())
    first,policy,contrast=t["clause_hypotheses"]
    when,=first["relative_times"]
    if (t["state"]!="review_only" or t["executable_candidates"]
            or when["anchor_candidates"][0]["text"]!="the meeting ended"
            or when["qualifier"]!="early" or when["timestamp"] is not None
            or not any(c["type"]=="grant_precedence_relation" and not c["verified"] for c in policy["cues"])
            or not any(c["type"]=="grant_contrast" and c["stated_effective_level"]=="edit"
                       and not c["verified"] for c in contrast["cues"])):
        raise SystemExit("relative time or source-specific grant evidence differs")
    scoped=out/"english-scope-attribution.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_clause_scope_attribution.txt"],scoped)
    report=json.loads(scoped.read_text())
    condition,tag,quotation,power=report["clause_hypotheses"]
    q,=quotation["attributions"]
    if (report["state"]!="review_only" or report["executable_candidates"]
            or [x["text"] for x in condition["condition_edges"][0]["arms"]]!=
                 ["the road floods","a tree falls","the signal fails"]
            or condition["condition_edges"][0]["connective"]!="any" or quotation["permission_inferred"]
            or q["speaker"]["text"]!="Mira" or q["addressee_candidates"][0]["text"]!="Alan"
            or quotation["possible_forces"]!=["prohibition"] or power["possible_forces"]!=["power_conferred"]):
        raise SystemExit("coordination, attributed speech, or modal force differs")
    voices=out/"voice-person-comparison.json"
    run(["-m","grammar.voice_person_rc4","rāmaḥ pustakaṃ paṭhati","--against","pustakaṃ rāmeṇa paṭhyate"],voices)
    voice_report=json.loads(voices.read_text())
    if (not voice_report["comparison"]["role_tuple_matches"]
            or voice_report["comparison"]["identity_verified"] or voice_report["comparison"]["executable_candidates"]):
        raise SystemExit("active/passive role comparison differs")
    first=out/"first-person-sanskrit.json"
    run(["-m","grammar.voice_person_rc4","āvām pustakaṃ paṭhāvaḥ","--quoted","--speaker","Sita"],first)
    f=json.loads(first.read_text())["readings"][0]
    if (f["verb"]["person_witness"]["sutra"]!="1.4.107" or
            f["speaker_binding"]["state"]!="speaker_with_unknown_group" or f["authority_inferred"]):
        raise SystemExit("first person and group interpretation differs")
    speech=out/"english-speaker-scope.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_speaker_scope.txt"],speech)
    q=json.loads(speech.read_text())
    refs=[p for n in q["clause_hypotheses"] for p in n["person_references"]]
    if (q["executable_candidates"] or [p["state"] for p in refs]!=
            ["speaker_candidate","unresolved_narrator","speaker_with_unknown_group"]
            or [p["speaker_candidate"]["text"] if p["speaker_candidate"] else None for p in refs]!=["Mira",None,"Alan"]):
        raise SystemExit("scoped first person crossed a speech boundary")
    for stem,expected in (("question","clarification_required"),("resolved","role_evidence")):
        artifact=out/("english-reference-"+stem+".json")
        run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_reference_"+stem+".txt"],artifact)
        d=json.loads(artifact.read_text())["reference_review"]
        if d["state"]!=expected or d["executable_candidates"]:
            raise SystemExit("English reference decision differs")
        if stem=="question" and d["clarifications"][0]["question"]!="Who could sign: Maya or Priya?":
            raise SystemExit("English clarification lost its alternatives")
        if stem=="resolved" and (d["clarifications"] or d["events"][-1]["kartā"]["text"]!="Priya"):
            raise SystemExit("English resolution disregarded explicit evidence")
    normative=out/"english-rule-scope.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_rule_scope_review.txt"],normative)
    norm=json.loads(normative.read_text())["normative_review"]
    n,=norm["rules"]
    if (norm["executable_candidates"] or n["authority_inferred"]
            or n["kind"]!="duty_with_exclusions" or n["count"]["source"]["text"]!="the number of open seats"
            or [x["text"] for x in n["exclusions"]]!=["supervisor","contractor","person on leave"]):
        raise SystemExit("English numerical duty or exception scope differs")
    chain_file=out/"english-reference-chain.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_reference_chains_review.txt"],chain_file)
    chain=json.loads(chain_file.read_text())["reference_chain_review"]
    c,=chain["chains"]; f,=chain["focus"]
    if (chain["executable_candidates"] or c["authority_inferred"] or f["authority_inferred"]
            or c["kind"]!="quote_addressee" or c["referent"]["text"]!="Nadia"
            or f["event"]["text"]!="tap the bell" or f["quantifier"]!="exactly_once"):
        raise SystemExit("quoted addressee or scoped count differs")
    temporal=out/"english-time-worlds.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_time_worlds_review.txt"],temporal)
    v=json.loads(temporal.read_text())["time_world_review"]
    t,=v["items"]
    if (v["executable_candidates"] or t["authority_inferred"] or t["occurrence_verified"]
            or t["world"]!="hypothetical" or t["actual_branch"] is not None
            or [x["kind"] for x in t["branches"]]!=["early","late"]):
        raise SystemExit("temporal alternative escaped its hypothetical scope")
    argument=out/"english-argument.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_argument_review.txt"],argument)
    v=json.loads(argument.read_text())["argument_review"]
    a,=v["items"]
    if (v["executable_candidates"] or a["authority_inferred"] or a["claim_verified"]
            or a["kind"]!="rhetorical_rejection_chain" or a["author_answer"]["text"]!="I think not."
            or len(a["supporting_questions"])!=2):
        raise SystemExit("argument stance or rhetorical scope differs")
    explanation=out/"english-explanation.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_explanation_review.txt"],explanation)
    v=json.loads(explanation.read_text())["explanation_review"]
    x,=v["items"]
    if (v["executable_candidates"] or x["authority_inferred"] or x["claim_verified"]
            or x["magnitude"]["comparison"]!="rounding_compatible" or x["magnitude"]["same_exact_value"]
            or x["bound"]!="approximate_upper_magnitude" or x["comparison_is_identity"]):
        raise SystemExit("explanation scope or unit precision differs")
    composition=out/"english-composition.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_composition_review.txt"],composition)
    v=json.loads(composition.read_text())["composition_review"]
    r,=v["items"]
    if (v["executable_candidates"] or r["authority_inferred"] or r["verified"]
            or r["speaker"]["text"]!="Omar" or r["appearance_status"]!="suggested_not_asserted"):
        raise SystemExit("fronted clause speaker or appearance scope differs")
    relation=out/"english-relations.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_relations_review.txt"],relation)
    rel=json.loads(relation.read_text())["relation_review"]
    v,=rel["items"]
    if (rel["executable_candidates"] or v["authority_inferred"] or v["verified"]
            or [a["text"] for a in v["alternatives"]]!=["stop","skip","restart"]
            or v["version_floor"]["text"]!="2.4" or v["version_scope"]!="diagnostic_only_not_condition"):
        raise SystemExit("English relation scope lost an alternative or misplaced the diagnostic version")
    pilot=out/"english-speaker-discourse.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_speech_discourse.txt"],pilot)
    q=json.loads(pilot.read_text())
    a,=[v for n in q["clause_hypotheses"] for v in n["attributions"]]
    r,s=q["relation_review"]["items"]
    if (q["executable_candidates"] or a["speaker"]["text"]!="Mila"
            or r["kind"]!="explicit_exception" or s["kind"]!="explicit_alternation"
            or [x["text"] for x in s["alternatives"]]!=["reading the transcript","watching the recording"]):
        raise SystemExit("English attribution or explicit discourse scope differs")
    reference=out/"english-speaker-reference.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_speaker_reference.txt"],reference)
    r=json.loads(reference.read_text())
    section=r["speaker_reference_review"]
    x,=section["items"]
    if (r["executable_candidates"] or section["executable_candidates"] or x["verified"]
            or x["authority_inferred"] or x["speaker"]["text"]!="Arden"
            or x["quoted_subject"]["text"]!="the younger woman"):
        raise SystemExit("speaker reference candidate lost its source, role or review boundary")
    context=out/"english-quote-context.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_quote_context.txt"],context)
    r=json.loads(context.read_text())
    q,=r["quotes"]
    section=r["speaker_reference_review"]
    x,=section["items"]
    if (not q["complete"] or x["speaker"]["text"]!="Amara Vale" or x["verified"]
            or x["authority_inferred"] or section["executable_candidates"] or r["executable_candidates"]):
        raise SystemExit("separated clitic or narrator context lost a review witness")
    turns=out/"english-scene-turns.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_scene_turns.txt"],turns)
    y=json.loads(turns.read_text())
    section=y["scene_turn_review"]
    first,continuing=section["items"]
    if (y["executable_candidates"] or section["executable_candidates"]
            or continuing["verified"] or continuing["authority_inferred"]
            or continuing["speaker"]["label"]["text"]!="Ava"
            or continuing["addressee"]["label"]["text"]!="Tara"
            or continuing["prior_turn_id"]!=first["id"]
            or [x["role"] for x in continuing["bindings"]]!=["speaker","addressee"]):
        raise SystemExit("scene turn left its quote scope or lost a role")
    reporting=out/"english-reporting-frames.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_reporting_frames.txt"],reporting)
    out_roles=json.loads(reporting.read_text())["scene_turn_review"]
    t,=out_roles["items"]
    if (out_roles["executable_candidates"] or t["authority_inferred"]
            or t["speaker"]["label"]["text"]!="Rey" or t["addressee"]["label"]["text"]!="Mira"):
        raise SystemExit("fronted clause or terminal vocative changed the speech roles")
    invariant=out/"dialogue-invariance.json"
    run(["-m","validation_rc4.dialogue_invariance"],invariant)
    visible=out/"english-visible-turn.json"
    run(["-m","core080.clause_interpretation_rc4","rc4_examples/english_visible_turn.txt"],visible)
    v=json.loads(visible.read_text())["scene_turn_review"]
    _,final=v["items"]
    if (v["executable_candidates"] or final["authority_inferred"] or final["verified"]
            or final["speaker"]["label"]["text"]!="Remy" or final["addressee"]["label"]["text"]!="Nisha"
            or "overt_interruption" not in final["contextual_links"]):
        raise SystemExit("visible-turn roles lost their local reporting evidence")
    src=Path("rc4_examples/english_chapter_context.txt")
    story=src.read_text()
    lo=story.index('"I will help you,"')
    hi=lo+len('"I will help you,"')
    chapter_file=out/"english-chapter-context.json"
    run(["-m","core080.english_chapter_review_rc4",str(src),"--quote",str(lo),str(hi),
         "--excerpt",str(lo),str(len(story))],chapter_file)
    c=json.loads(chapter_file.read_text())
    if (c["state"]!="review_only" or c["authority_inferred"] or c["executable_candidates"]
            or c["excerpt"]["turn"]["speaker"]["label"] is not None
            or c["chapter"]["speaker"]["label"]["text"]!="Amaya Vale"):
        raise SystemExit("chapter context lost the speaker witness or the review boundary")
    wsrc=Path("rc4_examples/english_chapter_witness.txt")
    story=wsrc.read_text()
    a=story.index('"')
    b=story.rindex('"')+1
    chapter_witness=out/"english-chapter-witness.json"
    run(["-m","core080.english_chapter_review_rc4",str(wsrc),"--quote",str(a),str(b),
         "--excerpt",str(a),str(len(story))],chapter_witness)
    cw=json.loads(chapter_witness.read_text())
    if (cw["executable_candidates"] or cw["authority_inferred"]
            or cw["chapter"]["speaker"]["label"]["text"]!="Kira"
            or cw["chapter"]["addressee"]["label"]["text"]!="Nara"):
        raise SystemExit("chapter witness lost distinct speaker and addressee")
    self_role=Path("rc4_examples/english_chapter_role_bindings.txt")
    story=self_role.read_text()
    lo=story.index('"')
    hi=story.rindex('"')+1
    role_file=out/"english-chapter-role-bindings.json"
    run(["-m","core080.english_chapter_review_rc4",str(self_role),"--quote",str(lo),str(hi),
         "--excerpt","0",str(len(story))],role_file)
    role_report=json.loads(role_file.read_text())
    roles=role_report["chapter"]
    if (role_report["executable_candidates"] or role_report["authority_inferred"]
            or (roles["speaker"]["label"] or {}).get("text")!="the Fox"
            or (roles["addressee"]["label"] or {}).get("text")!="the Fox"
            or roles["addressee"]["state"]!="chapter_explicit_self_address"):
        raise SystemExit("chapter reported role binding changed")
    link_source=Path("rc4_examples/english_attribution_links.txt")
    story=link_source.read_text()
    a,b=story.index('"'),story.rindex('"')+1
    link_file=out/"english-attribution-links.json"
    run(["-m","core080.english_attribution_links_rc4",str(link_source),
         "--quote",str(a),str(b),"--excerpt","0",str(len(story))],link_file)
    linked=json.loads(link_file.read_text())
    sp=linked["roles"]["speaker"];ad=linked["roles"]["addressee"]
    if (linked["authority_inferred"] or linked["executable_candidates"]
            or sp["state"]!="unresolved_identity" or sp["label"] is not None
            or ad["state"]!="supported_candidate" or ad["label"]["text"]!="Ada"
            or len(ad["paths"][0]["definition_chain"])!=2):
        raise SystemExit("typed attribution link lost its role, identity or evidence")
    role_src=Path("rc4_examples/english_quote_role_anchors.txt")
    story=role_src.read_text()
    a,b=story.index('"'),story.rindex('"')+1
    role_file=out/"english-role-recovery.json"
    run(["-m","core080.english_attribution_links_rc4",str(role_src),
         "--quote",str(a),str(b),"--excerpt","0",str(len(story))],role_file)
    rr=json.loads(role_file.read_text())
    if (rr["authority_inferred"] or rr["executable_candidates"]
            or (rr["roles"]["speaker"]["label"] or {}).get("text")!="Lena"
            or rr["roles"]["addressee"]["label"] is not None):
        raise SystemExit("quote-to-role recovery lost the reporting subject or invented an addressee")
    voice_cli=["paragraph_rc4_cli.py","rc4_examples/sanskrit_passive_workflow.scl",
               "rc4_examples/snapshot_sanskrit.json"]
    run(voice_cli,out/"passive-workflow-question.json")
    question=json.loads((out/"passive-workflow-question.json").read_text())
    if (question.get("state"),question.get("key"),question.get("candidates"))!=(
            "clarifying","step.read_passive.clause.actor",["Rama","Sita"]):
        raise SystemExit("passive workflow did not ask who performs the action")
    run(voice_cli+["--answers","rc4_examples/answers_passive_actor.json"],out/"passive-workflow-reviewed.json")
    report=json.loads((out/"passive-workflow-reviewed.json").read_text())
    step,=report.get("steps",[])
    ling=step["linguistic"]
    if (report.get("state"),step["actor"],step["object"],step["effect"],ling.get("clarified_roles"))!=(
            "ready","Rama","book01","observe",{"actor":"Rama"}) or "events" in report:
        raise SystemExit("passive workflow lost its clarified actor, typed role, or review boundary")
    inflection_cmd=["-m","grammar.verb_inflection_matrix_rc4","rc4_examples/inflection_matrix.json"]
    run(inflection_cmd,out/"inflection-matrix.json")
    inf=json.loads((out/"inflection-matrix.json").read_text())
    if (inf["state"],inf["entries"],inf["populated_cells"],inf["executable_candidates"])!=(
            "review_only",221,219,[]):
        raise SystemExit("inflection matrix coverage or authority boundary changed")
    run(inflection_cmd+["--surface","bhavāni"],out/"inflection-ambiguity.json")
    amb=json.loads((out/"inflection-ambiguity.json").read_text())
    if {row["system"] for row in amb["readings"]}!={"loṭ","leṭ"}:
        raise SystemExit("inflection matrix silently discarded a competing reading")
    linked_cli=["-m","grammar.inflection_clause_bridge_rc4","rc4_examples/inflection_matrix.json"]
    run(linked_cli+["rāmābhyām pustake paṭhyete"],out/"inflected-clause-passive.json")
    linked=json.loads((out/"inflected-clause-passive.json").read_text())
    reading,=linked["readings"]
    if (linked["state"],linked["executable_candidates"],reading["grammatical_controller"],
        reading["roles"]["kartā"]["lemma"],reading["roles"]["karma"]["vacana"])!=(
            "review_only",[],"karma","rāma","dvivacana"):
        raise SystemExit("inflected passive clause lost the role or review boundary")
    run(linked_cli+["rāmau bālau ninyatuḥ"],out/"inflected-clause-ambiguity.json")
    unclear=json.loads((out/"inflected-clause-ambiguity.json").read_text())
    if {(v["roles"]["kartā"]["lemma"],v["roles"]["karma"]["lemma"]) for v in unclear["readings"]}!=(
            {("rāma","bāla"),("bāla","rāma")}):
        raise SystemExit("clause reviewer dropped a licensed role alternative")
    causal_cmd=["-m","grammar.causal_roles_rc4"]
    run(causal_cmd+["rāmaḥ bālam grāmam gamayati"],out/"causal-grammatical.json")
    causal=json.loads((out/"causal-grammatical.json").read_text())
    role,=causal["readings"]
    if (causal["state"],causal["causal_link_verified"],causal["executable_candidates"],
        role["relation"]["causer"]["lemma"],role["relation"]["causee"]["lemma"])!=(
            "review_only",False,[],"rāma","bāla"):
        raise SystemExit("causal grammar confused the causer, causee, or evidence boundary")
    run(causal_cmd+["pustakam paṭhitvā ; rāmaḥ gacchati"],out/"causal-prior-control.json")
    temporal=json.loads((out/"causal-prior-control.json").read_text())
    if (temporal["construction"],temporal["causal_link_verified"])!=("prior_time",False):
        raise SystemExit("prior-action grammar became an inferred causal link")
    for stem,text,case in (("accusative","svāmī bhṛtyaṃ kaṭaṃ kārayati","dvitīyā"),
                           ("instrumental","svāmī bhṛtyena kaṭaṃ kārayati","tṛtīyā")):
        kept=out/("causal-kr-"+stem+".json")
        run(causal_cmd+[text],kept)
        kr=json.loads(kept.read_text())
        frame,=kr["readings"]
        if (kr["causal_link_verified"],frame["bindings"]["causee"]["lemma"],
            frame["bindings"]["causee"]["case"],frame["bindings"]["made_object"]["lemma"])!=(
                False,"bhṛtya",case,"kaṭa"):
            raise SystemExit("optional kṛ causee case lost the role or evidence boundary")
    run(causal_cmd+["saḥ adhyayanena vasati"],out/"causal-purpose-hetau.json")
    purpose=json.loads((out/"causal-purpose-hetau.json").read_text())
    candidate,=purpose["readings"]
    if (purpose["status"],purpose["causal_link_verified"],purpose["executable_candidates"],
        candidate["relation"]["kind"],candidate["relation"]["purpose"]["lemma"],candidate["missing_roles"])!=(
            "clarification_required",False,[],"purpose_expressed_in_text","adhyayana",["actor"]):
        raise SystemExit("purposive instrumental lost the textual or uncertainty boundary")
    for suffix,text,kind in (("purpose","rāmaḥ pustakam paṭhitum gacchati","purpose_in_text"),
                             ("desire","rāmaḥ pustakam paṭhitum icchati","desire_in_text")):
        target=out/("causal-infinitive-"+suffix+".json")
        run(causal_cmd+[text],target)
        infrel=json.loads(target.read_text())
        evidence,=infrel["readings"]
        if (infrel["state"],infrel["executable_candidates"],infrel["event_truth_verified"],
            evidence["relation"]["kind"],evidence["relation"]["embedded_occurrence"])!=(
                "review_only",[],False,kind,"not_established"):
            raise SystemExit("infinitival purpose and desire lost their distinction or truth boundary")
    context_transcript=out/"context-peer-transcript.json"
    run(["rc4_context_peer_demo.py","--output",str(context_transcript)],out/"context-peer.log")
    context=json.loads(context_transcript.read_text())
    if (context["passed"],context["total"])!=(6,6):
        raise SystemExit("participial/context peer review replay differed")
    run(["rc4_source_destination_check.py","--output",str(out/"source-destination-ablation.json")],
        out/"source-destination-ablation.log")
    run(["rc4_origin_background_check.py","--output",str(out/"origin-background-ablation.json")],
        out/"origin-background-ablation.log")
    run(["rc4_compound_nonfinite_check.py","--output",str(out/"compound-nonfinite-review.json")],
        out/"compound-nonfinite-review.log")
    run(["-c",'import runpy; runpy.run_path("tests/test_coverage_repair_rc4.py",run_name="__main__")',
         str(out/"coverage-repair.json")],out/"coverage-repair.log")
    run(["-c",'import runpy; runpy.run_path("tests/test_coordination_scope_rc4.py",run_name="__main__")',
         str(out/"coordination-scope-review.json")],out/"coordination-scope-review.log")
    run(["-c",'import runpy; runpy.run_path("tests/test_event_role_contrasts_rc4.py",run_name="__main__")',
         str(out/"event-role-contrasts.json")],out/"event-role-contrasts.log")
    run(["rc4_rule_resolution_demo.py","--output",str(out/"rule-resolution-demo.json")],
        out/"rule-resolution-demo.log")
    run(["rc4_workflow_carry_demo.py","--output",str(out/"workflow-carry-demo.json")],
        out/"workflow-carry-demo.log")
    run(["rc4_workflow_clarification_demo.py","--output",str(out/"workflow-clarification-demo.json")],
        out/"workflow-clarification-demo.log")
    prior=out/"paninian-prior.json"
    run(["-m","grammar.prior_clause_rc4","pustakam paṭhitvā ; rāmaḥ gacchati"],prior)
    past=json.loads(prior.read_text())
    if (past["rule"]["sutra"]!="3.4.21" or past["analyses"][0]["relation"]!="prior_event_before_main_event"
            or past["analyses"][0]["prior"]["independent_tense"] is not None):
        raise SystemExit("prior event grammar differs")
    for name,src,sutra in (("addressee","yūyam gamiṣyatha","1.4.105"),
                           ("residual","rāmaḥ pustakam paṭhati","1.4.108")):
        target=out/("paninian-person-"+name+".json")
        run(["-m","grammar.person_rule_rc4",src],target)
        person_data=json.loads(target.read_text())
        if (person_data["state"]!="review_only" or person_data["executable_candidates"]
                or person_data["readings"][0]["witness"]["sutra"]!=sutra):
            raise SystemExit("bounded Pāṇinian person witness differs: "+name)
    run(["validation_rc4/validate_contrast.py","--output",str(out/"contrast-regression.json")],out/"contrast-regression.log")
    run(["rc4_demo.py","--output",str(out/"demo")],out/"demo.log")
    run(["-m","validation_rc4.language_contract","--demo",str(out/"demo"),
         "--output",str(out/"language-contract.json")],out/"language-contract.log")
    contract=json.loads((out/"language-contract.json").read_text())
    peer_path=out/"two-agent-transcript.json"
    run(["rc4_peer_demo.py","--output",str(peer_path)],out/"two-agent-demo.log")
    peer=json.loads(peer_path.read_text())
    info=dict(two_agent_demo={k:peer[k] for k in ("passed","total")},language_contract=contract,version="1.0.0-rc.4",python=platform.python_version(),cryptography=cryptography.__version__,
              tzdata=tzdata.__version__,inherited_hashes=inherited,rc4_hashes=hashes,
              passed=["inherited_gate","regression","native_rules","paragraph_cli","sanskrit_nested","native_sandhi","tense_mood","second_person","directive_review","workflow_lexicon","approval_contrasts","dispatch_review","math_compute","math_compute_replay","lilavati_13","selection_guard","precision","english_prose","english_surface","discourse_surface","compositional_translation","prosody","clause_interpretation","clause_time_and_grants","clause_scope_attribution","voice_person_discourse","english_reference_review","english_rule_scope_review","english_reference_chains","english_time_worlds","english_argument_review","english_explanation_review","english_composition_review","english_relation_review","speaker_and_discourse_attachment","speaker_reference_review","quote_boundary_and_context","scene_turn_review","reporting_frame_roles","dialogue_role_invariance","visible_name_turn_linking","chapter_context_and_alignment","chapter_reporting_witness","chapter_role_bindings","typed_attribution_links","quote_role_anchor_recovery","passive_workflow_bridge","verb_inflection_matrix","inflection_clause_bridge","causal_role_review","causal_kr_case_alternation","purposive_instrumental_hetau","infinitival_purpose_desire","participial_context_peer_replay","source_destination_ablation","origin_background_ablation","compound_nonfinite_review","coverage_repair","coordination_scope_review","event_role_contrasts","bounded_rule_resolution","workflow_paragraph_carry","stepwise_workflow_clarification","paninian_prior_person","contrast_regression","signed_replay","controlled_language_contract","two_agent_demo"])
    (out/"summary.json").write_text(json.dumps(info,indent=2)+"\n")
    print(json.dumps(info,indent=2))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.output:
        dest=a.output.resolve()
        if dest.is_relative_to(ROOT):p.error("use a new output directory outside the release tree")
        verify(dest)
    else:
        with tempfile.TemporaryDirectory() as t:verify(Path(t)/"verification")
if __name__=="__main__":main()
