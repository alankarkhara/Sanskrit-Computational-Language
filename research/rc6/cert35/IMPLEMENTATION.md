# CERT35 native batch — SCL research / Alankar Sukhdev Singh Khara
Development-only continuation of CERT34. Baseline 2,674/3,983 native IDs. 3,983/3,983 initial typed IDs; independent normative certification not established.

## Code scope
* angasya.rs: explicit bounded Vedic 7.1.103 optional r-vowel substitution on four bases, ahead of ordinary 7.1.100/102; preserves declined branch. No claim that every output is attested.
* krt/basic.rs: 7.2.26 study-sense unprefixed vrt + Ric + kta nipatana; exact form test. 3.3.97 source identification corrected from varttika to sutra for the existing prescribed stems.
* it_agama.rs: 7.2.69 explicit Vedic sani-collocation context: actual reduplicant/stem mutation and iw insertion for the san root. This handles a bounded morphological fragment of the source's collocation, not full sentence-level validation.
* angasya/guna_vrddhi.rs: 7.4.65 only the Vedic bhu yaN-luk imperative guna-blocking fragment, not the other seventeen listed forms.
* stritva.rs: 7.3.45 marks the actual ittva prohibition for a yad/tad-derived ka ending; previously unlabeled. Credit only if verified.
* atidesha.rs: 1.2.6 named-root kit precedence corrected.
* atmanepada.rs: 1.3.49 explicit anu + vad intransitive human speech, 1.3.73 explicit agent-directed benefit; the older vi+pra optional branch belongs to 1.3.50. Existing unspecified requests preserve optional behavior.
* dhatu_karya.rs: typed gati entries for puras, astam and acCa (1.4.67–69 in selected edition). Request of GatiKind::Pada explicitly asserts the relevant semantic reading; acCa limited to gam/vad.
* taddhita/pragdivyatiya.rs: distinguish 4.2.68/69/70 and 4.3.90 via independently supplied context instead of unreachable sequential affix calls. Generic Caturarthika and AsyaNivasa requests preserve their old default route. No implication that a lexical surface uniquely identifies the meaning.
* vyakarana.rs and scl-cert-runner: explicit additive contexts, with mode restrictions. Single scoped context only; caller must supply the required meaning. Clause/sentence inference remains outside this batch.

## Sources
Source-backed scope follows the Kashika explanations at https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/ (rule-specific path chapter/rule.htm). Edition numbering follows the project's existing 3983-rule register and Kashika heading, not shifted first-vritti labels on some pages. Source examples were also checked against the existing attributed Kashika fixtures where available. No additional corpus is redistributed. Existing license and attribution are retained.

## Evidence gate
Run cargo test --locked -p scl-cert-runner --test cert35 -- --test-threads=1 --nocapture. A probe reports each fixed expected surface or intermediate term, actual native rule step, and where specified an explicit negative comparison. Probe failure is reported as unresolved, not treated as a passing rule. A group test passing indicates diagnostics executed, not that all candidates passed. Prior CI retains CERT34, CERT33, RC5/RC6 and CERT24/25 checks. 7.2.32 still needs exact scope of the negative compound and plural; do not mark closed merely from a root-level derivation.

## Follow-up integration
The second native commit scopes 7.2.32 to the explicitly structured plural naY + pari-hvf-kta compound in chandas, propagating an internal flag only while deriving the compound base. The CLI now rejects explicit context if no matching native operation is reached instead of returning unrelated ordinary outputs; optional accepted/declined branches are kept when a scoped operation is available. Additional source-scoped cases address 1.3.48/73, 4.1.108, 4.3.15 and 4.4.71/91/97; the latter are limited to the cited lexical relations. 7.3.45 now supports typed nyap yA/sA stems. For 4.1.16, bounded garga/vatsa gotra forms exercise 6.4.148/150 on the actual yaY term before NIp. The 7.4.38/39 downstream issues from CERT34 remain open.
