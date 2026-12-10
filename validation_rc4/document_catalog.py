"""Regenerate the human-readable index from the packaged RC4 code and registries."""
import ast
import json
from pathlib import Path
import re

from core080.language import compile_program
from core080.math_compute_rc4 import vocabulary as compute_vocabulary
from grammar.workflow_vocab_rc4 import analysis_profiles, vocabulary
from validation_rc4.predicate_contrasts import CASES

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/RC4_RULE_AND_VOCABULARY_CATALOG.md"
SUTRA = re.compile(r"(?<![\w.])[1-8]\.[1-4]\.\d{1,3}(?![\w.])")
CONTEXT_ONLY = {
    "1.4.106": "Explicit-residue dependency context in the bounded person report; not its own added paradigm.",
    "2.3.1": "Case-selection context, not an implementation of all governed case rules.",
    "4.1.2": "Classical sup context only; the engine uses bounded surface-suffix tables.",
    "6.1.72": "Continuous-phonetic context, not a competing rewrite.",
    "8.4.37": "Opaque-provenance reference in a refusal witness; the analyzer does not infer a num augment.",
}
FALLBACK = {
    "4.1.2": "RC4_INFLECTION_MATRIX.md",
    "8.4.1": "RC4_INFLECTION_MATRIX.md",
    "8.4.2": "RC4_INFLECTION_MATRIX.md",
    "8.4.37": "RC4_INFLECTION_MATRIX.md",
}
DESCRIPTIONS = {
    "unique_binding":"Exactly one candidate can be bound; zero or several cannot.",
    "fits_window":"Start inclusive, end exclusive.",
    "precedes":"Scheduled time order permits ties; conflict rules separately govern same-time effects.",
    "can_override":"Requires an explicit override and an inherited target.",
    "guard_status":"Known true passes, known false skips, unknown remains unresolved.",
    "required_status":"An actual success requirement needs completion; order alone does not.",
    "allowed_action":"Grant, custody and approval must all hold.",
    "domains_overlap":"Same object and at least one writer defines overlap.",
    "same_scope":"Scope identity is exact, not similarity of names.",
    "allowed_snapshot":"Target is within the trusted validity facts supplied by the host.",
    "quantity_matches":"Exact relation or explicitly bounded approximation; unknown operators fail.",
    "inverse_transfer":"Compensation needs two transfers of the same object with roles reversed.",
    "retry_slot_separated":"A later retry slot must be strictly later.",
    "include_completed_member":"Only terminal successful members enter the completed group.",
    "footprints_conflict":"Read/write or write/write overlap is a conflict.",
    "guard_committed_outcome":"Check a terminal group result against an explicit expected outcome.",
    "may_lower_discourse":"Exclude quotation, information questions and unresolved source.",
    "exclusive_focus_allows":"Apply an explicit focus only on its actor/object axis and comparable effect.",
    "prosody_contrast_supported":"Prominence witness needs alignment, sufficient cues and contrast.",
    "prosody_implies_exclusive":"Only explicit restriction, never inferred stress, licenses exclusion.",
    "clause_analysis_confers_authority":"Always false; linguistic evidence is not approval.",
    "controlled_paninian_person":"Locally checks second-person versus residual third-person for supplied evidence.",
    "first_person_reference":"Explicit single speaker narrows I; we still needs group membership.",
    "same_voice_role_tuple":"Compare active/passive meaning only with a known matching actor, action and patient.",
    "reference_review_status":"Distinguish resolution, missing context, live questions and quoted ambiguity.",
    "anchored_reference_candidate":"Local evidence, same scope, one match and no conflict are required.",
    "prose_event_world":"Keep reported, conditional and counterfactual material apart from asserted text.",
    "argument_question_usage":"A non-quoted question with evidenced answer and supporting run is argumentative.",
    "explanatory_claim_kind":"Distinguish objective, analogy, hedged explanation, asserted cause and separate claim.",
}
RC3 = {
    "unique_reference":"Require one candidate.", "same_referent":"Exact object equality.",
    "delivery_binding":"Receipt preserves both object and recipient.",
    "needs_role":"A required but absent role needs clarification.",
    "clarification_conflict":"Explicit conflict is distinct from absence of an answer.",
    "approved":"Both policy and actor evidence are needed.",
    "authorization":"Distinguish holding, grant, and permission.",
    "supported_effect":"Only observe, share or transfer.",
    "holder_after":"Transfer, sharing and observation have distinct custody behavior.",
    "may_continue":"Only completed status continues this path.",
    "read_status":"Differentiate not delivered, denied and completed.",
    "publish_output":"Only completed simulated operation yields output.",
    "replay_matches":"Compare exact recomputed evidence.",
    "is_on":"Pass through a supplied Boolean.",
    "held_by":"Pass through supplied holder membership.",
    "delivery_status":"Distinguish permitted completion from failure.",
}


