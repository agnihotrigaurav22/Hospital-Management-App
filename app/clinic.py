"""Departments, opening hours and which half hours are free."""
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from flask import current_app

SLOT = timedelta(minutes=30)
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

# The colour is the line painted on the floor.
DEPARTMENTS = {
    'General medicine': dict(colour='#12875b', about='Fevers, tiredness and anything you are not sure about'),
    'Heart': dict(colour='#d8273c', about='Chest pain, blood pressure and check-ups'),
    'Children': dict(colour='#f2b600', about='Newborns to sixteen-year-olds, and vaccinations'),
    'Bones and joints': dict(colour='#1d62d1', about='Breaks, sprains, backs and knees'),
    'Skin': dict(colour='#ee7a1c', about='Rashes, acne, moles and allergies'),
}


def now(utc=None):
    """The time on the hospital's clock, without a zone. Pass a UTC time to convert that instead."""
    moment = utc.replace(tzinfo=timezone.utc) if utc else datetime.now(timezone.utc)
    return moment.astimezone(ZoneInfo(current_app.config['TIMEZONE'])).replace(tzinfo=None)


def slots_between(start, end):
    moment, last = datetime.combine(date.min, start), datetime.combine(date.min, end)
    while moment + SLOT <= last:
        yield moment.time()
        moment += SLOT


def day_slots(doctor, day):
    """Every half hour this doctor works on this day."""
    hours = doctor.hours.get(DAYS[day.weekday()])
    return list(slots_between(time.fromisoformat(hours[0]), time.fromisoformat(hours[1]))) if hours else []


def free_slots(doctor, day, taken):
    current = now()
    return [s for s in day_slots(doctor, day) if (day, s) not in taken and datetime.combine(day, s) > current]


def taken_slots(doctor, first, last):
    from app.models import Appointment
    rows = Appointment.query.filter(Appointment.doctor_id == doctor.id, Appointment.status != 'Cancelled',
                                    Appointment.date.between(first, last))
    return {(a.date, a.time) for a in rows}


def next_free(doctor, days=14):
    today = now().date()
    taken = taken_slots(doctor, today, today + timedelta(days=days))
    for n in range(days):
        day = today + timedelta(days=n)
        free = free_slots(doctor, day, taken)
        if free:
            return day, free[0]
    return None


def clock(moment):
    return f"{moment.hour % 12 or 12}:{moment.minute:02d} {'am' if moment.hour < 12 else 'pm'}"


def nice_day(day):
    gap = (day - now().date()).days
    names = {0: 'Today', 1: 'Tomorrow', -1: 'Yesterday'}
    if gap in names:
        return names[gap]
    text = f'{day:%a} {day.day} {day:%b}'
    return text if day.year == now().year or abs(gap) < 90 else f'{text} {day.year}'
