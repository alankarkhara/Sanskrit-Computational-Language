"""Exact quantity guards for RC4. The finite unit registry does not support
calendar periods, currencies, affine units, or compound units.
"""
import re
from fractions import Fraction
from types import MappingProxyType

_DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]{0,17})(?:\.[0-9]{1,12})?", re.ASCII)
_FIELDS = {"kind", "value", "unit"}
_EXACT = frozenset({"eq", "ne", "lt", "le", "gt", "ge"})

# Multipliers to the base unit on each dimension, never floats.
_UNITS = MappingProxyType({
    "1": ("dimensionless", 1), "%": ("dimensionless", Fraction(1, 100)),
    "mm": ("length", Fraction(1, 1000)), "cm": ("length", Fraction(1, 100)),
    "m": ("length", 1), "km": ("length", 1000),
    "ms": ("duration", Fraction(1, 1000)), "s": ("duration", 1),
    "min": ("duration", 60), "h": ("duration", 3600),
    "mg": ("mass", Fraction(1, 1000000)), "g": ("mass", Fraction(1, 1000)),
    "kg": ("mass", 1),
    "mL": ("volume", Fraction(1, 1000)), "L": ("volume", 1),
    "Pa": ("pressure", 1), "kPa": ("pressure", 1000), "bar": ("pressure", 100000),
})


def _require(test, message):
    if not test:
        raise ValueError(message)


def _raw_fields(q):
    _require(isinstance(q, dict) and set(q) == _FIELDS and q["kind"] == "quantity",
             "invalid tagged quantity")
    return q["value"], q["unit"]


def _quantity(q):
    raw, unit = _raw_fields(q)
    _require(isinstance(raw, str) and len(raw) <= 32 and _DECIMAL.fullmatch(raw),
             "quantity value must be an explicit bounded decimal string")
    _require(isinstance(unit, str) and unit in _UNITS, "unknown quantity unit")
    dimension, factor = _UNITS[unit]
    return dimension, Fraction(raw) * factor


def validate_quantity_fact(value):
    """Return True for a valid trusted quantity, else raise ValueError."""
    _quantity(value)
    return True


def _literal(spec, choice, key):
    value, unit = _raw_fields(choice.choice(spec, key, "quantity"))
    return _quantity({
        "kind": "quantity",
        "value": choice.choice(value, key + ".value", "quantity value"),
        "unit": choice.choice(unit, key + ".unit", "quantity unit"),
    })


def _sign(number):
    return (number > 0) - (number < 0)


def quantity_guard(spec, facts, choice, key, rule):
    """Resolve a selected guard using exact arithmetic and native decisions.

    The adapter converts compatible units to exact rationals and supplies only
    ordering signs to quantity_matches. A missing fact remains unresolved.
    Approximation uses an inclusive, absolute tolerance of the same dimension.
    """
    required = {"fact", "op", "threshold"}
    _require(isinstance(spec, dict) and required <= set(spec) <=
             required | {"tolerance"}, "invalid quantity guard fields")
    fact = choice.choice(spec["fact"], key + ".fact", "quantity fact")
    op = choice.choice(spec["op"], key + ".op", "quantity operator")
    _require(isinstance(fact, str) and fact.isidentifier(), "invalid quantity fact name")
    _require(isinstance(op, str) and (op in _EXACT or op == "approx"),
             "unsupported quantity comparison operator")
    _require((op == "approx") == ("tolerance" in spec),
             "approx requires an explicit tolerance; exact comparisons disallow it")
    dimension, threshold = _literal(spec["threshold"], choice, key + ".threshold")
    if op == "approx":
        tol_dimension, tolerance = _literal(spec["tolerance"], choice, key + ".tolerance")
        _require(dimension == tol_dimension, "incompatible tolerance dimension")
        _require(tolerance >= 0, "quantity tolerance must be nonnegative")
    else:
        tolerance = Fraction(0)

    if fact not in facts:
        return rule("guard_status", known=False, value=False)
    fact_dimension, actual = _quantity(facts[fact])
    _require(fact_dimension == dimension, "incompatible quantity dimensions")
    difference = actual - threshold
    passes = rule("quantity_matches", op=op, relation=_sign(difference),
                  delta_relation=_sign(abs(difference) - tolerance))
    return rule("guard_status", known=True, value=passes)
