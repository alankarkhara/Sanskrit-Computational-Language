# E003 live two-model pilot (current release)

Use `SCL_RC2_E003_Colab.ipynb` and the **original** `SCL_RC2_E003_Source.zip` release assets. The notebook verifies the exact original archive hash; do not substitute the documentation-updated publication tree. Enable a GPU, run the cell, upload the original source ZIP, answer the optional clarification and approve only the displayed synthetic contracts. Export `SCL_E003_Results.zip`.

E003 uses `run_e003_colab.py` and `semantic102.py`; see `../E003_REVISION.md` and `../publication/E003_RELEASE_EVIDENCE.md`. The previous E002 runner and its instructions below are retained as historical material.

---

# E002 live two-model pilot

Run `SCL_RC2_E002_Colab.ipynb` supplied alongside this archive on a fresh T4 GPU runtime. Upload the RC2 source ZIP when prompted. The notebook verifies the source archive hash, installs dependencies, runs the inherited and RC2 gates, then executes this script. Answer the optional T03 clarification with `doc42` or `doc43`. Review the displayed synthetic contracts and type `APPROVE` only to approve those exact reviews. Download `SCL_E002_Results.zip`. No actual external effects are supported.

The declared ingress grammar is case-sensitive and closed: `Count <tokens> in [document ]<id>[ without modifying it][.]`, `Count <tokens> in my document[.]`, or `Count <tokens> in either <id> or <id>[.]`. Here `<tokens>` is `tokens`, `the tokens`, or `whitespace-separated tokens`, and `<id>` is an exact registered identifier. These controlled expressions always denote whitespace-separated counting. Ambiguous object selection requires explicit owner clarification; unsupported inputs are rejected. The source grammar is not a general English or Sanskrit parser. Native SCL dialogue is constructed and replayed only for recognized tasks. The ten reused E001 scenarios are a smoke test, not a held-out benchmark.

Model selections are finite choices (restricted logits for single-token labels), not unrestricted JSON generation. Both models see the unchanged request; the receiver does not see the originator's selected label. Gold labels are not passed to models or the deterministic gate. Scores include raw selections, false proposals, gate decisions, and independently verified executions. A clarification follow-up is separate from the ten matched scenarios. The notebook uses synthetic documents, local ephemeral trust keys, in-memory replay protection and no authenticated model identities.
