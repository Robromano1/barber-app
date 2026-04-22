from datetime import date, time

import pytest
from pydantic import ValidationError

from app.schemas.appointment import BookingRequest, SlotInfo, DaySlots, WeekSlotsResponse


class TestBookingRequest:
    def test_valid_request(self):
        req = BookingRequest(
            full_name="Rob Romano",
            phone="212-555-1234",
            appointment_date=date(2026, 4, 22),
            start_time=time(10, 0),
        )
        assert req.full_name == "Rob Romano"
        assert req.phone == "212-555-1234"

    def test_rejects_empty_name(self):
        with pytest.raises(ValidationError, match="full_name"):
            BookingRequest(
                full_name="",
                phone="212-555-1234",
                appointment_date=date(2026, 4, 22),
                start_time=time(10, 0),
            )

    def test_rejects_whitespace_only_name(self):
        with pytest.raises(ValidationError, match="full_name"):
            BookingRequest(
                full_name="   ",
                phone="212-555-1234",
                appointment_date=date(2026, 4, 22),
                start_time=time(10, 0),
            )

    def test_rejects_single_char_name(self):
        with pytest.raises(ValidationError, match="full_name"):
            BookingRequest(
                full_name="A",
                phone="212-555-1234",
                appointment_date=date(2026, 4, 22),
                start_time=time(10, 0),
            )

    def test_strips_name_whitespace(self):
        req = BookingRequest(
            full_name="  Rob Romano  ",
            phone="212-555-1234",
            appointment_date=date(2026, 4, 22),
            start_time=time(10, 0),
        )
        assert req.full_name == "Rob Romano"

    def test_rejects_empty_phone(self):
        with pytest.raises(ValidationError, match="phone"):
            BookingRequest(
                full_name="Rob Romano",
                phone="",
                appointment_date=date(2026, 4, 22),
                start_time=time(10, 0),
            )

    def test_rejects_invalid_slot_alignment(self):
        with pytest.raises(ValidationError, match="start_time"):
            BookingRequest(
                full_name="Rob Romano",
                phone="212-555-1234",
                appointment_date=date(2026, 4, 22),
                start_time=time(10, 7),
            )

    def test_rejects_time_before_open(self):
        with pytest.raises(ValidationError, match="start_time"):
            BookingRequest(
                full_name="Rob Romano",
                phone="212-555-1234",
                appointment_date=date(2026, 4, 22),
                start_time=time(5, 0),
            )

    def test_rejects_time_at_close(self):
        with pytest.raises(ValidationError, match="start_time"):
            BookingRequest(
                full_name="Rob Romano",
                phone="212-555-1234",
                appointment_date=date(2026, 4, 22),
                start_time=time(20, 0),
            )

    def test_accepts_last_valid_slot(self):
        req = BookingRequest(
            full_name="Rob Romano",
            phone="212-555-1234",
            appointment_date=date(2026, 4, 22),
            start_time=time(19, 40),
        )
        assert req.start_time == time(19, 40)


class TestSlotInfo:
    def test_valid_slot(self):
        slot = SlotInfo(start_time="06:00", is_available=True)
        assert slot.start_time == "06:00"
        assert slot.is_available is True


class TestDaySlots:
    def test_valid_day(self):
        day = DaySlots(
            date="2026-04-22",
            day_name="Wednesday",
            slots=[SlotInfo(start_time="06:00", is_available=True)],
        )
        assert day.day_name == "Wednesday"


class TestWeekSlotsResponse:
    def test_valid_response(self):
        resp = WeekSlotsResponse(
            week_start="2026-04-20",
            days=[
                DaySlots(
                    date="2026-04-20",
                    day_name="Monday",
                    slots=[SlotInfo(start_time="06:00", is_available=True)],
                )
            ],
        )
        assert resp.week_start == "2026-04-20"
