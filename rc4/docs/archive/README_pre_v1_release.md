## v0.6.6 evidence and provenance extension

See [EVIDENCE_INTEGRATION_066.md](EVIDENCE_INTEGRATION_066.md) for the verified bounded integration and remaining gaps. The v0.6.5 baseline is preserved.

# SCL v0.6 — Rule Execution Architecture

Read `RULE_EXECUTION_060.md` for scope and verification limitations.

# SCL v0.5-alpha — Nominal Morphology

This is an **additive** evolution of v0.4.5, retaining the compiler, proof modules and legacy examples. The new `morphology` Python package supports ambiguity-preserving Sanskrit noun analysis, form generation and traceable table-derived steps. See `MORPHOLOGY_SPEC.md`.

Run `python -m unittest discover -s tests -v`, `python scl.py examples/morphology_alpha.scl`, or `python -m morphology.cli analyze rāmābhyām`.

## v0.5-beta contextual grammar
See `GRAMMAR_BETA.md`. Run `python scl.py examples/karaka_context_beta.scl`. New Python API: `from grammar import ContextEngine`. This is a finite predicate-frame model, not full Pāṇinian grammar.


## v0.5 stable candidate
See `GRAMMAR_STABLE.md`. New independent `grammar_cli.py` does not modify legacy execution.

## v0.5.3 Pāṇinian coverage and bounded generative derivations
See `PANINI_COVERAGE.md`. Registry: `grammar/sutra_registry.json`; generator: `grammar/derivation.py`; CLI: `python derivation_cli.py dadhi indraḥ`. Existing compiler is unchanged.

## v0.5.4 bounded Pāṇinian foundations
See `PANINI_FOUNDATIONS_054.md`. Additive APIs in `grammar/foundations.py` and `grammar_cli_054.py` do not change the legacy compiler defaults.

## v0.5.5 typed state
See `TYPED_DERIVATION_055.md`. Run `python typed_derivation_cli.py paṭh tip`.


## v0.5.6 restricted authentic verbal pipeline

Run `python verbal_cli.py paṭh`; see `VERBAL_DERIVATION_056.md`. Earlier interfaces remain available.

## v0.5.8 addendum: Nine-cell laṭ parasmaipada engine

See `VERBAL_058.md` and `grammar/verbal_058.py`. Example: `python verbal_058_cli.py gam --person 3 --number pl` prints a complete JSON derivation certificate for `gacchanti`. Verification is `python verbal_058_cli.py --verify certificate.json`. This is deliberately additive; older verbal generators retain their legacy scopes.


## v0.5.9 addition
See RULE_VISIBILITY_059.md. `python verbal_059_cli.py bhū --person 3 --number pl`.

## 0.6.1 additive milestone

See `STRUCTURED_RULES_061.md`. Run `python structured_cli.py dadhi indraḥ` to generate a source-traceable restricted sandhi certificate. The original SCL interpreter and v0.6 module have not been changed.

## v0.6.2 typed conditional extension

Additive module: `grammar/typed_conditional.py`; command: `python typed_conditional_cli.py --conflict`. See `TYPED_CONDITIONAL_062.md`. Original SCL compiler, compatibility and prior grammar modules remain available. This bounded finite-domain tool does not prove full Pāṇinian correctness or confluence.

## v0.6.3 additive release

`grammar/sorted_execution.py`: many-sorted unification with occurs check, checked substitution and rewrite preservation, finite-domain conditional critical pairs, limited sourced sandhi and verbal applicability models.

`grammar/chain063.py` + `chain063_cli.py`: source-to-IR and grammatical rule-decision integrity chain. For sample use:

```sh
python chain063_cli.py examples/namaste.scl > chain063.json
python chain063_cli.py examples/namaste.scl --verify chain063.json
python -m unittest discover -s tests -q
```

Read `SORTED_CERTIFICATION_063.md` for limits and proof arguments.


## v0.6.5 incremental module
See `RULE_KERNEL_065.md` for the 36 new bounded recognition subcases and precise acceptance boundary.