def link(path):
    """Link from docs/ back to a source file in the release root."""
    path = Path(path)
    return f"[{path.name}](../{path})"


def pred(path, descriptions, contrasts):
    rows = []
    definitions = compile_program((ROOT / path).read_text())["definitions"]
    if set(descriptions) != {d[1] for d in definitions}:
        raise ValueError("missing native predicate documentation: " + path)
    for _, name, parameters, result, _ in definitions:
        sig = ", ".join(f"{field}: {kind}" for field, kind in parameters)
        row = f"| `{name}({sig}) → {result}` | {descriptions[name]}"
        if contrasts is not None:
            row += f" | {len(contrasts[name])}"
        rows.append(row + " |")
    return rows


def render():
    """Build a stable inventory without timestamps, host paths or external fetches."""
    paths = sorted(p.relative_to(ROOT) for d in ("grammar", "core080")
                   for p in (ROOT / d).glob("*rc4*.py"))
    paths += [Path("language/rc4_rules.scl")]
    docs = sorted(p.relative_to(ROOT) for p in [*ROOT.glob("RC4*.md"), *ROOT.glob("PANINI*.md")])
    docs_by_id = {p: set(SUTRA.findall((ROOT / p).read_text())) for p in docs}
    ids = {}
    for p in paths:
        for ref in set(SUTRA.findall((ROOT / p).read_text())):
            ids.setdefault(ref, []).append(p)
    out = [
        "# SCL RC4 rule and vocabulary catalog", "",
        "Generated by [document_catalog.py](../validation_rc4/document_catalog.py). To check it, run",
        "`python -B -m validation_rc4.document_catalog --check`.", "",
        "## Pāṇinian references surfaced by the RC4 source", "",
        f"**{len(ids)} distinct literal sūtra identifiers** in the RC4-named Python modules and native RC4 library.",
        "This is a source-reference inventory, not a count of fully implemented sūtras. Derived identifiers",
        "and inherited verbal traces are covered separately below. A literal may be an executable bounded",
        "subcase, a review witness, an exception control, or a source dependency. Inverse and forward calls",
        "do not count twice. Use the linked guide for examples and limits.", "",
        "Primary text: [Aṣṭādhyāyī, Kāśikā-derived GRETIL edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_pANini-aSTAdhyAyI.htm).", "",
        "| Sūtra | RC4 source | Usage / guide |", "|---|---|---|",
    ]
    for ref, sources in sorted(ids.items(), key=lambda item: tuple(map(int, item[0].split(".")))):
        guides = [p for p, refs in docs_by_id.items() if ref in refs]
        if ref in FALLBACK and not guides:
            guides = [Path(FALLBACK[ref])]
        if not guides:
            raise ValueError("undocumented RC4 reference: " + ref)
        note = CONTEXT_ONLY.get(ref, "Bounded behavior or interpretation witness; see linked scope and examples.")
        out.append(f"| {ref} | {', '.join(map(link, sources))} | {note} {'; '.join(map(link, guides))} |")
    out += ["", "### Inherited classical registry and derivation paths", "",
            "The [coverage map](../PANINI_COVERAGE.md), [Pāṇinian foundations](../PANINI_FOUNDATIONS_054.md),",
            "[verbal derivation guide](../VERBAL_DERIVATION_056.md), [verbal expansion](../VERBAL_EXPANSION_057.md)",
            "and [verbal dependency guide](../VERBAL_058.md) document the inherited derivation paths.",
            "[Structured recognizers](../grammar/coverage065.json) check supplied premises rather than",
            "deriving those premises. [Sūtra registry](../grammar/sutra_registry.json) records sources,",
            "dependencies and individual implementation levels. The inventory below retains overlaps by",
            "registry so a recognizer cannot accidentally be counted as another executable derivation.", "",
            "| Registry | Identifier | Declared implementation / scope |", "|---|---|---|"]
    for path in ("grammar/sutra_registry.json", "grammar/coverage065.json"):
        for row in json.loads((ROOT / path).read_text())["rules"]:
            level = row.get("implementation", row.get("coverage"))
            out.append(f"| {link(path)} | {row['id']} | {level}: {row.get('scope',row.get('note'))} |")
    out += ["", "## Native SCL rules", "",
            "These rules are in SCL code; they are not claimed as historical sūtras. A standalone rule",
            "does not attest input truth, grants or signatures. Contrast counts refer to",
            "[explicit expected values](../validation_rc4/predicate_contrasts.py); call sites also have integration tests.", "",
            "### RC4 library: [source](../language/rc4_rules.scl)", "",
            "| Typed predicate | Decision it makes explicit | Contrast vectors |", "|---|---|---:|"]
    out += pred("language/rc4_rules.scl", DESCRIPTIONS, CASES)
    out += ["", "### Inherited RC3 library: [source](../language/rc3_rules.scl)", "",
            "| Typed predicate | Decision |", "|---|---|"]
    out += pred("language/rc3_rules.scl", RC3, None)
    out += ["", "## RC4 implementation file index", "",
            "These are the semantic components and their module descriptions, not additional sūtras.",
            "See the [code and schema map](RC4_CODE_MAP.md) for which review outputs enter which paths.", "",
            "| Source | Responsibility |", "|---|---|"]
    for path in paths:
        if path.suffix != ".py":
            continue
        desc = ast.get_docstring(ast.parse((ROOT / path).read_text()))
        if not desc:
            raise ValueError(f"add a top-level description to {path}")
        out.append(f"| {link(path)} | {desc.splitlines()[0].replace('|', '/')} |")
    out += ["", "## Workflow vocabulary", "",
            "See [workflow vocabulary](../RC4_WORKFLOW_VOCABULARY.md) for tests and sources.",
            "Only a supported typed route can proceed to review; no term provides authority.", "",
            "| Surface form | Concept | Force | Execution class |", "|---|---|---|---|"]
    for parts, row in analysis_profiles():
        out.append(f"| {' '.join(parts)} | {row['workflow_concept']} | {row['force']} | {row['execution_class']} |")
    out += ["", "| Noun or phrase | Sense | Support |", "|---|---|---|"]
    w = vocabulary()
    for row in w["nouns"]:
        mode = row["paradigm"] or "reference only"
        out.append(f"| [{row['lemma']}]({row['source']}) | {row['concept']}: {row['note']} | {mode} |")
    for row in w["phrases"]:
        out.append(f"| [{row['phrase']}]({row['source']}) | {row['concept']}: {row['note']} | illustrative only |")
    out += ["", "## Mathematics and computation vocabulary", "",
            "A native alias fixes a canonical operation in a single explicitly imported package.",
            "Two aliases for one operator are not two meanings. Reference-only words cannot dispatch.", "",
            "| Term | Concept | Import | Support |", "|---|---|---|---|"]
    for row in compute_vocabulary()["terms"]:
        out.append(f"| {row['term']} | {row['concept']} | {row['required_package'] or 'none'} | {row['status']} |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    result = render()
    if parser.parse_args().check:
        if DOC.read_text() != result:
            raise SystemExit("catalog is stale; rebuild with python -m validation_rc4.document_catalog")
    else:
        DOC.write_text(result)
