# Sanskrit Computational Language — RC6 research preview (CERT96)

**Pre-release, bounded research use only. Not fully certified or production-ready.**

Author: Alankar Sukhdev Singh Khara, Natural Philosophy Research Centre.
RC5 remains the established public research release. Its Git tag, release,
default branch and DOI are unchanged. The RC6 preview is separately scoped
to demonstrable functionality at the CERT96 development commit. It is not
the final RC6 release under CERT49.

## What is provided

- The 22 RC5 public interfaces are retained as the same callable objects.
  Existing mathematics, bounded transactional fixture execution, and
  clarification interfaces retain their original semantics.
- Unrestricted valid Unicode English intake; a new unified gateway attempts
  applicable clause, sentence, paragraph and workflow review. Whole-source
  promotion requires replay verification. Unsupported input passes unchanged
  to the inherited ordinary callback, with original RC5 annotations/context.
- Pāṇinian native and source-provenance research, registered Alankar rules,
  and bounded grammatical construction reviews. These are not universal
  natural-language parsing or full normative grammatical certification.
- SCL-CW1 and opt-in SCL-CW2: scoped typed inventory, object identity/version,
  explicit actor and recipient, local and whole-workflow approvals, negative
  instructions, explicit dependencies, prior numbered-step reference,
  absolute and explicit local-calendar deadlines with pinned tzdata.
  Competing readings, absent evidence and conflicts remain uncompiled.
  Review wire is not permission, a Sanskrit translation, or an execution plan.

## Evidence (unchanged denominators)

| Measurement | Scope |
|---|---|
| Pāṇinian initial execution evidence | 3,983/3,983; not independent normative rule certification |
| Alankar entries | 172 registered, not all independently certified |
| RC5 APIs | 22/22 preserved |
| Historical native inflection parity | 4,243/4,243, including empty/rejected outcomes |
| CERT87 | raw 155/197; source-scoped accounting 197/197 |
| Vedic | strict 1,430/1,613, 183 nonmatches; diagnostic 1,612/1,613 is not strict success |
| Forced Kāśikā | 47 failed in raw forced replay; not zero |
| Enabled Kāśikā | 81 ignored, exceeding historical ignored baseline 78 |
| Prior workplace benchmark | registered 3/40 full conversions; raw 0/40; exact original fallback 77/77 across paired settings |
| CERT95 controls | 12/30 complete reviews, 6 clarification, 12 unsupported, 18/18 exact fallback |
| CERT96 controls | 16/34 complete reviews, 6 clarification, 12 unsupported, 18/18 exact fallback |

Two frozen developer-authored sets, not independent user samples. No
live-model inference or independently adjudicated outcomes under those
sets. No claim of universal accuracy or statistically proven real-world
ambiguity reduction. A green development CI does not pass CERT49.

## Strict release gate disclosure

| CERT49 gate | Preview evidence / outstanding obligation |
|---|---|
| RG01 RC5 compatibility | CI and exact API identity verified |
| RG02 native/Python regression | enabled tests pass; strict historical ignored scope expanded 78 to 81, unresolved |
| RG03 forced grammar and Vedic closure | 47 forced Kāśikā failures, three forced Vedic group failures and 183 strict Vedic nonmatches; independent review missing |
| RG04 initial evidence/provenance | initial evidence registered, independent verification missing |
| RG05 independent normative rules | independent scholar review of all 3,983 IDs outstanding |
| RG06 native integration | raw bridge gaps and independent interaction/reading review outstanding |
| RG07 bilingual coverage | independent Sanskrit/English adjudication outstanding |
| RG08 prose/document/workflow | bounded examples and fallback verified, independent end-to-end evidence outstanding |
| RG09 ambiguity and handoff safety | deterministic controls passed, independent safety assessment outstanding |
| RG10 40 workplace requests | original replay unchanged, independent adjudication missing |
| RG11 1,000-point experiment | preregistered independently adjudicated comparison not completed |
| RG12 restoration and owner authority | owner explicitly authorized this scoped preview, not final CERT49 certification or signed reviewer evidence |

The project-wide third-party provenance and licensing audit remains open.
The preview tag references already publicly accessible development source;
no private workplace bundle or additional external dataset is attached.
Project-owned code is under Apache-2.0; upstream components retain their
respective terms. See the preserved third-party notices and native licenses.

## Reproduction

Checkout the exact preview tag (not main):

```sh
git clone --branch v1.0.0-rc.6-research-preview --depth 1 https://github.com/alankarkhara/Sanskrit-Computational-Language.git scl-rc6-preview
cd scl-rc6-preview
python -m venv .venv
# activate virtual environment
python -m pip install -r requirements-rc5.txt vidyut==0.4.0
PYTHONTZPATH='' python -B -m unittest rc6.test_cert94 rc6.test_cert95 rc6.test_cert96 -v
cargo build --locked --manifest-path rc6-native/Cargo.toml -p scl-cert-runner --bins
```

The historical root RC5 README and public source manifests are retained
intact; entry points for this preview are [RC6 documentation](README.md),
[preview publication policy](../../research/rc6/cert96/preview-policy.json),
[workflow controls](../../research/rc6/cert96/README.md), and
[the unchanged strict contract](RC6_RELEASE_GATES.md). 
