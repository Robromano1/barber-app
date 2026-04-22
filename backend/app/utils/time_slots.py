from datetime import date, time, datetime, timedelta
from zoneinfo import ZoneInfo

BARBER_TZ = ZoneInfo("America/New_York")
OPEN_TIME = time(6, 0)
CLOSE_TIME = time(20, 0)
SLOT_DURATION_MINUTES = 20
WORKING_DAYS = {0, 1, 2, 3, 4, 5}  # Monday through Saturday


def get_now_est() -> datetime:
    return datetime.now(BARBER_TZ)


def generate_slots(target_date: date) -> list[time]:
    if target_date.weekday() not in WORKING_DAYS:
        return []

    slots = []
    current = datetime.combine(target_date, OPEN_TIME)
    end = datetime.combine(target_date, CLOSE_TIME)
    while current < end:
        slots.append(current.time())
        current += timedelta(minutes=SLOT_DURATION_MINUTES)
    return slots


def get_current_week_monday(reference: date) -> date:
    return reference - timedelta(days=reference.weekday())


def get_max_week_start(today: date) -> date:
    three_months_out = today + timedelta(days=90)
    return get_current_week_monday(three_months_out)


def is_valid_week_start(week_start: date, today: date) -> bool:
    if week_start.weekday() != 0:
        return False

    current_monday = get_current_week_monday(today)
    if week_start < current_monday:
        return False

    max_monday = get_max_week_start(today)
    if week_start > max_monday:
        return False

    return True
