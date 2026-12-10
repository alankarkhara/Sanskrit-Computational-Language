"""Exact cardinality and independently eligible any-policy tests."""

from copy import deepcopy
import unittest

from core080.paragraph_cardinality_rc4 import (
    ANY_POLICY, MAX_CANDIDATE_SETS, select_cardinality, selection_policy,
)


class NeedsChoice(Exception):
    pass


class Choice:
    def __init__(self, answers=None):
        self.answers = answers or {}
        self.confirmed = []

    def select(self, key, kind, variants, _prompt):
        if len(variants) == 1:
            return variants[0]
        if key not in self.answers:
            raise NeedsChoice(key, kind, variants)
        return self.answers[key]

    def confirm(self, key, kind, variants, _prompt):
        if key not in self.answers:
            raise NeedsChoice(key, kind, variants)
        self.confirmed.append(key)
        return self.answers[key]


OBJECTS = {oid: {"type": kind} for oid, kind in [
    ("gamma", "Dispatch"), ("zero", "Note"), ("beta", "Dispatch"), ("alpha", "Dispatch"),
]}
KEY = "step.follow.object"
EXACT = {"type": "Dispatch", "quantifier": "exactly", "count": 2}
ANY = {"type": "Dispatch", "quantifier": "any"}


def resolve(spec, *, objects=OBJECTS, answer=None, eligible_ids=None, chooser=None):
    return select_cardinality(spec, objects=objects, choice=chooser or Choice(answer), key=KEY,
                              eligible_ids=eligible_ids)


class Cardinality(unittest.TestCase):
    def test_exactly_clarifies_distinct_sorted_id_sets_in_stable_order(self):
        options = [["alpha", "beta"], ["alpha", "gamma"], ["beta", "gamma"]]
        for registry in (OBJECTS, dict(reversed(list(OBJECTS.items())))):
            with self.assertRaises(NeedsChoice) as context:
                resolve(EXACT, objects=registry)
            self.assertEqual(context.exception.args, (KEY, "cardinality", options))
            for ids in options:
                self.assertEqual(resolve(EXACT, objects=registry, answer={KEY: ids}), ids)
        self.assertEqual(resolve({**EXACT, "count": 3}), ["alpha", "beta", "gamma"])

    def test_explicit_ids_are_normalized_and_not_mutated(self):
        spec = {**EXACT, "ids": ["gamma", "alpha"]}
        snapshot = deepcopy((spec, OBJECTS))
        result = resolve(spec)
        self.assertEqual(result, ["alpha", "gamma"])
        result.clear()
        self.assertEqual((spec, OBJECTS), snapshot)
        self.assertEqual(resolve(spec, eligible_ids=["zero"]), ["alpha", "gamma"])

    def test_exactly_rejects_bad_counts_members_and_answers(self):
        for spec in [
            {**EXACT, "count": True}, {**EXACT, "count": 0}, {**EXACT, "count": -1},
            {**EXACT, "count": 2.0}, {**EXACT, "count": 4}, {**EXACT, "count": 129},
            {**EXACT, "ids": ["alpha"]}, {**EXACT, "ids": ["alpha", "alpha"]},
            {**EXACT, "ids": ["alpha", "zero"]}, {**EXACT, "ids": ["alpha", "alias"]},
            {**EXACT, "ids": ("alpha", "beta")}, {**EXACT, "policy": ANY_POLICY},
            {"type": "Dispatch", "quantifier": "exactly"},
        ]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                resolve(spec)
        for invalid_answer in [["alpha"], ["beta", "alpha"], ["alpha", "zero"], "alpha"]:
            with self.subTest(answer=invalid_answer), self.assertRaisesRegex(ValueError, "not an offered set"):
                resolve(EXACT, answer={KEY: invalid_answer})

    def test_exactly_bounds_large_combinations_without_truncation(self):
        many = {f"tag{i:03}": {"type": "Dispatch"} for i in range(128)}
        with self.assertRaisesRegex(ValueError, "too many exactly selections; provide explicit IDs"):
            resolve({**EXACT, "count": 64}, objects=many)
        small = {key: many[key] for key in list(many)[:MAX_CANDIDATE_SETS]}
        first = {**EXACT, "count": 1}
        with self.assertRaises(NeedsChoice) as context:
            resolve(first, objects=small)
        self.assertEqual(len(context.exception.args[2]), MAX_CANDIDATE_SETS)
        self.assertEqual(resolve({**EXACT, "ids": ["tag127", "tag001"]}, objects=many),
                         ["tag001", "tag127"])

    def test_any_policy_is_never_auto_confirmed(self):
        with self.assertRaises(NeedsChoice) as context:
            resolve(ANY, eligible_ids=["gamma", "beta"])
        self.assertEqual(context.exception.args, (KEY + ".policy", "selection policy", [ANY_POLICY]))
        chooser = Choice({KEY + ".policy": ANY_POLICY})
        self.assertEqual(selection_policy(ANY, chooser, KEY), ANY_POLICY)
        self.assertEqual(chooser.confirmed, [KEY + ".policy"])
        chooser = Choice({KEY + ".policy": ANY_POLICY})
        self.assertEqual(resolve(ANY, eligible_ids=["gamma", "beta"], chooser=chooser), ["beta"])
        self.assertEqual(chooser.confirmed, [KEY + ".policy"])
        with self.assertRaisesRegex(ValueError, "unsupported any policy"):
            resolve(ANY, eligible_ids=["beta"], answer={KEY + ".policy": "new_policy"})

    def test_any_selects_one_only_within_independently_eligible_type_pool(self):
        spec = {**ANY, "policy": ANY_POLICY}
        for pool in [["gamma", "beta"], ("beta", "gamma"), {"gamma", "beta", "zero"},
                     frozenset({"beta", "zero"})]:
            self.assertEqual(resolve(spec, eligible_ids=pool), ["beta"])
        self.assertEqual(resolve(spec, eligible_ids=["gamma", "zero"]), ["gamma"])
        with self.assertRaisesRegex(ValueError, "independently established eligibility"):
            resolve(spec)
        for pool in ([], ["zero"]):
            with self.assertRaisesRegex(ValueError, "no independently eligible"):
                resolve(spec, eligible_ids=pool)
        with self.assertRaisesRegex(ValueError, "outside the reviewed registry"):
            resolve(spec, eligible_ids=["missing", "beta"])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            resolve(spec, eligible_ids=["beta", "beta"])

    def test_any_cannot_accept_a_count_alias_or_arbitrary_policy(self):
        for spec in [{**ANY, "policy": True}, {**ANY, "policy": "random"},
                     {**ANY, "count": 2}, {**ANY, "ids": ["beta"]}]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                resolve(spec, eligible_ids=["beta"])

    def test_invalid_registry_fails_cleanly_and_non_cardinality_is_untouched(self):
        for registry in ({"id": False}, {"id": {}}, {"bad id": {"type": "Dispatch"}}):
            with self.subTest(registry=registry), self.assertRaisesRegex(ValueError, "registry"):
                resolve(EXACT, objects=registry)
        for spec in ["alpha", {"group_from": "p"}, {"type": "Dispatch", "quantifier": "all"},
                     {"type": "Dispatch", "quantifier": {"choose": ["one", "all"]}}]:
            with self.subTest(spec=spec):
                self.assertIsNone(resolve(spec))


if __name__ == "__main__":
    unittest.main()
