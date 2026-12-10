# JSON comparison control

JSON is a serialization format, not a competing semantic theory. The equivalent JSON control serializes and deserializes the exact RC5 clarification record and calls the same validator. This intentionally tests semantic equivalence, not independent implementations or language-model performance. No native SCL wire-size comparison is made: RC5 records themselves are Python dictionaries serializable as JSON.

Run `python -B -m rc5.json_equivalence` from the release root. The 21 synthetic checks cover three abstract dependency labels and seven state changes. They are not new natural-language workflows or independent observations. The shared validator trusts the supplied evidence and dependency set.

For the four-arm trial, use a common model/version, identical source, evidence, clarification budget and downstream validator; allow typed JSON to express all SCL fields and constraints. Record actual request/response token counts, latency, correct usable plan rate, wrong plan rate, stale reuse, needless re-asking, unsupported cases and representation failures. Evaluate format-only and semantics-enabled contrasts separately. Add a schema-only JSON arm as a supplementary ablation, not as a replacement for equivalent typed JSON. Freeze cases and thresholds before tuning; count all failures. No claim of superiority without held-out evidence.
