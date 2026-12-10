# SCL v1.0.0-rc.3 give-and-read interface

For the complete release, native language rules, extended workflows and verification gate, start with [RC3_START_HERE.md](RC3_START_HERE.md).

The public API in core080.rc3 runs a bounded Sanskrit give-and-read sequence in a fresh synthetic mailbox. Call submit with the source, local document registry and task ID. An ambiguous reference returns a clarification. Compile the selected plan with core080.sequence104.compile_sequence and obtain four signatures from the owner and policy authority, as demonstrated in validation_rc3/reproduce.py. Pass the signatures and trusted context to submit. To report an observed outcome, call verified_report with the saved record and the externally pinned owner keys, authority, registry, policy, task ID, source and choice. Each invocation is isolated. The record contains document text and is intended for trusted reviewers.

## Reproduction
From the repository root run the following commands. Choose a new output directory for each validation run.

    python -m pip install -r requirements-rc2.txt
    sha256sum -c RC3_SHA256
    python -W error::ResourceWarning -m unittest discover -s tests -q
    python validation_rc3/inherited.py
    python validation_rc3/reproduce.py /tmp/rc3-results

The runner stores per-case observations, independently specified expected outcomes, replay transcripts, property counts and counterexamples. Its deterministic signing keys are public test fixtures. Model predictions and fresh human annotation are separate experiments.

## English clarification
Call submit with language="en". A supported request has a giving clause followed by a reading clause. For example:

    from core080.rc3 import submit
    docs = {"letterA": "Identical letter.", "letterB": "Identical letter."}
    request = "Give the letter to Rama, then read it."
    answers = []
    while True:
        review = submit(request, docs, "delivery", language="en", answers=answers)
        if review["state"] != "clarifying":
            break
        print(review.get("feedback", ""), review.get("reason", ""), review["question"])
        print(review.get("candidates", review.get("document_ids", [])), review.get("sutra", ""))
        value = input("Answer, /revise or /cancel: ")
        if value == "/revise":
            answers.append(("request", input("Replacement instruction: ")))
        elif value == "/cancel":
            answers.append(("cancel", "cancel"))
        else:
            answers.append((review["field"], value))
    print(review["state"], review.get("bindings", {}))

Use Rama and Sita as participant names. Give an exact case-sensitive document ID, or use “the letter”. The second clause can name the reader, say “the recipient reads it”, or leave the reader open with “then read it”. Personal pronouns prompt for an explicit person. “It” in the reading clause denotes the given letter in this fragment. Other operations and incompatible role assignments prompt for an explicit replacement request. A replacement clears prior selections and preserves the original request and turns for signed review. Users may cancel at any question. A wrong candidate keeps the same question open. The native compiler checks the resolved roles and object ID before the plan reaches approval. Clarification questions and registry choices are SCL engineering decisions informed by the kāraka roles recorded in grammar/sentence.py.

A resolved review includes its native plan. For execution, supply the usual four signatures plus english_review = sign(owner, ["English review", review]). For verified_report, pass the original English, language="en", the same ordered answers and trusted execution context. The tests in tests/test_english_rc3.py demonstrate both outcomes.
