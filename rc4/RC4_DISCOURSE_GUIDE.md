# RC4 punctuation, quotation, and focus

This bounded module preserves original Unicode text, punctuation, and explicit emphasis before workflow lowering. It is not a general multilingual translator, sentence segmenter, or speech recognizer.

| Source profile | Implemented surface behavior |
|---|---|
| English (`en`) | Selected punctuation and existing workflow grammar; exact actor/object placement of *only*; some polite questions such as “Could you read …?” enter review, not execution. |
| Hindi (`hi`) | Danda/double danda recorded; finite read directives with a registered object ID and an ISO timestamp. Two exact `केवल` constructions distinguish actor versus object restriction. |
| Sanskrit in Devanagari (`sa-Deva`) | Danda, double danda and avagraha recorded; a finite citation-form lookup feeds the existing Sanskrit case, person and mood analyzer. Two fixed `एव` examples label focus for review. No workflow action is inferred from grammatical person. |
| Arabic (`ar`) | Arabic question mark, comma, semicolon, and numeric separators recorded. A finite read template admits an exact registered object ID and ISO timestamp. A supported-looking `فقط` phrase with unresolved scope asks rather than lowering. |
| Chinese punctuation (`zh`) | Fullwidth terminal marks and punctuation recorded; no lexical translation. |

The Hindi and Arabic seeds deliberately use registered IDs and ISO clocks, not unrestricted everyday prose. Bare read directives require a separately supplied addressee ID. Source and normalized output are kept separately, with original character offsets and a fingerprint that changes if the input, scope or translation context changes. The workflow parser still checks participant and object identity against the trusted snapshot.

## Historical grammar versus new SCL rules

The designation of actor (`kartā`) and object (`karma`) draws on Aṣṭādhyāyī 1.4.54 and 1.4.49, respectively. The finite Sanskrit analyzer uses its existing inflection and case witnesses. The rules governing Unicode marks, focusing one argument, keeping quotations inert, recognizing supported polite requests, and asking about ambiguous emphasis are **SCL extensions**, not claims about additional rules in the Aṣṭādhyāyī.

- **avadhāraṇa — exclusive focus.** “Have only Sita read noteA” restricts who may observe noteA *within this paragraph*. “Have Sita read only noteA” restricts which object Sita may observe *within this paragraph*. The native review checks all scheduled observation steps, including synonymous catalog operations whose effect is `observe`. It conservatively rejects conflicting proposed steps even if a guard could later skip one. An exclusive marker is admitted only for one explicit actor and object in the anchor step. No global policy or grant is changed.
- **uddharaṇa — quotation.** Any recognized quotation withholds lowering in this version. A quoted instruction is data, even if it would otherwise look executable. Quoted punctuation is retained and marked as quoted.
- **praśna — question.** Ordinary questions are review-only. The existing English grammar admits a small exact class of polite questions as requests subject to separate review and approval.
- **viśeṣa — prominence / emphasis.** Visible emphasis and explicitly supplied source spans are retained. A styled word is not an exclusive restriction. The current module asks what the emphasis means instead of choosing a reading. All-capital identifiers are still exact identifiers, not automatically emphasis. The module does not infer spoken stress from text; an optional caller supplies spans explicitly.

The native SCL rule `may_lower_discourse` checks the quote/question/unresolved boundary, and `exclusive_focus_allows` checks the restricted observation domain. Plain English workflow parsing is available separately; use the discourse entry point for mark evidence.

## Run

```sh
python -m core080.discourse_surface_rc4 rc4_examples/discourse_hindi_focus.txt --profile hi
python -m core080.discourse_surface_rc4 rc4_examples/discourse_arabic_quote.txt --profile ar
```

The first command proposes a controlled-SCL reading with `(avadhāraṇa actor)`. The second emits a quotation report with no candidates. To review an available reading, repeat the command with `--select reading1 --review-digest YOUR_REVIEWED_DIGEST --snapshot rc4_examples/snapshot.json`. No execution is exposed by the discourse CLI. Even a selected reading is not permission to act. The existing signed simulator enforces custody and grants independently.

Sources: [Pāṇini, Aṣṭādhyāyī](https://samagra.sanskritlibrary.org/grammatical/data/panini.html); [Unicode Text Segmentation](https://www.unicode.org/reports/tr29/). The punctuation tables here are an explicitly limited product profile, not a conformance claim.
