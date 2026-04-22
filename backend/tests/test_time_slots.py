from datetime import date, time

import pytest

from app.utils.time_slots import (
    generate_slots,
    get_current_week_monday,
    get_max_week_start,
    is_valid_week_start,
    SLOT_DURATION_MINUTES,
)


class TestGenerateSlots:
    def test_weekday_produces_42_slots(self):
        # Wednesday 2026-04-22
        slots = generate_slots(date(2026, 4, 22))
        assert len(slots) == 42

    def test_first_slot_is_6am(self):
        slots = generate_slots(date(2026, 4, 22))
        assert slots[0] == time(6, 0)

    def test_last_slot_is_7_40pm(self):
        slots = generate_slots(date(2026, 4, 22))
        assert slots[-1] == time(19, 40)

    def test_slot_spacing_is_20_minutes(self):
        slots = generate_slots(date(2026, 4, 22))
        for i in range(1, len(slots)):
            prev_minutes = slots[i - 1].hour * 60 + slots[i - 1].minute
            curr_minutes = slots[i].hour * 60 + slots[i].minute
            assert curr_minutes - prev_minutes == SLOT_DURATION_MINUTES

    def test_sunday_returns_empty(self):
        # 2026-04-26 is a Sunday
        slots = generate_slots(date(2026, 4, 26))
        assert slots == []

    def test_saturday_produces_slots(self):
        # 2026-04-25 is a Saturday
        slots = generate_slots(date(2026, 4, 25))
        assert len(slots) == 42

    def test_monday_produces_slots(self):
        # 2026-04-20 is a Monday
        slots = generate_slots(date(2026, 4, 20))
        assert len(slots) == 42


class TestWeekBoundaries:
    def test_monday_returns_self(self):
        # 2026-04-20 is a Monday
        assert get_current_week_monday(date(2026, 4, 20)) == date(2026, 4, 20)

    def test_wednesday_returns_monday(self):
        assert get_current_week_monday(date(2026, 4, 22)) == date(2026, 4, 20)

    def test_saturday_returns_monday(self):
        assert get_current_week_monday(date(2026, 4, 25)) == date(2026, 4, 20)

    def test_sunday_returns_monday(self):
        # 2026-04-26 is a Sunday
        assert get_current_week_monday(date(2026, 4, 26)) == date(2026, 4, 20)

    def test_max_week_start_is_about_3_months_out(self):
        today = date(2026, 4, 22)
        max_start = get_max_week_start(today)
        # ~3 months out, should be a Monday
        assert max_start.weekday() == 0  # Monday
        # Should be roughly 3 months from today
        days_diff = (max_start - today).days
        assert 80 <= days_diff <= 100

    def test_valid_week_start_current_week(self):
        today = date(2026, 4, 22)
        monday = date(2026, 4, 20)
        assert is_valid_week_start(monday, today) is True

    def test_invalid_week_start_past(self):
        today = date(2026, 4, 22)
        past_monday = date(2026, 4, 13)
        assert is_valid_week_start(past_monday, today) is False

    def test_invalid_week_start_not_monday(self):
        today = date(2026, 4, 22)
        tuesday = date(2026, 4, 21)
        assert is_valid_week_start(tuesday, today) is False

    def test_invalid_week_start_too_far_future(self):
        today = date(2026, 4, 22)
        far_monday = date(2026, 12, 7)
        assert is_valid_week_start(far_monday, today) is False
