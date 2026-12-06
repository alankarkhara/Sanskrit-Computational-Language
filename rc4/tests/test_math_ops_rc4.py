"""Exact RC4 operation contract and independent small matrix checks."""
from fractions import Fraction as F
from itertools import permutations
from random import Random
import unittest

from core080.math_ops_rc4 import (
    MAX_EXPONENT, MAX_INPUT_BITS, MAX_MATRIX_DIMENSION, MAX_RESULT_BITS, MAX_SEQUENCE, MathOpError, OPS,
)


class ExactMathTests(unittest.TestCase):
    def test_exact_scalars_and_canonical_integers(self):
        for name, args, expected in (
            ('add', (F(1, 10), F(2, 10)), F(3, 10)),
            ('subtract', (1, F(1, 7)), F(6, 7)),
            ('multiply', (F(3, 2), F(2, 3)), 1),
            ('divide', (2, 3), F(2, 3)),
            ('gcd', (F(-14), 21), 7),
            ('gcd', (0, 0), 0),
            ('lcm', (-14, 21), 42),
            ('lcm', (0, 21), 0),
            ('modulo', (-11, -4), 1),
            ('power', (F(2, 3), -2), F(9, 4)),
            ('power', (0, 0), 1),
        ):
            with self.subTest(name=name, args=args):
                result = OPS[name](*args)
                self.assertEqual(result, expected)
                self.assertIs(type(result), type(expected))

    def test_exact_stats_and_array_results(self):
        self.assertEqual(OPS['mean']([1, 2, 2]), F(5, 3))
        self.assertEqual(OPS['median']([F(1, 9), 1, -9]), F(1, 9))
        self.assertEqual(OPS['median']([1, 2]), F(3, 2))
        self.assertEqual(OPS['dot']([F(1, 3), 2], (2, 3)), F(20, 3))
        self.assertEqual(OPS['matrix_multiply']([[1, F(1, 2)], [3, 0]],
                                                 [[0, 1, 4], [2, 0, 5]]),
                         [[1, 1, F(13, 2)], [0, 3, 12]])

    def test_exact_determinant_with_row_swaps_and_fraction_sign(self):
        self.assertEqual(OPS['determinant']([[0, F(2, 3)], [5, 7]]), F(-10, 3))
        self.assertEqual(OPS['determinant']([[1, 2], [2, 4]]), 0)
        self.assertEqual(OPS['determinant']([[F(1, 11)]]), F(1, 11))

    def test_determinant_matches_small_leibniz_oracle(self):
        rng = Random(2026)
        for n in range(1, 6):
            for trial in range(10):
                with self.subTest(n=n, trial=trial):
                    matrix = [[F(rng.randrange(-4, 5), rng.randrange(1, 6))
                               for j in range(n)] for i in range(n)]
                    expected = F(0)
                    for p in permutations(range(n)):
                        inversions = sum(p[j] < p[i] for i in range(n) for j in range(i+1, n))
                        term = F((-1) ** inversions)
                        for i in range(n):
                            term *= matrix[i][p[i]]
                        expected += term
                    self.assertEqual(OPS['determinant'](matrix), expected)

    def test_linear_solve_row_swap_fraction_and_no_mutation(self):
        a = [[0, 2], [3, F(1, 3)]]
        rhs = [-2, 1]
        x = OPS['solve_linear'](a, rhs)
        self.assertEqual(x, [F(4, 9), -1])
        self.assertEqual([OPS['dot'](row, x) for row in a], rhs)
        self.assertEqual(a, [[0, 2], [3, F(1, 3)]])
        self.assertEqual(rhs, [-2, 1])
        self.assertEqual(OPS['solve_linear']([[1]], [10]), [10])

    def test_result_limit_caps_exact_components_without_rounding(self):
        self.assertEqual(OPS['power'](1 << 375, 31), 1 << (375 * 31))
        for base in (1 << 375, F(1, 1 << 375)):
            with self.subTest(base=base), self.assertRaisesRegex(MathOpError, str(MAX_RESULT_BITS)):
                OPS['power'](base, 32)

    def test_domains_and_bounds_fail_closed(self):
        class FakeInt(int):
            pass
        for name, inputs in (
            ('add', (True, 1)), ('add', (FakeInt(1), 1)), ('add', (1.0, 1)),
            ('add', ('1', 1)), ('divide', (1, 0)), ('gcd', (F(1, 2), 1)),
            ('lcm', (1, F(1, 2))), ('modulo', (1, 0)),
            ('power', (1, MAX_EXPONENT + 1)), ('power', (1, F(1, 2))), ('power', (0, -1)),
            ('add', (1 << MAX_INPUT_BITS, 0)), ('add', (F(1, 1 << MAX_INPUT_BITS), 0)),
            ('dot', ([1], [1, 2])), ('dot', ([1, True], [1, 2])),
            ('dot', ([1]*(MAX_SEQUENCE + 1), [1]*(MAX_SEQUENCE + 1))),
            ('matrix_multiply', ([[1]], [[1], [2]])), ('matrix_multiply', ([[1], [1, 2]], [[1]])),
            ('determinant', ([] ,)), ('determinant', ([[1, 2]],)),
            ('determinant', ([[1]]*(MAX_MATRIX_DIMENSION + 1),)),
            ('solve_linear', ([[1, 1], [1, 1]], [1, 1])), ('solve_linear', ([[1]], [1, 2])),
            ('mean', ([],)), ('median', (iter([1]),)),
        ):
            with self.subTest(name=name, inputs=inputs), self.assertRaises(MathOpError):
                OPS[name](*inputs)


if __name__ == '__main__':
    unittest.main()
