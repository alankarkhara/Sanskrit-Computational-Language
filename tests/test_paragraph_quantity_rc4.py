"""Native-rule integration and exact quantity adapter checks."""
import unittest
from itertools import product

from core080.paragraph_quantity_rc4 import quantity_guard, validate_quantity_fact
from core080.paragraph_rc4 import Choices, Clarify, rule


def q(value, unit):
    return {"kind": "quantity", "value": value, "unit": unit}


def compare(actual, op, target, **extra):
    facts = {} if actual is None else {"reading": actual}
    spec = {"fact": "reading", "op": op, "threshold": target, **extra}
    return quantity_guard(spec, facts, Choices({}), "step.guard", rule)


class ParagraphQuantityTests(unittest.TestCase):
    def test_equivalent_quantities(self):
        pairs = [
            (q("1.25", "m"), q("125", "cm")),
            (q("0.125", "h"), q("450", "s")),
            (q("0.001", "kg"), q("1000", "mg")),
            (q("0.250", "L"), q("250", "mL")),
            (q("0.5", "bar"), q("50", "kPa")),
            (q("0.125", "1"), q("12.5", "%")),
            (q("-0.000", "ms"), q("0", "s")),
        ]
        expected = dict(eq="pass", ne="skip", lt="skip", le="pass", gt="skip", ge="pass")
        for (actual, threshold), (op, status) in product(pairs, expected.items()):
            with self.subTest(actual=actual, threshold=threshold, op=op):
                self.assertEqual(compare(actual, op, threshold), status)

    def test_exact_order_without_rounding(self):
        expected = dict(eq="skip", ne="pass", lt="pass", le="pass", gt="skip", ge="skip")
        for op, status in expected.items():
            with self.subTest(op=op):
                self.assertEqual(compare(q("999999999999999999.000000000001","km"), op,
                                         q("999999999999999999.000000000002","km")), status)

    def test_reverse_signed_order(self):
        expected = dict(eq="skip", ne="pass", lt="skip", le="skip", gt="pass", ge="pass")
        for op, status in expected.items():
            with self.subTest(op=op):
                self.assertEqual(compare(q("-200", "cm"),op,q("-3", "m")),status)

    def test_approx_is_inclusive_and_dimensionally_converted(self):
        for actual, status in [
            ("99","pass"), ("101","pass"), ("100","pass"),
            ("98.999999999999","skip"), ("101.000000000001","skip"),
        ]:
            with self.subTest(actual=actual):
                self.assertEqual(compare(q(actual,"cm"),"approx",q("1","m"),
                                         tolerance=q("10","mm")), status)

    def test_snapshot_accepts_quantity(self):
        self.assertTrue(validate_quantity_fact(q("0.000000000001","m")))

    def test_snapshot_rejects_malformed_quantity(self):
        for bad in [
            1, True, 0.1, {}, q(10,"m"), q("1e3","m"), q("NaN","m"), q("1","M"),
            q("01","m"), q("1.0000000000001","m"), q("1000000000000000000","m"),
            q(" 1","m"), q("1\n","m"), q("१","m"), q("1",[]),
            {"kind":"quantity","value":"1","unit":"m","extra":True},
        ]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_quantity_fact(bad)

    def test_invalid_guard(self):
        for actual, op, threshold, extra in [
            (q("1","m"),"eq",q("1","s"),{}),
            (q("1","m"),"approx",q("1","m"),{}),
            (q("1","m"),"approx",q("1","m"),{"tolerance":q("-1","m")}),
            (q("1","m"),"approx",q("1","m"),{"tolerance":q("1","s")}),
            (q("1","m"),"eq",q("1","m"),{"tolerance":q("0","m")}),
            (q("1","m"),"equal",q("1","m"),{}),
            (True,"eq",q("1","m"),{}),
            (None,"eq",q("1","unknown"),{}),
        ]:
            with self.subTest(actual=actual,op=op,threshold=threshold,extra=extra):
                with self.assertRaises(ValueError):
                    compare(actual, op, threshold, **extra)

    def test_missing_fact_stays_unresolved(self):
        self.assertEqual(compare(None,"le",q("1","m")), "unresolved")

    def test_zero_tolerance_means_exact_and_uses_native_callback(self):
        self.assertEqual(compare(q("1","m"),"approx",q("100","cm"),
                                 tolerance=q("0","m")), "pass")
        self.assertEqual(compare(q("1","m"),"approx",q("100.000000000001","cm"),
                                 tolerance=q("0","m")), "skip")

    def test_threshold_unit_ambiguity_requires_explicit_answer(self):
        spec = {"fact":"reading","op":"ge","threshold":q("100",{"choose":["cm","m"]})}
        facts = {"reading":q("1","m")}
        with self.assertRaises(Clarify) as exc:
            quantity_guard(spec,facts,Choices({}),"step.guard",rule)
        name = "step.guard.threshold.unit"
        self.assertEqual(exc.exception.data["key"],name)
        self.assertEqual(exc.exception.data["candidates"],["cm","m"])
        self.assertEqual(quantity_guard(spec,facts,Choices({name:"cm"}),"step.guard",rule),"pass")
        self.assertEqual(quantity_guard(spec,facts,Choices({name:"m"}),"step.guard",rule),"skip")
