"""Bounded, deterministic collection and Boolean operations for RC4.

No evaluation of source, caller callbacks, I/O, registry access or effects.
Lists are homogeneous and flat; an empty list has no inferred element type.
An integer and a rational remain distinct types, as do an integer and a
Boolean. Sorting is numeric within an exact numeric type, code-point order
for text, and false before true for Booleans.
"""

from fractions import Fraction

from .language import INT_MAX, INT_MIN

MAX_SEQUENCE = 256
MAX_TEXT_BYTES = 4096


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _integer(value):
    _require(type(value) is int and INT_MIN <= value <= INT_MAX,
             "expected a signed 64-bit integer")
    return value


def _scalar_type(value):
    kind = type(value)
    if kind is int:
        _integer(value)
    elif kind is Fraction:
        _require(INT_MIN <= value.numerator <= INT_MAX and 1 <= value.denominator <= INT_MAX,
                 "rational numerator or denominator is outside signed 64-bit bounds")
    elif kind is str:
        _require(len(value) <= MAX_TEXT_BYTES, "text is too large")
        try:
            byte_count = len(value.encode("utf-8"))
        except UnicodeEncodeError as err:
            raise ValueError("text must be valid Unicode") from err
        _require(byte_count <= MAX_TEXT_BYTES, "UTF-8 text is too large")
    else:
        _require(kind is bool, "expected int, Fraction, bool or text scalar")
    return kind


def _sequence(xs):
    _require(type(xs) is list and len(xs) <= MAX_SEQUENCE,
             "expected a bounded flat list")
    kind = None
    for value in xs:
        value_kind = _scalar_type(value)
        _require(kind is None or value_kind is kind, "list members must share one scalar type")
        kind = value_kind
    return kind


def _same_kind(left, right):
    _require(left is None or right is None or left is right,
             "list operands must share one scalar type")


def _boolean(value):
    _require(type(value) is bool, "expected a Boolean")
    return value


def sequence_count(xs):
    """Return the number of elements."""
    _sequence(xs)
    return len(xs)


def sequence_sort(xs):
    """Return a new list in ascending order."""
    _sequence(xs)
    return sorted(xs)


def sequence_index(xs, index):
    """Return the scalar at a nonnegative zero-based index."""
    _sequence(xs)
    index = _integer(index)
    _require(0 <= index < len(xs), "list index is out of range")
    return xs[index]


def sequence_slice(xs, start, stop):
    """Return the half-open slice without silent endpoint clipping."""
    _sequence(xs)
    start, stop = _integer(start), _integer(stop)
    _require(0 <= start <= stop <= len(xs), "slice endpoints are out of range or reversed")
    return xs[start:stop]


def sequence_distinct(xs):
    """Remove duplicates in original first-occurrence order."""
    _sequence(xs)
    return list(dict.fromkeys(xs))


def sequence_range(start, stop):
    """Construct a bounded integer range, with a non-inclusive stop."""
    start, stop = _integer(start), _integer(stop)
    _require(0 <= stop - start <= MAX_SEQUENCE, "range is reversed or too large")
    return list(range(start, stop))


def sequence_concat(xs, ys):
    """Concatenate lists with identical nonempty element types."""
    _same_kind(_sequence(xs), _sequence(ys))
    _require(len(xs) + len(ys) <= MAX_SEQUENCE, "concatenated list is too large")
    return xs + ys


def set_union(xs, ys):
    """Return the sorted union of two finite sets represented by lists."""
    _same_kind(_sequence(xs), _sequence(ys))
    members = set(xs) | set(ys)
    _require(len(members) <= MAX_SEQUENCE, "set union is too large")
    return sorted(members)


def set_intersection(xs, ys):
    """Return the sorted intersection of finite sets."""
    _same_kind(_sequence(xs), _sequence(ys))
    return sorted(set(xs) & set(ys))


def set_difference(xs, ys):
    """Return the sorted difference of the left set minus the right set."""
    _same_kind(_sequence(xs), _sequence(ys))
    return sorted(set(xs) - set(ys))


def set_contains(xs, value):
    """Test membership without coercion, including when the set is empty."""
    _same_kind(_sequence(xs), _scalar_type(value))
    return value in xs


def bool_not(value):
    return not _boolean(value)


def bool_and(left, right):
    left, right = _boolean(left), _boolean(right)
    return left and right


def bool_or(left, right):
    left, right = _boolean(left), _boolean(right)
    return left or right


def bool_xor(left, right):
    left, right = _boolean(left), _boolean(right)
    return left != right


OPS = {
    "sequence_count": sequence_count,
    "sequence_sort": sequence_sort,
    "sequence_index": sequence_index,
    "sequence_slice": sequence_slice,
    "sequence_distinct": sequence_distinct,
    "sequence_range": sequence_range,
    "sequence_concat": sequence_concat,
    "set_union": set_union,
    "set_intersection": set_intersection,
    "set_difference": set_difference,
    "set_contains": set_contains,
    "bool_not": bool_not,
    "bool_and": bool_and,
    "bool_or": bool_or,
    "bool_xor": bool_xor,
}
