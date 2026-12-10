# Provenance, licensing and public-release constraints

Project-selected license for project-owned SCL source is Apache-2.0 (`LICENSE`, `docs/LICENSING.md`). Third-party assets and corpus terms are separate. `THIRD_PARTY_NOTICES.md` explicitly leaves repository-wide provenance/ownership review open. The identified three-sentence Sanskrit UD UFAL excerpt in `external/ufal_published_excerpt_076.conllu` is CC BY-SA 4.0, not automatically Apache-licensed; preserve original source-line comments, attribution and license. The existing notice names contributors Puneet Dwivedi, Daniel Zeman and Erica Biagetti and links its source. The [dependency inventory](DEPENDENCY_PROVENANCE.csv) records installed package metadata and optional backend requirements, not independent rights clearance or a complete software bill of materials. Optional model weights are not bundled in the new packaging cycle; their licensing must be verified separately.

Before public push: review all historical research files, generated assets, corpus excerpts, source extracts, datasets, model outputs and third-party notices; check for confidential material, private reviewer records and real credentials, confirm copyright/patent/ownership permission and preserve applicable licenses. Known fictional test keys are public test artifacts, not secrets, but still label them and prohibit real use. No legal counsel, full secret scan or exhaustive rights review was performed in this cycle. This is a private staging candidate; the maintainer must clear the publication gate before publicly distributing it. This document describes the scope of the local provenance review; it is not a record of GitHub actions.

Existing historical files are retained for reproducibility. The new release-facing metadata is separate from preserved original RC4 metadata. Any redaction/removal for a public source distribution requires a new manifest and re-verification, not a quiet edit to a frozen archive.

## Proposed corpus exclusion

Both copies of the UFAL excerpt and their result records are omitted, along with both historical omnibus archives containing nested copies. The separately distributed historical records and their licenses are unchanged; see [the exclusion register](PUBLIC_SOURCE_EXCLUSIONS.json) for exact paths and original digests. This is a targeted corpus removal, not general provenance clearance.

## Evidence retained privately

New raw verification captures and the private coordination protocol are not part of this review branch. The [evidence exclusion register](PUBLIC_EVIDENCE_EXCLUSIONS.json) records exclusively newly staged paths, not changes to any published release or tag. The public [30-case experiment report](experiments/ambiguity-resolution-30.md), plot and scored outcome table contain no raw chats or private answer keys. The original research evidence remains archived separately.
