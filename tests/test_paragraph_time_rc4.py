"""Deterministic unit vectors for explicit window and recurrence semantics."""

import unittest

from core080.paragraph_rc4 import Choices, Clarify, absolute, instant
from core080.paragraph_time_rc4 import MAX_OCCURRENCES, resolve_schedule

KEY = "step.report.schedule"
CLOCK = "2025-03-01T00:00:00+00:00"


def run(spec, answers=None):
    return resolve_schedule(
        spec, instant=instant, choice=Choices(answers or {}), key=KEY,
        clock=absolute(CLOCK), events={"review": absolute("2025-03-09T12:00:00Z")},
        times={"ready": absolute("2025-03-09T13:00:00Z")},
    )


def utc(*instants):
    return [absolute(x) for x in instants]


class ParagraphSchedule(unittest.TestCase):
    def test_window_both_boundaries_are_inclusive_and_no_default_is_inferred(self):
        win = {
            "name": "office_hours",
            "start": "2025-03-09T09:00:00-04:00",
            "end": "2025-03-09T12:00:00-04:00",
        }
        assert run({"window": win, "pick": "earliest"}) == utc("2025-03-09T13:00:00Z")
        assert run({"window": win, "pick": "latest"}) == utc("2025-03-09T16:00:00Z")
        assert run({"window": win, "at": win["end"]}) == utc("2025-03-09T16:00:00Z")
        with self.assertRaisesRegex(ValueError, "outside"):
            run({"window": win, "at": "2025-03-09T16:00:01Z"})
        with self.assertRaises(Clarify) as placed:
            run({"window": win})
        self.assertEqual(placed.exception.data["candidates"],["earliest","latest"])
        with self.assertRaisesRegex(ValueError, "structured timing"):
            run("by around Tuesday morning")
        with self.assertRaisesRegex(ValueError, "unsupported fields"):
            run({"window": {"name": "morning"}, "pick": "earliest"})


    def test_grounded_options_clarify_and_reject_unlisted_or_outside_choices(self):
        win = {"start": "2025-03-09T12:00:00Z", "end": "2025-03-09T14:00:00Z"}
        opts = [
            {"offset_s": 0, "anchor": {"step": "ready"}},
            {"offset_s": 1, "anchor": {"event": "review"}},
            "2025-03-09T09:00:00-04:00",
        ]
        spec = {"window": win, "options": opts}
        with self.assertRaises(Clarify) as exc:
            run(spec)
        assert exc.exception.data["key"] == KEY + ".option"
        assert exc.exception.data["candidates"] == [
            "2025-03-09T12:00:01+00:00", "2025-03-09T13:00:00+00:00",
        ]
        assert run(spec, {KEY + ".option": "2025-03-09T13:00:00+00:00"}) == utc(
            "2025-03-09T13:00:00Z",
        )
        with self.assertRaisesRegex(ValueError, "candidate set"):
            run(spec, {KEY + ".option": "2025-03-09T12:30:00+00:00"})
        with self.assertRaisesRegex(ValueError, "option outside"):
            run({"window": win, "options": opts + ["2025-03-09T15:00:00Z"]})
        with self.assertRaisesRegex(ValueError, "reversed"):
            run({"window": {"start": win["end"], "end": win["start"]}, "pick": "latest"})


    def test_window_scope_variants_must_be_selected_explicitly(self):
        first = {"name": "morning", "start": "2025-03-09T08:00:00Z", "end": "2025-03-09T10:00:00Z"}
        second = {"name": "afternoon", "start": "2025-03-09T14:00:00Z", "end": "2025-03-09T16:00:00Z"}
        spec = {"window": {"choose": [first, second]}, "pick": "latest"}
        with self.assertRaises(Clarify) as exc:
            run(spec)
        assert exc.exception.data["key"] == KEY + ".window"
        assert run(spec, {KEY + ".window": second}) == utc("2025-03-09T16:00:00Z")


    def test_daily_local_and_86400_seconds_are_distinct_at_dst_change(self):
        anchor = {"local": "2025-03-08T09:00:00", "zone": "America/New_York"}
        civil = run({
            "start": anchor, "recurrence": {"count": 3, "every_days": 1, "zone": "America/New_York"},
        })
        elapsed = run({"start": anchor, "recurrence": {"count": 3, "every_s": 86400}})
        assert civil == utc("2025-03-08T14:00:00Z", "2025-03-09T13:00:00Z", "2025-03-10T13:00:00Z")
        assert elapsed == utc("2025-03-08T14:00:00Z", "2025-03-09T14:00:00Z", "2025-03-10T14:00:00Z")
        assert civil[1] - civil[0] == 23 * 3600


    def test_calendar_repeat_fails_closed_for_missing_spring_forward_time(self):
        with self.assertRaisesRegex(ValueError, r"nonexistent local time.*occurrence\.2"):
            run({
                "start": {"local": "2025-03-08T02:30:00", "zone": "America/New_York"},
                "recurrence": {"count": 3, "every_days": 1, "zone": "America/New_York"},
            })


    def test_calendar_repeat_fall_back_resolves_an_explicit_utc_candidate(self):
        schedule = {
            "start": {"local": "2025-11-01T01:30:00", "zone": "America/New_York"},
            "recurrence": {"count": 3, "every_days": 1, "zone": "America/New_York"},
        }
        k = KEY + ".occurrence.2.fold"
        with self.assertRaises(Clarify) as exc:
            run(schedule)
        assert exc.exception.data["key"] == k
        assert exc.exception.data["candidates"] == [
            "2025-11-02T05:30:00+00:00", "2025-11-02T06:30:00+00:00",
        ]
        assert run(schedule, {k: "2025-11-02T06:30:00+00:00"}) == utc(
            "2025-11-01T05:30:00Z", "2025-11-02T06:30:00Z", "2025-11-03T06:30:00Z",
        )


    def test_recurrence_rejects_missing_boundedness_or_mixed_units(self):
        vectors = [
        {"every_s": 1}, {"count": 0, "every_s": 1}, {"count": True, "every_s": 1},
        {"count": MAX_OCCURRENCES + 1, "every_s": 1}, {"count": 2, "every_s": True},
        {"count": 2, "every_s": -1}, {"count": 2, "every_days": 1},
        {"count": 2, "every_days": 1, "zone": "bad/zone"},
        {"count": 2, "every_days": 1, "zone": []},
        {"count": 2, "every_s": 1, "every_days": 1, "zone": "UTC"},
        {"count": 2, "every_days": 0, "zone": "UTC"},
        ]
        for r in vectors:
            with self.subTest(recurrence=r), self.assertRaises(ValueError):
                run({"start": CLOCK, "recurrence": r})


    def test_maximum_count_exact_instant_and_year_limit(self):
        assert len(run({"start": CLOCK, "recurrence": {"count": MAX_OCCURRENCES, "every_s": 1}})) == MAX_OCCURRENCES
        assert run({"at": CLOCK}) == utc(CLOCK)
        with self.assertRaisesRegex(ValueError, "year range"):
            run({"start": "2100-12-31T23:59:59Z", "recurrence": {"count": 2, "every_s": 1}})
