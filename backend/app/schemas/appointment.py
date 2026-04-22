import uuid
from datetime import date, time, datetime

from pydantic import BaseModel, field_validator

from app.utils.time_slots import OPEN_TIME, CLOSE_TIME, SLOT_DURATION_MINUTES


class BookingRequest(BaseModel):
    full_name: str
    phone: str
    appointment_date: date
    start_time: time

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: str) -> str:
        stripped = v.strip()
        if len(stripped) < 2:
            raise ValueError("Full name must be at least 2 characters")
        return stripped

    @field_validator("phone")
    @classmethod
    def validate_phone_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Phone number is required")
        return v.strip()

    @field_validator("start_time")
    @classmethod
    def validate_start_time(cls, v: time) -> time:
        if v < OPEN_TIME:
            raise ValueError(f"Earliest appointment is {OPEN_TIME.strftime('%I:%M %p')}")

        last_slot_minute = (CLOSE_TIME.hour * 60) - SLOT_DURATION_MINUTES
        last_slot = time(last_slot_minute // 60, last_slot_minute % 60)
        if v > last_slot:
            raise ValueError(f"Latest appointment is {last_slot.strftime('%I:%M %p')}")

        total_minutes = v.hour * 60 + v.minute
        open_minutes = OPEN_TIME.hour * 60 + OPEN_TIME.minute
        if (total_minutes - open_minutes) % SLOT_DURATION_MINUTES != 0:
            raise ValueError(f"Appointment must align to {SLOT_DURATION_MINUTES}-minute intervals")

        return v


class AppointmentResponse(BaseModel):
    id: uuid.UUID
    full_name: str
    phone_normalized: str
    appointment_date: date
    start_time: time
    created_at: datetime

    model_config = {"from_attributes": True}


class SlotInfo(BaseModel):
    start_time: str
    is_available: bool


class DaySlots(BaseModel):
    date: str
    day_name: str
    slots: list[SlotInfo]


class WeekSlotsResponse(BaseModel):
    week_start: str
    days: list[DaySlots]
