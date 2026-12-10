"""Explicit exact decimal rounding and truncation in the RC4 numeric fragment.

Places are required, from 0 to 32. Results are reduced rationals, not display
strings (e.g. rounding to two places need not display a trailing zero).
"""
from __future__ import annotations

from fractions import Fraction

from core080.math_ops_rc4 import MathOpError, _normalized, _rational


MAX_PLACES = 32


def _quantize(value, places, mode):
    x = _rational(value)
    if type(places) is not int or not 0 <= places <= MAX_PLACES:
        raise MathOpError(f'decimal places must be an int in 0..{MAX_PLACES}')
    factor = 10 ** places
    magnitude, remainder = divmod(abs(x.numerator) * factor, x.denominator)
    if mode == 'half_even':
        twice = remainder * 2
        magnitude += twice > x.denominator or (twice == x.denominator and magnitude % 2 == 1)
    elif mode == 'half_away':
        magnitude += remainder * 2 >= x.denominator
    return _normalized(Fraction(-magnitude if x < 0 else magnitude, factor))


def round_half_even(value, places):
    """Round to the nearest decimal step; at a tie choose the even step."""
    return _quantize(value, places, 'half_even')


def round_half_away(value, places):
    """Round to the nearest decimal step; at a tie increase magnitude."""
    return _quantize(value, places, 'half_away')


def truncate(value, places):
    """Discard digits beyond the declared decimal scale, toward zero."""
    return _quantize(value, places, 'truncate')


OPS = {
    'round_half_even': round_half_even,
    'round_half_away': round_half_away,
    'truncate': truncate,
}
