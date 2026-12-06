"""Bounded named scopes and review-time field witnesses."""

import unittest
from copy import deepcopy

from core080.grounded088 import canonical
from core080.paragraph_scope_rc4 import collect_scopes, resolve_fields


FIELDS = {"actor", "at", "schedule", "window", "recipient", "guard"}
STEPS = ["before", "outer_only", "inner", "deep", "after"]


class NeedChoice(Exception):
    pass


class Choice:
    def __init__(self, answers=None):
        self.answers = answers or {}

    def select(self, key, kind, vals, _prompt):
        choices = {canonical(v): v for v in vals}
        if len(choices) == 1:
            return vals[0]
        if key not in self.answers:
            raise NeedChoice(key, kind, list(choices.values()))
        if canonical(self.answers[key]) not in choices:
            raise ValueError("invalid selection")
        return choices[canonical(self.answers[key])]


def select_targets(spec, valid_steps, choice, key):
    if isinstance(spec, dict):
        variants = [[step for step in valid_steps if step in ids] for ids in spec["choose"]]
        return choice.select(key, "scope", variants, "Which steps?")
    if not isinstance(spec, list) or not spec or not set(spec) <= set(valid_steps):
        raise ValueError("bad targets")
    return [step for step in valid_steps if step in spec]


def scope(sid, targets, defaults=None, **kwargs):
    return {"id": sid, "targets": targets, "set": defaults or {}, **kwargs}


def collect(scopes, answers=None, *, fields=FIELDS):
    return collect_scopes(scopes, STEPS, Choice(answers), select_targets, fields)


def resolve(scopes, sid, answers=None, *, fields=FIELDS, **explicit):
    rows = collect(scopes, answers, fields=fields)
    return resolve_fields({"id": sid, "verb": "send", "object": "doc", **explicit},
                          rows.get(sid, {}), Choice(answers), fields)


