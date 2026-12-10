import unittest

from core080.paragraph_recovery_rc4 import (
    FAILED_BEFORE_EFFECT as FAIL,
    compensation_ready,
    normalize_compensation,
    normalize_retry,
    retry_allowed,
)


class ParagraphRecovery(unittest.TestCase):
    def test_review_freezes_retry_attempts_and_exclusive_limit(self):
        raw = {"max_attempts": 3, "delay_seconds": 5}
        policy = normalize_retry(raw, 100, 111)
        assert policy == {**raw, "attempt_times": [100, 105, 110]}
        assert "attempt_times" not in raw
        assert normalize_retry(None, 100, 111) is None
        with self.assertRaisesRegex(ValueError, "time window"):
            normalize_retry(raw, 100, 110)
        with self.assertRaisesRegex(ValueError, "time window"):
            normalize_retry(raw, 4_133_980_799)


    def test_reject_implicit_unbounded_or_unsupported_retry(self):
        for raw in [
            {"max_attempts": 1, "delay_seconds": 3},
            {"max_attempts": 6, "delay_seconds": 3},
            {"max_attempts": True, "delay_seconds": 3},
            {"max_attempts": 3, "delay_seconds": False},
            {"max_attempts": 3, "delay_seconds": 0},
            {"max_attempts": 3, "delay_seconds": -1},
            {"max_attempts": 3, "delay_seconds": 1.1},
            {"max_attempts": 3, "delay_seconds": 2, "auto_rollback": True},
        ]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                normalize_retry(raw, 100)


    def test_only_exact_synthetic_failure_stamp_can_retry(self):
        policy = normalize_retry({"max_attempts": 2, "delay_seconds": 5}, 100, 111)
        expect = ["send", "doc", 1, 1, 100]
        assert retry_allowed(policy, 1, FAIL, expect, expect)
        for bad in (None, ["send", "doc", 2, 1, 100], ["send", "doc2", 1, 1, 100],
                    ["other", "doc", 1, 1, 100], ["send", "doc", 1, True, 100],
                    ["send", "doc", False, 1, 100], ["send", "doc", 1, 1, 99]):
            assert not retry_allowed(policy, 1, FAIL, bad, expect)
        wrong_time = ["send", "doc", 1, 1, 99]
        assert not retry_allowed(policy, 1, FAIL, wrong_time, wrong_time)
        for status in ("blocked", "denied", "skipped", "effect_unknown", "completed", "failed"):
            assert not retry_allowed(policy, 1, status, expect, expect)
        assert not retry_allowed(policy, 2, FAIL, ["send", "doc", 1, 2, 105], ["send", "doc", 1, 2, 105])
        assert not retry_allowed(None, 1, FAIL, expect, expect)


    def test_compensation_needs_prior_completion_and_known_failure(self):
        raw = {"if_failed": "second_send", "undo": "first_send"}
        p = normalize_compensation(raw, "return_first", {"first_send", "second_send"})
        assert p == raw and p is not raw
        results = {"first_send": "completed", "second_send": FAIL}
        assert compensation_ready(p, results)
        assert compensation_ready(p, FAIL, "completed")
        assert not compensation_ready(p, None, "completed")
        assert compensation_ready(p, {("first_send", "doc"): ["completed"], ("second_send", "doc"): [FAIL]}, "doc")
        for status in ("denied", "blocked", "skipped", "effect_unknown", "completed"):
            assert not compensation_ready(p, {**results, "second_send": status})
        assert not compensation_ready(p, {"first_send": "completed"})
        assert not compensation_ready(p, {**results, "first_send": "denied"})
        assert not compensation_ready(p, {**results, "second_send": [FAIL, "completed"]})
        assert compensation_ready(None, {})
        with self.assertRaisesRegex(ValueError, "forward"):
            normalize_compensation(raw, "return_first", {"first_send"})
        with self.assertRaisesRegex(ValueError, "distinct"):
            normalize_compensation(raw, "first_send", set(raw.values()))
