# RC4 browser runtime, pinned and served by the SCL site

The lab loads a local copy of upstream [Pyodide v0.27.7](https://github.com/pyodide/pyodide/tree/0.27.7).
The source distribution is available at that tag. The byte-identical browser assets and
wheel packages in this directory are from the upstream
[versioned distribution](https://cdn.jsdelivr.net/pyodide/v0.27.7/full/).
The Pyodide license, CPython license and OpenSSL license accompany the binaries.
The other wheels include their upstream license files. The SHA256SUMS file records
the exact served assets. Wheel checksums were also checked against the upstream lock file.
The lab does not use OpenSSL for a network request or expose execution; the unmodified
RC4 source imports the library for its own signature modules.

The engine ZIP is built from the pinned SCL RC4 tag, a review-only adapter, and the
release's tzdata 2026.6. Rebuild or check it with
`python3.12 -B website_tools/build_rc4_lab_engine.py [--check]`.
User input is passed to a fixed Python function as data. It is not evaluated as a
program, sent to a third party, stored by the site, or passed to an execution endpoint.
