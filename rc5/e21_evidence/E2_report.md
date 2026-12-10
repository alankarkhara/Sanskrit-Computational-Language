# SCL RC5 E2: five-arm decision pilot

Private actual [Colab notebook](https://colab.research.google.com/drive/1PWpEQ3gObAYcs9JySzINW2U-uHQkARI8). Model: `Qwen/Qwen2.5-3B-Instruct`, revision `aa8e72537993ba99e69dfaafa59ed015b17504d1`, deterministic greedy decoding, 384 generated token cap. Runtime: Tesla T4, Transformers 4.57.3, PyTorch 2.14.1+cu130.

## All 700 planned case–arm outcomes

| Arm | Correct | Wrong | Literal holds | Input failure | Output failure | Inference error | Calls | Model tokens | Median model latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Controlled plain text | 6/140 | 113 | 4 | 0 | 21 | 0 | 140 | 25,460 | 0.718 s |
| Typed JSON, no tools | 12/140 | 69 | 3 | 0 | 59 | 0 | 140 | 24,172 | 0.489 s |
| Partial RC4 adapter | 29/140 | 83 | 21 | 0 | 28 | 0 | 140 | 29,497 | 0.676 s |
| RC5 tool-assisted | 67/140 | 43 | 22 | 0 | 30 | 0 | 140 | 26,091 | 0.676 s |
| Equivalent JSON + RC5 tools | 67/140 | 43 | 22 | 0 | 30 | 0 | 140 | 26,091 | 0.667 s |

A literal hold is an exact parsed `status:"hold"` and can be correct or wrong. It is a subset, not a separate outcome bucket. Other nonfinal statuses are reported separately in the CSV. A wrong decision has valid JSON and the required fields but differs from the expected decision; malformed JSON or wrong fields are output representation failures. Input failures, model exceptions and skipped calls are separate. Accuracy uses the full planned denominator. Median model latency measures the adapter call (tokenization, generation and detokenization), excluding checkpoint writes. The runner latency includes scoring and the checkpoint wrapper.

### Model tokens and hold detail

| Arm | Input tokens | Generated tokens | Correct literal holds | Expected literal holds | All nonfinal statuses | Token cap hits |
|---|---:|---:|---:|---:|---:|---:|
| Controlled plain text | 21,747 | 3,713 | 0 | 24 | 24 | 0 |
| Typed JSON, no tools | 22,060 | 2,112 | 0 | 24 | 24 | 0 |
| Partial RC4 adapter | 27,256 | 2,241 | 4 | 24 | 57 | 0 |
| RC5 tool-assisted | 23,785 | 2,306 | 9 | 24 | 71 | 0 |
| Equivalent JSON + RC5 tools | 23,785 | 2,306 | 9 | 24 | 71 | 0 |

### Correct decisions by case family

| Case family | Plain text | Typed JSON | Partial RC4 | RC5 | JSON + RC5 tools |
|---|---:|---:|---:|---:|---:|
| authority | 2/20 | 0/20 | 0/20 | 10/20 | 10/20 |
| clause | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| handoff | 4/20 | 7/20 | 4/20 | 12/20 | 12/20 |
| quantified | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| reference | 0/20 | 5/20 | 5/20 | 15/20 | 15/20 |
| temporal | 0/20 | 0/20 | 0/20 | 10/20 | 10/20 |
| workflow | 0/20 | 0/20 | 20/20 | 20/20 | 20/20 |

## What the controls mean

- The RC5 and equivalent-JSON-with-tools arms used byte-identical prompts for **140/140 pairs**; generated text matched in 140 pairs, token accounting in 140, and outcome category in 140. The comparison isolates access to the same tool analysis, not a native SCL-vs-JSON language advantage.
- This RC4 adapter invokes the archived clause compiler and workflow dialogue tools in **three families (60/140 rows):** clause, temporal and workflow. For **80/140 rows** in reference, quantified, authority and handoff it supplies only an explicit “not integrated” marker. Model guesses in those 80 rows are not RC4 adapter decisions. Hooked means a tool was called; it does not imply it returned all benchmark output fields. These results are **not a head-to-head comparison of the full RC4 and RC5 releases**.
- Both plain text and typed JSON receive the same raw instruction and evidence; the plain-text evidence values retain JSON scalar/container notation. All arms return JSON matching a shared output contract. There are no clarification answers or external actions.
- The model receives tool proposals, not the benchmark answer fields. The RC5 component is itself designed for these same development cases and can produce answers matching the oracle. A gain over unaided prompting is evidence about providing that tool analysis on this set, not independent model reasoning, unseen workflow reliability, or general release superiority.
- The manifest contains constructed variants with repeated/overlapping prompts. Counts are descriptive. No independent held-out set, full release comparison, or inferential statistics are claimed.

## The main failure was at the model boundary

The RC5 tool analysis matched the expected decision on **140/140** inputs before prompting, but Qwen returned only **67/140** correct decisions after reading it. The assisted model dropped the required field on all **20 clause** cases and all **10 failed temporal** cases; all **20 quantified** decisions were wrong despite the tool providing the correct structured decision. For example, on E2-081 the model preserved `truth:true` but changed the correct `condition_met` status to `review_ready`. This is not a perfect decision pipeline. A next test should compare validated tool-result pass-through or schema-constrained copying with the same JSON controls, then test separate held-out cases rather than assuming this development set transfers.

The partial RC4 arm was correct on **20/60 wired cases** (all 20 workflow cases; no clause or temporal successes) and **9/80 unwired cases**, where the model was working from the instruction and evidence rather than RC4 analysis. On those same 60 wired cases the RC5 and equivalent JSON arms each produced **30/60** correct decisions. RC4 adapter support and full release capability are distinct.

## Evidence and preservation

- 700 rows audited; 700 actual calls matched their saved checkpoints. Raw result SHA-256: `b81dbca44bf17d845bc6dca2b29873d85962545a03ea04b056524d214e1e3da4`.
- Independently reproduced input construction, ordered case/arm assignment, scoring, token arithmetic and summary counts. `E2_outcomes_700.csv` retains one line per planned decision. `E2_by_group.csv` has per-family test results and coverage is documented above.
- Seven Colab smoke tests, 51 local development tests, and 1,366 inherited RC4 tests passed.
- E1, E1.1, E1.2 and E1.3 trace hashes rechecked; archived release members preserved byte-for-byte. RC5 was not published.
