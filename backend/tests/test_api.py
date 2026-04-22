import uuid
from datetime import date, time, timedelta

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.appointment import Appointment


FUTURE_MONDAY = date(2026, 6, 1)


class TestGetSlots:
    @pytest.mark.asyncio
    async def test_returns_weekly_schedule(self, client: AsyncClient):
        resp = await client.get(f"/api/v1/slots?week_start={FUTURE_MONDAY.isoformat()}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["week_start"] == FUTURE_MONDAY.isoformat()
        assert len(data["days"]) == 6

    @pytest.mark.asyncio
    async def test_rejects_non_monday(self, client: AsyncClient):
        tuesday = date(2026, 6, 2)
        resp = await client.get(f"/api/v1/slots?week_start={tuesday.isoformat()}")
        assert resp.status_code == 400

    @pytest.mark.asyncio
    async def test_rejects_past_week(self, client: AsyncClient):
        past = date(2020, 1, 6)
        resp = await client.get(f"/api/v1/slots?week_start={past.isoformat()}")
        assert resp.status_code == 400

    @pytest.mark.asyncio
    async def test_rejects_too_far_future(self, client: AsyncClient):
        far_future = date(2027, 6, 7)
        resp = await client.get(f"/api/v1/slots?week_start={far_future.isoformat()}")
        assert resp.status_code == 400


class TestCreateAppointment:
    @pytest.mark.asyncio
    async def test_creates_appointment(self, client: AsyncClient):
        resp = await client.post("/api/v1/appointments", json={
            "full_name": "Rob Romano",
            "phone": "212-555-1234",
            "appointment_date": FUTURE_MONDAY.isoformat(),
            "start_time": "10:00:00",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["full_name"] == "Rob Romano"
        assert data["phone_normalized"] == "+12125551234"
        assert data["appointment_date"] == FUTURE_MONDAY.isoformat()

    @pytest.mark.asyncio
    async def test_409_on_duplicate_slot(self, client: AsyncClient, db_session: AsyncSession):
        appt = Appointment(
            full_name="Jane Doe",
            phone_normalized="+19175559999",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(appt)
        await db_session.commit()

        resp = await client.post("/api/v1/appointments", json={
            "full_name": "Rob Romano",
            "phone": "212-555-1234",
            "appointment_date": FUTURE_MONDAY.isoformat(),
            "start_time": "10:00:00",
        })
        assert resp.status_code == 409

    @pytest.mark.asyncio
    async def test_409_on_existing_user_appointment(self, client: AsyncClient, db_session: AsyncSession):
        appt = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(appt)
        await db_session.commit()

        resp = await client.post("/api/v1/appointments", json={
            "full_name": "Rob Romano",
            "phone": "212-555-1234",
            "appointment_date": (FUTURE_MONDAY + timedelta(days=1)).isoformat(),
            "start_time": "14:00:00",
        })
        assert resp.status_code == 409
        assert "existing_appointment" in resp.json()["detail"]

    @pytest.mark.asyncio
    async def test_400_on_missing_name(self, client: AsyncClient):
        resp = await client.post("/api/v1/appointments", json={
            "full_name": "",
            "phone": "212-555-1234",
            "appointment_date": FUTURE_MONDAY.isoformat(),
            "start_time": "10:00:00",
        })
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_400_on_invalid_phone(self, client: AsyncClient):
        resp = await client.post("/api/v1/appointments", json={
            "full_name": "Rob Romano",
            "phone": "abc",
            "appointment_date": FUTURE_MONDAY.isoformat(),
            "start_time": "10:00:00",
        })
        assert resp.status_code == 400


class TestLookupAppointment:
    @pytest.mark.asyncio
    async def test_finds_appointment(self, client: AsyncClient, db_session: AsyncSession):
        appt = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(appt)
        await db_session.commit()

        resp = await client.get(
            "/api/v1/appointments/lookup",
            params={"full_name": "Rob Romano", "phone": "212-555-1234"},
        )
        assert resp.status_code == 200
        assert resp.json()["full_name"] == "Rob Romano"

    @pytest.mark.asyncio
    async def test_returns_null_when_not_found(self, client: AsyncClient):
        resp = await client.get(
            "/api/v1/appointments/lookup",
            params={"full_name": "Nobody", "phone": "212-555-0000"},
        )
        assert resp.status_code == 200
        assert resp.json() is None


class TestCancelAppointment:
    @pytest.mark.asyncio
    async def test_cancels_successfully(self, client: AsyncClient, db_session: AsyncSession):
        appt = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(appt)
        await db_session.commit()

        resp = await client.delete(
            f"/api/v1/appointments/{appt.id}",
            params={"full_name": "Rob Romano", "phone": "212-555-1234"},
        )
        assert resp.status_code == 204

    @pytest.mark.asyncio
    async def test_404_when_not_found(self, client: AsyncClient):
        fake_id = uuid.uuid4()
        resp = await client.delete(
            f"/api/v1/appointments/{fake_id}",
            params={"full_name": "Rob Romano", "phone": "212-555-1234"},
        )
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_403_wrong_credentials(self, client: AsyncClient, db_session: AsyncSession):
        appt = Appointment(
            full_name="Rob Romano",
            phone_normalized="+12125551234",
            appointment_date=FUTURE_MONDAY,
            start_time=time(10, 0),
        )
        db_session.add(appt)
        await db_session.commit()

        resp = await client.delete(
            f"/api/v1/appointments/{appt.id}",
            params={"full_name": "Wrong Name", "phone": "917-555-9999"},
        )
        assert resp.status_code == 403
