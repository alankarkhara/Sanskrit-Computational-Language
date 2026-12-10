import itertools
import unittest

from core080.paragraph_guards_rc4 import evaluate_guard, normalize_guard


class ParagraphGuards(unittest.TestCase):
    def test_strong_kleene_truth_tables(self):
        values = (False, None, True)
        truths = {
            "all": (False, False, False, False, None, None, False, None, True),
            "any": (False, None, True, None, None, True, True, True, True),
        }
        for op, table in truths.items():
            for (a, b), expected in zip(itertools.product(values, repeat=2), table):
                with self.subTest(op=op, a=a, b=b):
                    self.assertIs(evaluate_guard({op: [a, b]}, lambda x: x), expected)
        for value, expected in zip(values, (True, None, False)):
            self.assertIs(evaluate_guard({"not": value}, lambda x: x), expected)

    def test_nested_normalization_and_staged_facts(self):
        tree = {"all": ["approved", {"any": ["completed", {"not": "outside"}]}]}
        paths = {}
        def leaf(raw, path):
            paths[raw] = path
            return {"term": raw}
        frozen = normalize_guard(tree, leaf, with_path=True)
        self.assertEqual(paths, {"approved": ("all", 0), "completed": ("all", 1, "any", 0),
                                 "outside": ("all", 1, "any", 1, "not")})
        facts = {"approved": True, "outside": True}
        self.assertIsNone(evaluate_guard(frozen, lambda x: facts.get(x["term"])))
        facts["completed"] = True
        self.assertIs(evaluate_guard(frozen, lambda x: facts.get(x["term"])), True)
        facts["completed"] = False
        self.assertIs(evaluate_guard(frozen, lambda x: facts.get(x["term"])), False)

    def test_decisive_child_never_hides_unsupported_branch(self):
        for op, value in (("all", False), ("any", True)):
            with self.subTest(op=op):
                def leaf(x):
                    if x == "malformed":
                        raise ValueError("bad leaf")
                    return x
                with self.assertRaisesRegex(ValueError, "bad leaf"):
                    normalize_guard({op: [value, "malformed"]}, leaf)
                with self.assertRaisesRegex(ValueError, "must evaluate"):
                    evaluate_guard({op: [value, 0]}, lambda x: x)
                with self.assertRaisesRegex(ValueError, "one operator"):
                    evaluate_guard({op: [value, {"not": True, "unknown": True}]}, lambda x: x)

    def test_bounds_and_fail_closed_shape(self):
        too_deep = True
        for _ in range(9):
            too_deep = {"not": too_deep}
        too_many = {"all": [{"all": [True] * 16}] * 8}
        for malformed in (too_deep, too_many, {"all": []}, {"any": [True] * 17},
                          {"all": [True], "any": [True]}, {"any": (True, False)}):
            with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                normalize_guard(malformed, lambda x: x)
        with self.assertRaisesRegex(ValueError, "cannot introduce"):
            normalize_guard("injected", lambda x: {"not": True})
