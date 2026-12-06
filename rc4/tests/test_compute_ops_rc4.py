"""Deterministic pure RC4 collection and Boolean computations."""

from fractions import Fraction
import itertools
import unittest

from core080.compute_ops_rc4 import INT_MAX, INT_MIN, MAX_SEQUENCE, MAX_TEXT_BYTES, OPS


class ComputeOps(unittest.TestCase):
    def op(self, name, *args):
        return OPS[name](*args)

    def test_canonical_operation_names(self):
        self.assertEqual(set(OPS), {
            "sequence_count", "sequence_sort", "sequence_index", "sequence_slice", "sequence_distinct",
            "sequence_range", "sequence_concat", "set_union", "set_intersection", "set_difference",
            "set_contains", "bool_not", "bool_and", "bool_or", "bool_xor",
        })

    def test_collections_return_new_lists_and_preserve_member_types(self):
        xs = [2, 1, 2, 3, 1]
        self.assertEqual(self.op("sequence_count", xs), 5)
        self.assertEqual(self.op("sequence_index", xs, 2), 2)
        self.assertEqual(self.op("sequence_slice", xs, 1, 4), [1, 2, 3])
        self.assertEqual(self.op("sequence_distinct", xs), [2, 1, 3])
        self.assertEqual(self.op("sequence_sort", xs), [1, 1, 2, 2, 3])
        self.assertEqual(self.op("sequence_concat", xs, [4]), [2, 1, 2, 3, 1, 4])
        self.assertEqual(xs, [2, 1, 2, 3, 1])
        for operation, arguments in [
            ("sequence_slice", (0, len(xs))), ("sequence_sort", ()), ("sequence_distinct", ()),
            ("sequence_concat", ([],)), ("set_union", ([],)), ("set_difference", ([],)),
        ]:
            with self.subTest(operation=operation):
                result = self.op(operation, xs, *arguments)
                self.assertIsNot(result, xs)
                result.clear()
                self.assertEqual(xs, [2, 1, 2, 3, 1])

    def test_sorted_sets_are_canonical_and_permutation_invariant(self):
        examples = [([2, 1, 2], [3, 2]), ([True, False, True], [True]),
                    (["á", "a", "á"], ["b", "á"]),
                    ([Fraction(1, 2), Fraction(-1, 2)], [Fraction(2, 4), Fraction(3, 4)])]
        for xs, ys in examples:
            for operation, expected in [
                ("set_union", sorted(set(xs) | set(ys))),
                ("set_intersection", sorted(set(xs) & set(ys))),
                ("set_difference", sorted(set(xs) - set(ys))),
            ]:
                for left, right in itertools.product(itertools.permutations(xs), itertools.permutations(ys)):
                    with self.subTest(operation=operation, left=left, right=right):
                        self.assertEqual(self.op(operation, list(left), list(right)), expected)
        self.assertTrue(self.op("set_contains", [Fraction(1, 2)], Fraction(2, 4)))
        self.assertFalse(self.op("set_contains", [], False))

    def test_empty_lists_are_type_neutral(self):
        self.assertEqual(self.op("sequence_count", []), 0)
        self.assertEqual(self.op("sequence_sort", []), [])
        self.assertEqual(self.op("sequence_distinct", []), [])
        self.assertEqual(self.op("sequence_slice", [], 0, 0), [])
        self.assertEqual(self.op("set_union", [], [False]), [False])
        self.assertEqual(self.op("set_intersection", [False], []), [])
        self.assertEqual(self.op("set_difference", [], ["different from bool"]), [])
        self.assertEqual(self.op("sequence_concat", [], [Fraction(1, 3)]), [Fraction(1, 3)])

    def test_scalar_types_are_exact_and_list_operators_validate_every_member(self):
        class MyInt(int):
            pass

        class MyList(list):
            pass

        for invalid in [(1,), MyList([1]), [1, True], [1, Fraction(1)], [True, 1],
                        [[1]], [{"x": 1}], [1.0], [None], [MyInt(1)], [INT_MAX + 1],
                        [INT_MIN - 1], [Fraction(INT_MAX + 1)], [Fraction(1, INT_MAX + 1)]]:
            with self.subTest(value=invalid), self.assertRaises(ValueError):
                self.op("sequence_count", invalid)
        for name, args in [
            ("set_union", ([True], [1])), ("set_contains", ([True], 1)),
            ("set_contains", ([Fraction(1)], 1)), ("set_contains", ([], None)),
            ("set_intersection", ([1], ["1"])), ("set_difference", ([1], ["1"])),
            ("sequence_concat", ([Fraction(1)], [1])),
        ]:
            with self.subTest(name=name, args=args), self.assertRaises(ValueError):
                self.op(name, *args)

    def test_limits_fail_without_clipping_or_coercing(self):
        self.assertEqual(self.op("sequence_range", -2, 2), [-2, -1, 0, 1])
        self.assertEqual(self.op("sequence_range", INT_MIN, INT_MIN + 1), [INT_MIN])
        self.assertEqual(self.op("sequence_range", INT_MAX, INT_MAX), [])
        self.assertEqual(len(self.op("sequence_range", 0, MAX_SEQUENCE)), MAX_SEQUENCE)
        self.assertEqual(self.op("sequence_count", ["é" * (MAX_TEXT_BYTES // 2)]), 1)
        for name, args in [
            ("sequence_range", (0, MAX_SEQUENCE + 1)), ("sequence_range", (4, 3)),
            ("sequence_range", (True, 2)), ("sequence_range", (0, INT_MAX + 1)),
            ("sequence_range", (INT_MIN, INT_MAX)), ("sequence_count", ([0] * (MAX_SEQUENCE + 1),)),
            ("sequence_count", (["é" * (MAX_TEXT_BYTES // 2 + 1)],)), ("sequence_count", (["\ud800"],)),
            ("sequence_concat", ([0] * MAX_SEQUENCE, [0])),
            ("set_union", (list(range(MAX_SEQUENCE)), [MAX_SEQUENCE])),
            ("sequence_index", ([0, 1], -1)), ("sequence_index", ([0, 1], 2)),
            ("sequence_index", ([0, 1], True)), ("sequence_index", ([0, 1], Fraction(1))),
            ("sequence_slice", ([0, 1], 0, 3)), ("sequence_slice", ([0, 1], 1, 0)),
            ("sequence_slice", ([0, 1], True, 1)),
        ]:
            with self.subTest(name=name, args=args), self.assertRaises(ValueError):
                self.op(name, *args)
        self.assertEqual(self.op("set_union", list(range(MAX_SEQUENCE)), [0, 0]), list(range(MAX_SEQUENCE)))

    def test_boolean_truth_table_must_not_use_truthiness_or_skip_validation(self):
        for left, right in itertools.product((False, True), repeat=2):
            self.assertIs(self.op("bool_not", left), not left)
            self.assertIs(self.op("bool_and", left, right), left and right)
            self.assertIs(self.op("bool_or", left, right), left or right)
            self.assertIs(self.op("bool_xor", left, right), left is not right)
        for name, args in [("bool_and", (False, 1)), ("bool_or", (True, "true")),
                           ("bool_xor", (0, False)), ("bool_not", (1,))]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.op(name, *args)


if __name__ == "__main__":
    unittest.main()
