import uuid
from datetime import date, time, datetime, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.appointment import Appointment
from app.services.appointment_service import (
    get_week_slots,
    create_appointment,
    lookup_appointment,
    cancel_appointment,
    SlotAlreadyBookedError,
    ExistingAppointmentError,
    AppointmentNotFoundError,
    PhoneMismatchError,
    InvalidSlotError,
)
from app.schemas.appointment import BookingRequest
from app.utils.time_slots import BARBER_TZ


FUTURE_MONDAY = date(2026, 6, 1)  # A Monday in the future


class TestGetWeekSlots:
    @pytest.mark.asyncio
    async def test_returns_six_days(self, db_session: AsyncSession):
        result = await get_week_slots(FUTURE_MONDAY, db_session)
        assert len(result.days) == 6

    @pytest.mark.asyncio
    async def test_excludes_sunday(self, db_session: AsyncSession):
        result = await get_week_slots(FUTURE_MONDAY, db_session)
        day_names = [d.day_name for d in result.days]
        assert "Sunday" not in day_names

    @pytest.mark.asyncio
    async def test_each_day_has_42_slots(self, db_session: AsyncSession):
        result = await get_week_slots(FUTURE_MONDAY, db_session)
        for day in result.days:
            assert len(day.slots) == 42

    @pytest.mark.asyncio
    async def test_all_future_slots_available(self, db_session: AsyncSession):
        result = await get_week_slots(FUTURE_MONDAY, db_session)
        for day in result.days:
            for slot in day.slots:
                assert slot.is_available is True

    @pytest.mark.asyncio
    async def test_booked_slot_shows_unavailable(self, db_session: AsyncSession):
        appt = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(appt)
        await db_session.commit()

        result = await get_week_slots(FUTURE_MONDAY, db_session)
        monday = result.days[0]
        slot_10am = next(s for s in monday.slots if s.start_time == "10:00")
        assert slot_10am.is_available is False

    @pytest.mark.asyncio
    async def test_past_slots_today_unavailable(self, db_session: AsyncSession):
        now_est = datetime(2026, 6, 1, 14, 0, tzinfo=BARBER_TZ)
        with patch("app.services.appointment_service.get_now_est", return_value=now_est):
            result = await get_week_slots(FUTURE_MONDAY, db_session)

        monday = result.days[0]
        slot_6am = next(s for s in monday.slots if s.start_time == "06:00")
        slot_10am = next(s for s in monday.slots if s.start_time == "10:00")
        slot_14_20 = next(s for s in monday.slots if s.start_time == "14:20")

        assert slot_6am.is_available is False
        assert slot_10am.is_available is False
        assert slot_14_20.is_available is True


class TestCreateAppointment:
    @pytest.mark.asyncio
    async def test_creates_appointment(self, db_session: AsyncSession):
        request = BookingRequest(
            full_name="Rob Romano",
            phone="212-555-1234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        appt = await create_appointment(request, db_session)
        assert appt.full_name == "Rob Romano"
        assert appt.phone_normalized == "+12125551234"
        assert appt.appointment_date == FUTURE_MONDAY
        assert appt.start_time == time(10, 0)

    @pytest.mark.asyncio
    async def test_rejects_duplicate_slot(self, db_session: AsyncSession):
        existing = Appointment(
            full_name="Jane Doe",
            phone_normalized="+19175559999",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(existing)
        await db_session.commit()

        request = BookingRequest(
            full_name="Rob Romano",
            phone="212-555-1234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        with pytest.raises(SlotAlreadyBookedError):
            await create_appointment(request, db_session)

    @pytest.mark.asyncio
    async def test_rejects_existing_appointment_same_user(self, db_session: AsyncSession):
        existing = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(existing)
        await db_session.commit()

        request = BookingRequest(
            full_name="Rob Romano",
            phone="212-555-1234",
            appointment_date=FUTURE_MONDAY + timedelta(days=1),
            start_time=time(14, 0),
        )
        with pytest.raises(ExistingAppointmentError):
            await create_appointment(request, db_session)

    @pytest.mark.asyncio
    async def test_rejects_sunday(self, db_session: AsyncSession):
        sunday = date(2026, 6, 7)
        request = BookingRequest(
            full_name="Rob Romano",
            phone="212-555-1234",
            appointment_date=sunday,
            start_time=time(10, 0),
        )
        with pytest.raises(InvalidSlotError, match="Sunday"):
            await create_appointment(request, db_session)

    @pytest.mark.asyncio
    async def test_rejects_past_date(self, db_session: AsyncSession):
        request = BookingRequest(
            full_name="Rob Romano",
            phone="212-555-1234",
            appointment_date=date(2020, 1, 1),
            start_time=time(10, 0),
        )
        with pytest.raises(InvalidSlotError, match="past"):
            await create_appointment(request, db_session)


class TestLookupAppointment:
    @pytest.mark.asyncio
    async def test_finds_existing_appointment(self, db_session: AsyncSession):
        existing = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(existing)
        await db_session.commit()

        result = await lookup_appointment("Rob Romano", "212-555-1234", db_session)
        assert result is not None
        assert result.full_name == "Rob Romano"

    @pytest.mark.asyncio
    async def test_returns_none_when_not_found(self, db_session: AsyncSession):
        result = await lookup_appointment("Nobody", "212-555-0000", db_session)
        assert result is None

    @pytest.mark.asyncio
    async def test_normalizes_phone_for_lookup(self, db_session: AsyncSession):
        existing = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(existing)
        await db_session.commit()

        result = await lookup_appointment("Rob Romano", "(212) 555-1234", db_session)
        assert result is not None

    @pytest.mark.asyncio
    async def test_name_must_match(self, db_session: AsyncSession):
        existing = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(existing)
        await db_session.commit()

        result = await lookup_appointment("Wrong Name", "212-555-1234", db_session)
        assert result is None


class TestCancelAppointment:
    @pytest.mark.asyncio
    async def test_cancels_successfully(self, db_session: AsyncSession):
        appt = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(appt)
        await db_session.commit()
        appt_id = appt.id

        await cancel_appointment(appt_id, "Rob Romano", "212-555-1234", db_session)
        result = await lookup_appointment("Rob Romano", "212-555-1234", db_session)
        assert result is None

    @pytest.mark.asyncio
    async def test_raises_not_found(self, db_session: AsyncSession):
        fake_id = uuid.uuid4()
        with pytest.raises(AppointmentNotFoundError):
            await cancel_appointment(fake_id, "Rob Romano", "212-555-1234", db_session)

    @pytest.mark.asyncio
    async def test_raises_phone_mismatch(self, db_session: AsyncSession):
        appt = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(appt)
        await db_session.commit()

        with pytest.raises(PhoneMismatchError):
            await cancel_appointment(appt.id, "Rob Romano", "917-555-9999", db_session)

    @pytest.mark.asyncio
    async def test_raises_name_mismatch(self, db_session: AsyncSession):
        appt = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(appt)
        await db_session.commit()

        with pytest.raises(PhoneMismatchError):
            await cancel_appointment(appt.id, "Wrong Name", "212-555-1234", db_session)
