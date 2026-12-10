# RC4 mathematics and computation packages

This revision adds two explicitly imported packages to the same unpublished RC4 research candidate. It keeps the prior workflow vocabulary and the published RC3 baseline unchanged. It does not claim unrestricted mathematical reasoning, a computer algebra system, or general-purpose operating-system access.

## Mathematics: gaṇita

- Exact integers and explicit rational (`bhinnam`) or decimal (`daśāṃśa "2.5"`) constructors; no implicit floating-point rounding.
- Arithmetic, division, powers, gcd, lcm, Euclidean remainder and exact comparisons.
- Vector dot products, matrix multiplication, determinants, and exact linear solves for square nonsingular systems.
- Exact mean and median on finite samples.

## Computation: saṅgaṇana

- Bounded sequences: count, sort, index, slice, stable distinct, range and concatenate.
- Finite sets represented as homogeneous lists: union, intersection, difference and membership with deterministic output ordering.
- Strict Boolean not/and/or/xor. Native yadi branching and reusable nonrecursive pure functions with lexically bound parameters and immutable names.

Numeric parameters in the native block are exact, with a 256-bit magnitude limit per integer/rational component. Vector and sample operations accept up to 64 values; matrices up to 8×8. Sequence operations accept up to 256 flat homogeneous scalars, and their tighter text or numeric bounds can reject otherwise well-formed values. Indices are zero-based; slice/range stop is exclusive. A singular solve, division by zero, bad type, oversized value, unsupported import, or undeclared function is explicitly rejected. There are no hidden conversions between Boolean and number, no implicit rounding, no recursion and no network/filesystem operation in an SCL expression.

## Vocabulary as runnable names

The same registry documents each Sanskrit term, its English concept, source, and status. Handles such as yoga (add), guṇana (multiply), bhāgahāra (divide), śeṣa (Euclidean remainder), kramīkaraṇa (sort), and samūhasaṃyoga (set union) dispatch to actual operators. Reference-only concepts, including derivative and proof, cannot be called. Sanskrit mathematical and lexical evidence informs the labels; modern programming constructs and exact effect semantics are SCL extensions, not ancient software meanings.

    python -m core080.math_compute_rc4 vocabulary
    python -m core080.math_compute_rc4 run rc4_examples/math_compute.scl
    python -m core080.math_compute_rc4 certify rc4_examples/math_compute.scl > /tmp/rc4-computation.json
    python -m core080.math_compute_rc4 verify rc4_examples/math_compute.scl /tmp/rc4-computation.json

The sample evaluates 1/3 + 1/6 = 1/2 exactly, uses a named square function, multiplies matrices, solves a linear system with rational answers, computes a median, forms a union, and branches on an exact comparison. It also checks the equality of 0.1 + 0.2 and 0.3. The certificate binds the exact source and the implementation and vocabulary digests; verification reruns the bounded block and compares evidence. It is a computation receipt, not a proof of arbitrary mathematics and not authorization to act.

For the cited lexemes see the bundled registry and [Monier-Williams](https://sanskrit-lexicon.github.io/MWS/). The exact set and sequence contracts, numeric bounds and operation names are project definitions.

## Historical worked example

    python -m core080.math_compute_rc4 run rc4_examples/lilavati_13.scl

Bhāskara II's [Līlāvatī, verse 13 and its worked layout](https://titus.uni-frankfurt.de/texte/etcs/ind/aind/klskt/mathemat/bhasklil/bhask002.htm) lists 2, 5, 32, 193, 18, 10 and 100. The structured RC4 fixture checks their sum (360), the ordered subtraction 10,000 − 360 (9,640), and an additional signed-integer negative control with arguments reversed (−9,640). The input is a manually structured transcription using saṃkalita and vyavakalita, not an automatic parsing of the Sanskrit verse.
