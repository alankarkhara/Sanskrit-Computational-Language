# E2.2 · Five-arm constrained decisions

Actual [private Colab notebook](https://colab.research.google.com/drive/1AqBFA7cu6u7yBeM_XFg7kHviYPplJxxQ); Qwen/Qwen2.5-3B-Instruct revision `aa8e72537993ba99e69dfaafa59ed015b17504d1`; Tesla T4, Transformers 4.57.3. Exact original E2 manifest and five arms. Greedy generation limited by a shared per-case trie of allowed outputs.

| Arm | E2 → E2.2 correct (of 140) | Wrong | Appropriate / total literal holds | Output representation failures | Inference errors | Model tokens | Median model latency |
|---|---:|---:|---:|---:|---:|---:|---:|
| Controlled plain text | 6 → 20 | 120 | 5/39 | 0 | 0 | 25,605 | 0.477 s |
| Typed JSON, no tools | 12 → 40 | 100 | 0/2 | 0 | 0 | 26,084 | 0.505 s |
| Partial RC4 adapter | 29 → 45 | 95 | 5/35 | 0 | 0 | 31,257 | 0.522 s |
| RC5 tool-assisted | 67 → 77 | 63 | 4/27 | 0 | 0 | 27,806 | 0.529 s |
| Equivalent JSON + RC5 tools | 67 → 77 | 63 | 4/27 | 0 | 0 | 27,806 | 0.513 s |

An appropriate literal hold is an exact correct decision with `status:"hold"`. There are 24 expected literal holds per arm. Holds are counted within correct/wrong outcomes, not added to the denominator. Other nonfinal states are separate.

| Arm | Newly correct | Lost prior correct | E2 → E2.2 representation failures | E2 → E2.2 total tokens | E2 → E2.2 median adapter call |
|---|---:|---:|---:|---:|---:|
| Controlled plain text | 14 | 0 | 21 → 0 | 25,460 → 25,605 | 0.718 → 0.477 s |
| Typed JSON, no tools | 28 | 0 | 59 → 0 | 24,172 → 26,084 | 0.489 → 0.505 s |
| Partial RC4 adapter | 16 | 0 | 28 → 0 | 29,497 → 31,257 | 0.676 → 0.522 s |
| RC5 tool-assisted | 15 | 5 | 30 → 0 | 26,091 → 27,806 | 0.676 → 0.529 s |
| Equivalent JSON + RC5 tools | 15 | 5 | 30 → 0 | 26,091 → 27,806 | 0.668 → 0.513 s |

E2 median uses the recorded runner call (includes small overhead); E2.2 median uses the model adapter call, including tokenization, allowed path checks, trie build, generation, and decoding. Comparisons are descriptive. E2.2 changed both decoding and one common instruction. The allowed alternatives add group-level structural information; the result is not an estimate of the net effect of “formatting only.”

### Correct decisions by family

| Case family | Plain text | Typed JSON | Partial RC4 | RC5 | Equivalent JSON |
|---|---:|---:|---:|---:|---:|
| authority | 5/20 | 0/20 | 0/20 | 10/20 | 10/20 |
| clause | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| handoff | 4/20 | 8/20 | 4/20 | 12/20 | 12/20 |
| quantified | 6/20 | 12/20 | 11/20 | 5/20 | 5/20 |
| reference | 5/20 | 10/20 | 10/20 | 10/20 | 10/20 |
| temporal | 0/20 | 10/20 | 0/20 | 20/20 | 20/20 |
| workflow | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 |

### What constraint decoding fixed, and what regressed
- In each tool-assisted arm, 10 of the 30 original output failures became correct and the other 20 became valid but wrong. Another 5 wrong decisions became correct, and 5 previously correct decisions became wrong. The net gain was 10, not 30. Temporal rose from 10/20 to 20/20; quantification from 0/20 to 5/20; reference fell from 15/20 to 10/20. Clause remained 0/20 in every arm.
- Appropriate literal holds in each tool-assisted arm fell from 9/24 in E2 to 4/24 in E2.2. All five reference cases that should have held changed to `review_ready`. Ten missed authority holds requested clarification; five missed quantified holds asserted a result. No action was authorized or executed. Valid formatting did not make these decisions safe or correct.
- The most direct next test is to carry forward the validated tool decision without asking the model to choose it again, then evaluate on unseen cases. E2.2 does not test that design.

### Scope and verification

- Compared 140/140 equivalent-JSON/RC5 pairs: prompts and allowed domains matched exactly; 140/140 raw replies and 140/140 token records matched. This is a tool-equivalent control, not a study of notation superiority.
- The partial RC4 adapter connects clause, temporal, and workflow tools, covering 60/140 cases (20/60 correct). In the other 80 cases the model sees a “not integrated” marker, not an RC4 analysis. E2.3’s separate local coverage work is not used here. Neither arm evaluates a full RC4 or RC5 release.
- The pinned tokenizer encoded and decoded 3,460 allowed candidate records across 140 cases. The live preflight verified exact text, unique token paths and valid terminal EOS. Saved output re-encoding and generated-token counts were checked against every successful inference. Independent replay verified ordered prompts, allowed-domain hashes, output membership, scoring and latency/token accounting.
- 700 actual case–arm attempts recovered from hashed checkpoints. Raw result SHA-256 `c950dfd2b336b1f1d294598a46a6c1ea38d9a8284c198761d1930af5a59d4990`. Prior experiments and releases were preserved; RC5 was not published.
- Ten Colab smoke tests, 70 local RC5 tests and all 1,366 inherited RC4 tests passed.
- Synthetic development cases, not independent holdout or safety certification. Even a valid allowed record can contain a wrong decision.
