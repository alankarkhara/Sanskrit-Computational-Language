# Experimental v1.0-rc1 wire contract

The code `core080/wire100.py` defines the operative implementation; this document is explanatory and is **not a stable cross-vendor standard**.

- A frame is one canonical UTF-8 JSON object with **exactly** `version`, `session`, `sequence`, `sender`, `kind`, and `payload` keys.
- `version` must equal `1.0-rc1`; `sequence` starts at zero and increments separately for each `(session, sender)` in the current receiver state.
- Allowed kinds: `request`, `clarify`, `answer`, `propose`, `approve`, `reject`, `result`, `error`.
- `payload` is a JSON object. Duplicate JSON keys, unknown/extra frame keys, nonfinite numbers, invalid version, and oversize frames are rejected.
- Canonical encoding: UTF-8; sorted object keys; compact separators; preserved Unicode; nonfinite numbers rejected. Maximum frame size: 65,536 bytes.
- The receiver's order state is in-memory, so restarting a receiver or using multiple receivers requires separate protections.
- **Security rule:** semantic task approval requires an independently trusted authorization mechanism. A model-authored `approve` frame **must never trigger execution**.

### Interoperability maturity

No version-negotiation scheme, stable backwards-compatibility promise, signed identity, cross-implementation conformance test suite, or fully specified Sanskrit-native semantic correspondence is certified for v1.0.
