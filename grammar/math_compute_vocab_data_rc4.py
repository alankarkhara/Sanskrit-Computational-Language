"""Finite Sanskrit-inspired math/computation vocabulary.

Sources attest historical terms or the lexical basis of explicitly marked
modern SCL labels, not runtime syntax, type domains, or formal equivalence.
A record is not an implementation and never authorizes an action.
"""
from urllib.parse import quote

_LILAVATI = "https://tylergneill.github.io/gretil-mirror/gretil/1_sanskr/6_sastra/8_jyot/lilavatu.htm"
_MW = "https://gretil.sub.uni-goettingen.de/gretil/6_sres/2_dict/mwse_u.htm"


def _ref(base: str, text: str) -> str:
    return f"{base}#:~:text={quote(text, safe='')}"


def _entry(term, concept, domain, base, evidence, note):
    return {"term": term, "concept": concept, "domain": domain, "source": _ref(base, evidence), "note": note}


def _modern(term, concept, domain, evidence, note):
    return _entry(term, concept, domain, _MW, evidence, "Modern SCL label, not an attested historical technical equivalence. " + note)


VOCAB: list[dict[str, str]] = [
    _entry("yoga", "add", "math", _MW, "addition, sum, total",
           "Historical arithmetic sense includes the result as well as the operation; SCL selects addition."),
    _entry("saṃkalita", "add", "math", _LILAVATI, "atha saṃkalita-vyavakalite",
           "Isolated from the Līlāvatī's coordinated heading for addition and subtraction."),
    _entry("vyavakalita", "subtract", "math", _LILAVATI, "atha saṃkalita-vyavakalite",
           "Historical subtraction term; SCL uses argument order defined by the runtime."),
    _entry("vyavakalana", "subtract", "math", _MW, "separation, subtraction, deduction",
           "Dictionary-attested noun for subtraction; alias of the same SCL handle."),
    _entry("guṇana", "multiply", "math", _LILAVATI, "atha guṇana-prakāras",
           "Historical multiplication term, separately from the product."),
    _entry("bhāgahāra", "divide", "math", _LILAVATI, "atha bhāga-hāras",
           "Closed spelling of the edition's bhāga-hāra; exact division and zero behavior are runtime questions."),
    _entry("śeṣa", "modulo", "math", _MW, "remainder, that which remains or is left",
           "Historical remainder, here an SCL handle for a specified remainder operation, not an ancient signed-modulo convention."),
    _entry("apavarta", "gcd", "math", _LILAVATI, "apavartena vibhājitau",
           "Līlāvatī 243–244 uses the common divisor in reduction; SCL narrows the label to greatest common divisor."),
    _modern("laghutamasāmānyaguṇya", "lcm", "math", "guṇya mfn.",
            "Compositional handle for least common multiple; the source supports the multiplicand word, not the modern compound."),
    _modern("ghāta", "power", "math", "the product (of a sum in multiplication)",
            "Source means product of multiplication. SCL selects exponentiation for this handle, not the historical product sense."),
    _modern("binduguṇana", "dot", "math", "drop, globule, dot, spot",
            "Lexical basis bindu, point or dot, plus multiplication; not a classical vector-space claim."),
    _modern("mātṛkāguṇana", "matrix_multiply", "math", "mātṛkā",
            "Modern label based on mātṛkā and multiplication; row/column semantics come from the runtime."),
    _modern("niścāyaka", "determinant", "math", "ascertains and determines, determining, decisive",
            "Lexical basis is a determining/deciding word; no historical determinant claim."),
    _entry("madhya", "mean", "math", _MW, "the middle term or the mean of progression",
           "Historical progression sense; SCL may define a particular mean for admitted values."),
    _modern("madhyabhāga", "median", "math", "the middle term or the mean of progression",
            "Literally motivated by the middle; tie handling and ordering are modern rules."),
    _modern("raikhikasamīkaraṇasamādhāna", "solve_linear", "math", "samīkaraṇa",
            "Compositional linear-equation-solving label; not a claim that the lexical source describes the SCL solver."),
    _entry("karaṇasūtra", "algorithm", "compute", _LILAVATI, "guṇane karaṇa-sūtram",
           "Procedural rule verse for a computation; historical analogue, not a runtime operation or formal general algorithm definition."),
    _modern("cararāśi", "variable", "compute", "a sum or the figure or figures put down for an operation",
            "Mutable/varying quantity as a lexical analogy; a programming variable is a reference concept here."),
    _entry("upapatti", "proof", "math", _LILAVATI, "phala-upapattis darśanīyā",
           "The text calls for showing justification of a result; not a certificate or general proof checker."),
    _modern("avakalaja", "derivative", "math", "separation, subtraction, deduction",
            "Reference-only calculus label. The historical comparison is subtraction terminology, not evidence of differential calculus."),
    _entry("saṃkhyā", "sequence_count", "compute", _MW, "reckoning or summing up, numeration",
           "Historical counting term; SCL narrows it to the number of elements in a sequence."),
    _modern("kramīkaraṇa", "sequence_sort", "compute", "regular succession",
            "Order-making, not a particular sorting algorithm or order."),
    _modern("kramapada", "sequence_index", "compute", "regular succession",
            "Compositional label for a position in a sequence; runtime specifies indexing."),
    _modern("kramakhaṇḍa", "sequence_slice", "compute", "regular succession",
            "Segment of a sequence; not a historical programming operation."),
    _modern("punaruktavarjana", "sequence_distinct", "compute", "punarukta",
            "Omission of repetition; identity and output order are runtime choices."),
    _modern("saṃkhyākrama", "sequence_range", "compute", "reckoning or summing up, numeration",
            "Numeric succession; endpoint and step rules come from SCL."),
    _modern("kramasaṃyojana", "sequence_concat", "compute", "conjunction, combination, connection",
            "Joining sequences, not union of sets."),
    _modern("samūhasaṃyoga", "set_union", "compute", "conjunction, combination, connection",
            "Collection joining adapted to exactly the runtime's set union."),
    _modern("samūhasāmānya", "set_intersection", "compute", "sāmānya",
            "What is shared by groups, adapted to set intersection."),
    _modern("samūhāntara", "set_difference", "compute", "difference, remainder",
            "Uses a difference word, with asymmetric operand order fixed by the runtime."),
    _modern("samūhasadasyatā", "set_contains", "compute", "sadasya",
            "Membership as a set predicate, not membership of a historical assembly."),
    _modern("na", "bool_not", "compute", "a particle of negation",
            "Attested negation particle selected as a Boolean operation handle."),
    _modern("ca", "bool_and", "compute", "and, both, also, moreover",
            "Attested conjunction particle does not by itself implement truth-functional semantics."),
    _modern("vā", "bool_or", "compute", "often used in disjunctive sentences",
            "Disjunction particle repurposed for explicitly inclusive Boolean OR."),
    _modern("ekataramātra", "bool_xor", "compute", "either of two",
            "Exactly one of two; not a claim that vā or another classical particle is always exclusive."),
]

