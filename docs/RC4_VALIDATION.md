# RC4 validation and package hygiene

## What each check means

| Check | What it establishes |
|---|---|
| Inherited RC3 verification | Reconstructs the pinned 476-file baseline. The original RC3 README and citation metadata are under `rc3_legacy/`. |
| Technical regression and runnable examples | Tests grammar, role handling, clarification, typed policy, isolated replay, and the documented review paths. |
| Controlled workflow contract | Requires 17/17 native CLI and boundary checks; includes exact interpretation, clarification, simulated grant enforcement and replay. See the [language contract](../RC4_LANGUAGE_CONTRACT.md). |
| Frozen prose development benchmark | 32 of 32 predefined primary interpretation targets met; no partial credit or actionable proposals. The passages and expected readings were exposed during development. Human adjudication and runtime evidence are in the separate benchmark evidence ZIP; this is not an independent test or a full-paragraph accuracy rate. |
| Separate new controls | Developer-authored contrasts, including when to abstain. Passing these does not establish unrestricted prose or authorize runtime actions. |
| Archive audit | Exact manifest membership and hashes, CRC during reads, portable names, no cache or environment entries, regular file types, inherited baseline hashes, nested ZIP member paths, and selected credential patterns. This is not a comprehensive security or privacy scan and does not constitute licensing or publication clearance. |

## Build and inspect a source ZIP

Run these commands from the extracted source root, with the runtime dependencies installed as in [Start here](../RC4_START_HERE.md):

    python -B verify_rc4.py --output ../rc4-verify
    python -B package_rc4.py build ../SCL_RC4_Source.zip
    python -B package_rc4.py audit ../SCL_RC4_Source.zip

Supply an output path outside the source tree and a filename that does not already exist. The builder uses only the listed source files, sorts paths and normalizes ZIP timestamps and permissions. The same content, Python/zlib build, and compression settings produce the same ZIP bytes. Regenerate `RC4_SHA256` when intentionally changing a source file; do not update baseline checksums to hide changes to inherited files. For exchange, share the ZIP SHA-256 separately from the archive; a self-contained manifest is an integrity check, not a digital signature.

The archive intentionally includes the RC3 research ZIP and associated historical evidence: the historical verifier requires those bytes. They are not runtime dependencies to open, execute, or redistribute separately. This full source package is therefore larger than a demo-only export. Keep generated verification output, caches, virtual environments, original prose-source downloads and private logs outside the distributable ZIP.

## Before publishing

Confirm licenses and third-party materials, the release label, citation metadata and known limitations. Report held-out evaluation separately to support any claims about prose generalization; it is not the controlled workflow release gate. The candidate used here has no public RC4 tag or DOI.
