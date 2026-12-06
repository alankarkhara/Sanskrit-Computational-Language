"""Review-only adapter. All public input is data, never Python or SCL source code."""
import json
from pathlib import Path

from core080.english_prose_rc4 import translate
from core080.workflow_clarification_rc4 import confirm, dialogue

OPERATIONS = {"observe": "read", "share": "give", "transfer": "transfer"}
SNAPSHOT = Path(__file__).resolve().parent / "rc4_examples/snapshot.json"

def analyze(payload_json):
    req = json.loads(payload_json)
    source, answers, fingerprint = req["source"], req.get("answers", []), req.get("confirmDigest")
    if not isinstance(source, str) or not source.strip() or len(source) > 4096:
        raise ValueError("Enter between 1 and 4,096 characters of English workflow text.")
    if not isinstance(answers, list) or len(answers) > 32:
        raise ValueError("Too many clarification answers; start a fresh check.")
    result = dialogue(source, operations=OPERATIONS, answers=answers)
    output = {k: result[k] for k in ("status", "remaining_meanings", "question", "dialogue_digest", "conflicts") if k in result}
    # Code and rule provenance are offered, not execution capabilities.
    output["details"] = {k: result[k] for k in ("schema", "history", "translation_digest", "authority_inferred", "executable_candidates")}
    report = translate(source, operations=OPERATIONS)
    if report.get("code"):
        output["details"]["source_diagnostic"] = report["code"]
    if not answers and output["status"] == "clarification_required":
        output["candidates"] = [{"label": k, "native": v["native"]} for k,v in report["candidates"].items()]
    if result["status"] == "confirm_interpretation":
        output["selectedNative"] = report["candidates"][result["reading"]]["native"]
    if fingerprint is not None:
        if output["status"] != "confirm_interpretation" or fingerprint != result["dialogue_digest"]:
            raise ValueError("The text or choices changed. Confirm the current interpretation first.")
        try:
            review = confirm(source, json.loads(SNAPSHOT.read_text(encoding="utf-8")),
                             dialogue_digest=fingerprint, operations=OPERATIONS, answers=answers)["workflow"]["review"]
            output["review"] = {k: review[k] for k in ("state","steps","clarifications") if k in review}
        except ValueError as exc:
            output["review"] = {"state": "not_ready", "reason": str(exc)}
    return json.dumps(output, ensure_ascii=False)
