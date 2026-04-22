import uuid
from datetime import date, time, datetime

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.appointment import Appointment


@pytest.mark.asyncio
async def test_create_appointment(db_session: AsyncSession):
    appt = Appointment(
        full_name="Rob Romano",
        phone_normalized="+12125551234",
        appointment_date=date(2026, 4, 22),
        start_time=time(10, 0),
    )
    db_session.add(appt)
    await db_session.commit()

    result = await db_session.execute(select(Appointment))
    saved = result.scalar_one()

    assert saved.full_name == "Rob Romano"
    assert saved.phone_normalized == "+12125551234"
    assert saved.appointment_date == date(2026, 4, 22)
    assert saved.start_time == time(10, 0)
    assert saved.id is not None
    assert isinstance(saved.id, uuid.UUID)
    assert saved.created_at is not None


@pytest.mark.asyncio
async def test_duplicate_slot_rejected(db_session: AsyncSession):
    appt1 = Appointment(
        full_name="Rob Romano",
        phone_normalized="+12125551234",
        appointment_date=date(2026, 4, 22),
        start_time=time(10, 0),
    )
    db_session.add(appt1)
    await db_session.commit()

    appt2 = Appointment(
        full_name="Jane Doe",
        phone_normalized="+12125559999",
        appointment_date=date(2026, 4, 22),
        start_time=time(10, 0),
    )
    db_session.add(appt2)
    with pytest.raises(IntegrityError):
        await db_session.commit()


@pytest.mark.asyncio
async def test_duplicate_phone_rejected(db_session: AsyncSession):
    appt1 = Appointment(
        full_name="Rob Romano",
        phone_normalized="+12125551234",
        appointment_date=date(2026, 4, 22),
        start_time=time(10, 0),
    )
    db_session.add(appt1)
    await db_session.commit()

    appt2 = Appointment(
        full_name="Rob Romano",
        phone_normalized="+12125551234",
        appointment_date=date(2026, 4, 23),
        start_time=time(14, 0),
    )
    db_session.add(appt2)
    with pytest.raises(IntegrityError):
        await db_session.commit()


@pytest.mark.asyncio
async def test_different_users_different_slots_allowed(db_session: AsyncSession):
    appt1 = Appointment(
        full_name="Rob Romano",
        phone_normalized="+12125551234",
        appointment_date=date(2026, 4, 22),
        start_time=time(10, 0),
    )
    appt2 = Appointment(
        full_name="Jane Doe",
        phone_normalized="+12125559999",
        appointment_date=date(2026, 4, 22),
        start_time=time(10, 20),
    )
    db_session.add_all([appt1, appt2])
    await db_session.commit()

    result = await db_session.execute(select(Appointment))
    assert len(result.scalars().all()) == 2
