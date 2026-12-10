"""Unit tests for RC4's planned-ID group reference grammar."""

import unittest

from core080.paragraph_groups_rc4 import group_ref


class ChoiceRequired(Exception):
    pass


class Choice:
    """Minimal test double for the planner's choice API."""

    def __init__(self, answers=None):
        self.answers = answers or {}

    def select(self, key, kind, values, prompt):
        values = list(dict.fromkeys(tuple(v) if isinstance(v, list) else v for v in values))
        if len(values) == 1:
            chosen = values[0]
        elif key not in self.answers:
            raise ChoiceRequired(key, kind, values)
        else:
            chosen = self.answers[key]
            chosen = tuple(chosen) if isinstance(chosen, list) else chosen
            if chosen not in values:
                raise ValueError("answer not in candidate set")
        return list(chosen) if isinstance(chosen, tuple) else chosen

    def choice(self, expr, key, kind):
        return self.select(key, kind, expr["choose"], "Which?")


OBJECTS = {"beta": {"type": "note"}, "alpha": {"type": "note"}, "new": {"type": "note"}}
PRIOR = {"s1": ["beta", "alpha"], "s2": ["alpha"]}
KEY = "step.follow.object"


def resolve(spec, answer=None, *, objects=OBJECTS, prior=PRIOR):
    return group_ref(spec, objects=objects, prior=prior, choice=Choice(answer), key=KEY,
                     rule=lambda *_args, **_kwargs: None)


class GroupReferences(unittest.TestCase):
    def test_explicit_group_is_sorted_and_returns_an_independent_list(self):
        spec = {"group": ["beta", "alpha"]}
        out = resolve(spec)
        assert out == ["alpha", "beta"]
        out.pop()
        assert spec["group"] == ["beta", "alpha"]
        assert resolve(spec) == ["alpha", "beta"]

    def test_prior_group_uses_planned_ids_not_current_type_members(self):
        out = resolve({"group_from": "s1"})
        assert out == ["alpha", "beta"]
        assert "new" not in out
        out.append("new")
        assert PRIOR["s1"] == ["beta", "alpha"]
        assert resolve({"group_from": "s2"}) == ["alpha"]

    def test_explicit_subset_is_selected_from_the_planned_group(self):
        assert resolve({"group_from": "s1", "subset": ["beta"]}) == ["beta"]
        assert resolve({"group": ["beta", "alpha"], "subset": ["beta", "alpha"]}) == ["alpha", "beta"]

    def test_singular_reference_requires_exact_member_selection(self):
        spec = {"group_from": "s1", "quantifier": "one"}
        with self.assertRaises(ChoiceRequired) as exc:
            resolve(spec)
        assert exc.exception.args == (KEY, "reference", ["alpha", "beta"])
        assert resolve(spec, {KEY: "beta"}) == ["beta"]
        with self.assertRaisesRegex(ValueError, "not in candidate set"):
            resolve(spec, {KEY: "new"})
        assert resolve({"group_from": "s2", "quantifier": "one"}) == ["alpha"]

    def test_quantifier_and_subgroup_ambiguities_have_distinct_stable_keys(self):
        spec = {"group_from": "s1", "subset": {"choose": [["beta"], ["beta", "alpha"]]},
                "quantifier": {"choose": ["one", "all"]}}
        with self.assertRaises(ChoiceRequired) as exc:
            resolve(spec)
        assert exc.exception.args == (KEY + ".subset", "subgroup", [("alpha", "beta"), ("beta",)])
        subset = {KEY + ".subset": ["alpha", "beta"]}
        with self.assertRaises(ChoiceRequired) as exc:
            resolve(spec, subset)
        assert exc.exception.args == (KEY + ".quantifier", "quantifier", ["all", "one"])
        assert resolve(spec, {**subset, KEY + ".quantifier": "all"}) == ["alpha", "beta"]
        assert resolve(spec, {**subset, KEY + ".quantifier": "one", KEY: "alpha"}) == ["alpha"]

    def test_equivalent_subgroup_orders_do_not_create_false_alternatives(self):
        assert resolve({"group_from": "s1", "subset": {"choose": [["beta", "alpha"], ["alpha", "beta"]]}}) == [
            "alpha", "beta"
        ]

    def test_invalid_group_reference_never_silently_resolves(self):
        candidates = [
            {"group": [], "group_from": "s1"},
            {"group_from": "future"},
            {"group_from": ["s1"]},
            {"group_from": "s1", "successful_only": True},
            {"group": []},
            {"group": ["alpha", "alpha"]},
            {"group": ["not found"]},
            {"group": ["alias"]},
            {"group_from": "s1", "subset": []},
            {"group_from": "s1", "subset": ["new"]},
            {"group_from": "s1", "subset": {"choose": [["alpha"], ["new"]]}},
            {"group_from": "s1", "subset": {"choose": []}},
            {"group_from": "s1", "quantifier": {"choose": ["one", "any"]}},
            {"group_from": "s1", "quantifier": "any"},
            {"group_from": "s1", "quantifier": ["one"]},
        ]
        for spec in candidates:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                resolve(spec)

    def test_prior_never_silently_drops_a_missing_exact_id(self):
        with self.assertRaisesRegex(ValueError, "unknown member"):
            resolve({"group_from": "s1"}, objects={"alpha": OBJECTS["alpha"]})

    def test_non_group_grammar_is_left_for_legacy_resolution(self):
        for spec in ["alpha", {"type": "note", "quantifier": "all"}, {"same_as": "s2"}, None]:
            with self.subTest(spec=spec):
                assert resolve(spec) is None