class ParagraphNamedScopes(unittest.TestCase):
    def outer(self):
        return scope("outer", ["outer_only", "inner", "deep"], {"actor": "A", "recipient": "B"})

    def test_nested_scope_exit_does_not_leak_to_siblings_or_outside(self):
        scopes = [self.outer(), scope("inner_scope", ["inner", "deep"], {"window": "W"}, parent="outer"),
                  scope("deep_scope", ["deep"], {"guard": "G"}, parent="inner_scope")]
        cases = {
            "before": set(), "outer_only": {"actor", "recipient"},
            "inner": {"actor", "recipient", "window"},
            "deep": {"actor", "recipient", "window", "guard"}, "after": set(),
        }
        for step, expected in cases.items():
            with self.subTest(step=step):
                result, witness = resolve(scopes, step)
                self.assertEqual(set(witness), expected)
                self.assertEqual(set(result) & FIELDS, expected)
        _, witness = resolve(scopes, "deep")
        source, = witness["guard"]["selected_sources"]
        self.assertEqual(source, {"kind": "scope", "id": "deep_scope",
                                  "lineage": ["outer", "inner_scope", "deep_scope"], "targets": ["deep"]})

    def test_child_must_be_contained_and_parent_graph_must_be_valid(self):
        for scopes in [
            [self.outer(), scope("bad", ["after"], {"actor": "A"}, parent="outer")],
            [scope("bad", ["inner"], {"actor": "A"}, parent="missing")],
            [scope("bad", ["inner"], {"actor": "A"}, parent="bad")],
            [scope("one", ["inner"], {"actor": "A"}, parent="two"),
             scope("two", ["inner"], {"actor": "B"}, parent="one")],
        ]:
            with self.subTest(scopes=scopes), self.assertRaises(ValueError):
                collect(scopes)
        # Declaration order is not ancestry order.
        child = scope("child", ["deep"], {"actor": "A"}, parent="outer")
        result, witness = resolve([child, self.outer()], "deep")
        self.assertEqual(result["actor"], "A")
        self.assertEqual([src["id"] for src in witness["actor"]["selected_sources"]], ["child", "outer"])

    def test_selective_carry_is_temporally_independent_and_target_local(self):
        child = scope("child", ["inner", "deep"], parent="outer", carry=["recipient"])
        grandchild = scope("grandchild", ["deep"], {"window": "W"}, parent="child",
                           carry=["actor", "recipient"])
        scopes = [self.outer(), child, grandchild]
        for step in ("inner", "deep"):
            result, witness = resolve(scopes, step)
            self.assertNotIn("actor", result)
            self.assertEqual(result["recipient"], "B")
            self.assertEqual(witness["actor"]["status"], "cancelled")
            [entry] = witness["actor"]["candidates"]
            self.assertEqual(entry["source"]["lineage"], ["outer"])
            self.assertEqual(entry["source"]["targets"], ["outer_only", "inner", "deep"])
            self.assertEqual(entry["suppressed_by"], [
                {"kind": "selective_carry", "by": {"kind": "scope", "id": "child",
                  "lineage": ["outer", "child"], "targets": ["inner", "deep"]}},
            ])
        self.assertEqual(resolve(scopes, "outer_only")[0]["actor"], "A")

    def test_even_a_child_with_the_same_footprint_does_not_win_by_order(self):
        scopes = [scope("one", ["inner"], {"actor": "A"}),
                  scope("two", ["inner"], {"actor": "B"}, parent="one")]
        with self.assertRaises(NeedChoice) as err:
            resolve(scopes, "inner")
        self.assertEqual(err.exception.args, ("step.inner.actor.scope", "scope conflict", ["A", "B"]))
        result, witness = resolve(scopes, "inner", {"step.inner.actor.scope": "A"})
        self.assertEqual(result["actor"], "A")
        self.assertEqual([x["id"] for x in witness["actor"]["selected_sources"]], ["one"])
        self.assertEqual(len(witness["actor"]["candidates"]), 2)

    def test_same_canonical_value_retains_all_sources_and_exact_targets(self):
        scopes = [self.outer(), scope("child", ["inner"], {"actor": "A"}, parent="outer")]
        result, witness = resolve(scopes, "inner", actor="A")
        self.assertEqual(result["actor"], "A")
        selected = witness["actor"]["selected_sources"]
        self.assertEqual([x["id"] for x in selected], ["outer", "child", "inner"])
        self.assertEqual([x["targets"] for x in selected], [["outer_only", "inner", "deep"], ["inner"], ["inner"]])
        self.assertEqual([x["lineage"] for x in selected], [["outer"], ["outer", "child"], []])

    def test_named_scope_exception_cancels_only_named_default(self):
        named = {"except": [{"scope": "outer", "fields": ["recipient"]}]}
        child = scope("child", ["inner"], {"recipient": "C"}, parent="outer", **named)
        peer = scope("peer", ["inner"], {"recipient": "C"})
        scopes = [self.outer(), child, peer]
        result, witness = resolve(scopes, "inner")
        self.assertEqual((result["recipient"], result["actor"]), ("C", "A"))
        record = witness["recipient"]
        self.assertEqual([x["id"] for x in record["selected_sources"]], ["child", "peer"])
        self.assertEqual(record["candidates"][0]["suppressed_by"], [
            {"kind": "scope_exception", "by": {"kind": "scope", "id": "child",
              "lineage": ["outer", "child"], "targets": ["inner"]}},
        ])
        self.assertEqual(resolve(scopes, "deep")[0]["recipient"], "B")

    def test_step_exception_preserves_unrelated_scope_default_and_legacy_override(self):
        scopes = [self.outer(), scope("peer", ["inner"], {"recipient": "P"})]
        result, witness = resolve(scopes, "inner", recipient="P",
                                  **{"except": [{"scope": "outer", "fields": ["recipient"]}]})
        self.assertEqual(result["recipient"], "P")
        self.assertNotIn("except", result)
        sources = witness["recipient"]["selected_sources"]
        self.assertEqual([source["id"] for source in sources], ["peer", "inner"])
        self.assertEqual(witness["recipient"]["candidates"][0]["suppressed_by"][0]["kind"], "step_exception")
        result, witness = resolve(scopes, "inner", recipient="E", override=["recipient"])
        self.assertNotIn("override", result)
        self.assertEqual(result["recipient"], "E")
        self.assertEqual(witness["recipient"]["status"], "overridden")
        for candidate in witness["recipient"]["candidates"][:-1]:
            self.assertEqual(candidate["suppressed_by"][0]["kind"], "legacy_override")

    def test_masks_cannot_cancel_unknown_outside_local_or_authority_fields(self):
        base = [self.outer(), scope("peer", ["deep"], {"actor": "Q"})]
        for target, spec in [("inner", {"scope": "peer", "fields": ["actor"]}),
                             ("inner", {"scope": "outer", "fields": ["guard"]}),
                             ("inner", {"scope": "inner", "fields": ["actor"]}),
                             ("inner", {"scope": "outer", "fields": ["grants"]}),
                             ("after", {"scope": "outer", "fields": ["actor"]})]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                resolve(base, target, fields=FIELDS | {"grants"}, **{"except": [spec]})
        with self.assertRaisesRegex(ValueError, "inherited source"):
            resolve(base + [scope("bad", ["inner"], parent="outer",
                                 **{"except": [{"scope": "peer", "fields": ["actor"]}]})], "inner")
        with self.assertRaisesRegex(ValueError, "inherited modifier"):
            collect([scope("not_authorized", ["inner"], {"permission": True})],
                    fields=FIELDS | {"permission"})
        with self.assertRaisesRegex(ValueError, "override requires inherited"):
            resolve(base, "after", actor="A", override=["actor"])

    def test_invalid_carry_and_duplicate_exception_are_rejected(self):
        for bad in [scope("root", ["inner"], carry=["actor"]),
                    scope("child", ["inner"], parent="outer", carry=["actor", "actor"]),
                    scope("child", ["inner"], parent="outer", carry=["grants"]),
                    scope("child", ["inner"], parent="outer", **{"except": [
                        {"scope": "outer", "fields": ["actor"]},
                        {"scope": "outer", "fields": ["actor"]},
                    ]})]:
            with self.subTest(scope=bad), self.assertRaises(ValueError):
                collect([self.outer(), bad], fields=FIELDS | {"grants"})

    def test_target_clarification_uses_legacy_key_and_signed_witness_binds_selection(self):
        scopes = [scope("outer", {"choose": [["inner"], ["inner", "deep"]]}, {"actor": "A"})]
        with self.assertRaises(NeedChoice) as err:
            resolve(scopes, "inner")
        self.assertEqual(err.exception.args, ("scope.outer", "scope", [["inner"], ["inner", "deep"]]))
        _, short = resolve(scopes, "inner", {"scope.outer": ["inner"]})
        _, long = resolve(scopes, "inner", {"scope.outer": ["inner", "deep"]})
        self.assertNotEqual(canonical(short), canonical(long))

    def test_pathological_nested_masks_are_rejected_without_truncating_witnesses(self):
        defaults = {f: f for f in FIELDS}
        scopes = [scope("root", STEPS, defaults)]
        for n in range(1, 22):
            scopes.append(scope(f"nest{n}", STEPS, defaults,
                                parent=f"nest{n - 1}" if n > 1 else "root", carry=[]))
        with self.assertRaisesRegex(ValueError, "too many named scope suppression witnesses"):
            collect(scopes)
        # Legacy independent scopes are unaffected by the new mask limit.
        self.assertEqual(len(collect([scope(f"src{n}", STEPS, defaults)
                                      for n in range(22)])["inner"]["actor"]), 22)

    def test_inputs_remain_unchanged(self):
        raw = [self.outer()]
        snapshot = deepcopy(raw)
        candidates = collect(raw)["inner"]
        candidates_snapshot = deepcopy(candidates)
        _, w = resolve_fields({"id": "inner", "actor": "A"}, candidates, Choice(), FIELDS)
        w["actor"]["candidates"][0]["source"]["targets"].clear()
        self.assertEqual(raw, snapshot)
        self.assertEqual(candidates, candidates_snapshot)


if __name__ == "__main__":
    unittest.main()
