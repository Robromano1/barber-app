import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.appointment import (
    AppointmentResponse,
    BookingRequest,
    WeekSlotsResponse,
)
from app.services.appointment_service import (
    AppointmentNotFoundError,
    ExistingAppointmentError,
    InvalidSlotError,
    PhoneMismatchError,
    SlotAlreadyBookedError,
    cancel_appointment,
    create_appointment,
    get_week_slots,
    lookup_appointment,
)
from app.utils.phone import InvalidPhoneNumberError
from app.utils.time_slots import is_valid_week_start, get_now_est

router = APIRouter(prefix="/api/v1", tags=["appointments"])


@router.get("/slots", response_model=WeekSlotsResponse)
async def get_slots(
    week_start: date = Query(...),
    db: AsyncSession = Depends(get_db),
):
    today = get_now_est().date()
    if not is_valid_week_start(week_start, today):
        raise HTTPException(
            status_code=400,
            detail="Invalid week_start: must be a Monday within the current week to 3 months out",
        )
    return await get_week_slots(week_start, db)


@router.post("/appointments", response_model=AppointmentResponse, status_code=201)
async def book_appointment(
    request: BookingRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        return await create_appointment(request, db)
    except InvalidPhoneNumberError:
        raise HTTPException(status_code=400, detail="Invalid phone number")
    except InvalidSlotError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ExistingAppointmentError as e:
        raise HTTPException(
            status_code=409,
            detail={
                "message": str(e),
                "existing_appointment": AppointmentResponse.model_validate(
                    e.appointment
                ).model_dump(mode="json"),
            },
        )
    except SlotAlreadyBookedError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/appointments/lookup", response_model=AppointmentResponse | None)
async def lookup(
    full_name: str = Query(...),
    phone: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await lookup_appointment(full_name, phone, db)
    except InvalidPhoneNumberError:
        raise HTTPException(status_code=400, detail="Invalid phone number")


@router.delete("/appointments/{appointment_id}", status_code=204)
async def cancel(
    appointment_id: uuid.UUID,
    full_name: str = Query(...),
    phone: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        await cancel_appointment(appointment_id, full_name, phone, db)
    except InvalidPhoneNumberError:
        raise HTTPException(status_code=400, detail="Invalid phone number")
    except AppointmentNotFoundError:
        raise HTTPException(status_code=404, detail="Appointment not found")
    except PhoneMismatchError:
        raise HTTPException(status_code=403, detail="Credentials do not match")
    return Response(status_code=204)
