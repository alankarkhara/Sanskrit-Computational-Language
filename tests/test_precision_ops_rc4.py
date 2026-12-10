"""Exact signed decimal rounding on the explicit RC4 scales."""
from fractions import Fraction as F
import unittest

from core080.math_ops_rc4 import MathOpError
from core080.precision_ops_rc4 import MAX_PLACES, OPS


class PrecisionOpsTests(unittest.TestCase):
    def test_signed_half_ties_and_parity(self):
        for op, raw, expected in (
            ('round_half_even', '0.265', '0.26'),
            ('round_half_away', '0.265', '0.27'),
            ('round_half_even', '-0.265', '-0.26'),
            ('round_half_away', '-0.265', '-0.27'),
            ('round_half_even', '-0.275', '-0.28'),
            ('round_half_even', '0.275', '0.28'),
        ):
            with self.subTest(op=op, raw=raw):
                self.assertEqual(OPS[op](F(raw), 2), F(expected))

    def test_near_ties_no_float_rounding(self):
        for raw, expected in (
            ('0.2649999999999999999999', '0.26'),
            ('0.2650000000000000000001', '0.27'),
            ('-0.2649999999999999999999', '-0.26'),
            ('-0.2650000000000000000001', '-0.27'),
        ):
            for op in ('round_half_even', 'round_half_away'):
                with self.subTest(op=op, raw=raw):
                    self.assertEqual(OPS[op](F(raw), 2), F(expected))

    def test_truncate_toward_zero_and_zero_precision(self):
        t = OPS['truncate']
        self.assertEqual(t(F('-0.279'), 2), F('-0.27'))
        self.assertEqual(t(F('0.279'), 2), F('0.27'))
        for sign in (-1, 1):
            self.assertEqual(t(sign * F('2.999'), 0), sign * 2)
            self.assertEqual(OPS['round_half_even'](sign * F('2.5'), 0), sign * 2)
            self.assertEqual(OPS['round_half_away'](sign * F('2.5'), 0), sign * 3)
        zero = t(F('-0.001'), 2)
        self.assertEqual(zero, 0)
        self.assertIs(type(zero), int)
        self.assertEqual(t(F(1, 10 ** MAX_PLACES), MAX_PLACES), F(1, 10 ** MAX_PLACES))

    def test_invalid_precision_types_or_sizes_and_missing_argument(self):
        for op in OPS.values():
            with self.assertRaises(TypeError):
                op(1)
            for places in (-1, MAX_PLACES + 1, 10 ** 100, True, 2.0, F(2), '2', None):
                with self.subTest(op=op.__name__, places=places), self.assertRaises(MathOpError):
                    op(F(1, 3), places)
            for value in (False, 0.265, '0.265', 1 << 512, F(1, 1 << 512)):
                with self.subTest(op=op.__name__, value=value), self.assertRaises(MathOpError):
                    op(value, 2)


if __name__ == '__main__':
    unittest.main()
