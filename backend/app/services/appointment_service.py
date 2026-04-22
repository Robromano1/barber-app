import uuid
from datetime import date, time, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select, and_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.appointment import Appointment
from app.schemas.appointment import (
    BookingRequest,
    WeekSlotsResponse,
    DaySlots,
    SlotInfo,
)
from app.utils.phone import normalize_phone
from app.utils.time_slots import (
    WORKING_DAYS,
    generate_slots,
    get_now_est,
)


class SlotAlreadyBookedError(Exception):
    pass


class ExistingAppointmentError(Exception):
    def __init__(self, appointment: Appointment):
        self.appointment = appointment
        super().__init__("You already have an existing appointment")


class AppointmentNotFoundError(Exception):
    pass


class PhoneMismatchError(Exception):
    pass


class InvalidSlotError(Exception):
    pass


async def get_week_slots(week_start: date, db: AsyncSession) -> WeekSlotsResponse:
    week_end = week_start + timedelta(days=6)

    result = await db.execute(
        select(Appointment).where(
            and_(
                Appointment.appointment_date >= week_start,
                Appointment.appointment_date <= week_end,
            )
        )
    )
    appointments = result.scalars().all()

    booked = {
        (a.appointment_date, a.start_time.strftime("%H:%M"))
        for a in appointments
    }

    now = get_now_est()
    today = now.date()
    current_time = now.time()

    days: list[DaySlots] = []
    for offset in range(7):
        day_date = week_start + timedelta(days=offset)
        if day_date.weekday() not in WORKING_DAYS:
            continue

        slots_times = generate_slots(day_date)
        slots: list[SlotInfo] = []
        for slot_time in slots_times:
            time_str = slot_time.strftime("%H:%M")
            is_booked = (day_date, time_str) in booked
            is_past = day_date < today or (day_date == today and slot_time <= current_time)
            slots.append(SlotInfo(
                start_time=time_str,
                is_available=not is_booked and not is_past,
            ))

        days.append(DaySlots(
            date=day_date.isoformat(),
            day_name=day_date.strftime("%A"),
            slots=slots,
        ))

    return WeekSlotsResponse(
        week_start=week_start.isoformat(),
        days=days,
    )


async def create_appointment(request: BookingRequest, db: AsyncSession) -> Appointment:
    phone_normalized = normalize_phone(request.phone)
    now = get_now_est()

    if request.appointment_date.weekday() not in WORKING_DAYS:
        raise InvalidSlotError("The barber is closed on Sunday")

    if request.appointment_date < now.date():
        raise InvalidSlotError("Cannot book a slot in the past")

    if request.appointment_date == now.date() and request.start_time <= now.time():
        raise InvalidSlotError("Cannot book a slot in the past")

    existing = await db.execute(
        select(Appointment).where(Appointment.phone_normalized == phone_normalized)
    )
    existing_appt = existing.scalar_one_or_none()
    if existing_appt:
        raise ExistingAppointmentError(existing_appt)

    appointment = Appointment(
        full_name=request.full_name,
        phone_normalized=phone_normalized,
        appointment_date=request.appointment_date,
        start_time=request.start_time,
    )
    db.add(appointment)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise SlotAlreadyBookedError("This time slot is no longer available")

    await db.refresh(appointment)
    return appointment


async def lookup_appointment(
    full_name: str, phone: str, db: AsyncSession
) -> Appointment | None:
    phone_normalized = normalize_phone(phone)
    result = await db.execute(
        select(Appointment).where(
            and_(
                Appointment.phone_normalized == phone_normalized,
                Appointment.full_name == full_name.strip(),
            )
        )
    )
    return result.scalar_one_or_none()


async def cancel_appointment(
    appointment_id: uuid.UUID,
    full_name: str,
    phone: str,
    db: AsyncSession,
) -> None:
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()

    if not appointment:
        raise AppointmentNotFoundError("Appointment not found")

    phone_normalized = normalize_phone(phone)
    if appointment.phone_normalized != phone_normalized or appointment.full_name != full_name.strip():
        raise PhoneMismatchError("Credentials do not match the appointment")

    await db.delete(appointment)
    await db.commit()