VOCAB += [
    _modern("sama", "equal", "math", "same, equal, similar, like",
            "Reuses SCL's established handle for exact numeric equality in the scoped package."),
    _modern("laghu", "less_than", "math", "light, not heavy",
            "Reuses SCL's comparator handle; the Sanskrit adjective is not by itself a formal order relation."),
    _modern("laghu_vā_sama", "less_or_equal", "math", "same, equal, similar, like",
            "Explicit composed SCL handle for non-strict numerical order."),
]

# Modern scoped SCL vocabulary. The guide defines the numerical policy.
VOCAB += [
    {"term":"samāntanikaṭīkaraṇa","concept":"round_half_even","domain":"math",
     "source":"RC4_SELECTION_GUARDS_PRECISION.md",
     "note":"Modern SCL handle for nearest with exact ties to the even retained digit; not an ancient arithmetic attribution."},
    {"term":"dūrāntanikaṭīkaraṇa","concept":"round_half_away","domain":"math",
     "source":"RC4_SELECTION_GUARDS_PRECISION.md",
     "note":"Modern SCL handle for nearest with exact ties away from zero."},
    {"term":"śūnyābhimukhacheda","concept":"truncate","domain":"math",
     "source":"RC4_SELECTION_GUARDS_PRECISION.md",
     "note":"Modern SCL handle for dropping excess places toward zero. Distinct from floor."},
]
