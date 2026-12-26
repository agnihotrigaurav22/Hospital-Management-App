"""Made-up doctors, patients and appointments, dated around today."""
import json
import random
from datetime import datetime, time, timedelta

from werkzeug.security import generate_password_hash

from app.clinic import now
from app.models import Appointment, Doctor, Treatment, User

DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

# name, username, specialization, bio, working days, first hour, last hour
DOCTORS = [
    ('Gregory House', 'dr_house', 'General Medicine', 'Finds the cause when nobody else can.', DAYS, 9, 17),
    ('Leena Dutta', 'dr_dutta', 'Cardiology', 'Heart check-ups, blood pressure and ECGs.', DAYS[:6], 9, 15),
    ('Nisha Paul', 'dr_paul', 'Pediatrics', 'Newborn care, growth and vaccinations.', DAYS[:6], 9, 14),
    ('Kunal Shah', 'dr_shah', 'Orthopedics', 'Sports injuries, knees and shoulders.', DAYS[:5], 10, 17),
    ('Farah Ansari', 'dr_ansari', 'Dermatology', 'Eczema, acne and skin allergies.', DAYS[1:6], 10, 16),
]
PATIENTS = ['Tara Pillai', 'Ravi Kulkarni', 'Anita Joseph', 'Mohit Arora', 'Sunita Devi', 'Joel Mathew', 'Kavya Reddy', 'Harish Nair', 'Priya Bose', 'Imran Shaikh',
            'Geeta Saxena', 'Dev Malhotra', 'Lata Hegde', 'Vikram Gill', 'Zoya Khan', 'Suresh Patil', 'Nandini Roy', 'Arun Thomas', 'Mina Chawla', 'Rohit Yadav']
# reason, diagnosis, prescription, advice
CASES = {
    'General Medicine': [('Fever for three days', 'Viral fever', 'Paracetamol 500 mg, twice a day for 3 days', 'Rest and drink plenty of water.'),
                         ('Always tired', 'Low iron', 'Iron and folic acid, once a day for 30 days', 'Repeat the blood test in six weeks.')],
    'Cardiology': [('Blood pressure check', 'High blood pressure', 'Amlodipine 5 mg, every morning for 30 days', 'Less salt, and a 30 minute walk every day.')],
    'Pediatrics': [('Wheezing at night', 'Mild asthma', 'Salbutamol inhaler, when needed', 'Keep the bedroom free of dust.')],
    'Orthopedics': [('Twisted ankle', 'Ankle sprain', 'Ibuprofen 400 mg, twice a day for 5 days', 'No running for three weeks.')],
    'Dermatology': [('Itchy rash on both arms', 'Eczema', 'Moisturising cream, morning and night', 'Use soap without perfume.')],
}


def label(hour):
    return datetime(2000, 1, 1, hour).strftime('%I:%M %p').lstrip('0')


def seed(session, admin_password='admin123', when=None):
    """You can sign in as admin, dr_house and patient_zero. '!' is not a valid hash, so the others can't be used."""
    rng, current = random.Random(11), now(when)
    today = current.date()
    session.add(User(username='admin', email='admin@example.com', password_hash=generate_password_hash(admin_password), role='admin', name='Super Admin'))

    patients = []
    for i, name in enumerate(PATIENTS):
        username = 'patient_zero' if i == 0 else name.lower().replace(' ', '.')
        patients.append(User(username=username, email=f'{username}@example.com', role='patient', name=name, phone=f'00000 {10000 + i * 137}',
                             password_hash=generate_password_hash('password123') if i == 0 else '!',
                             address=f'{rng.randint(1, 90)} Example Road', age=29 if i == 0 else rng.randint(5, 78)))
    session.add_all(patients)

    for number, (name, username, specialization, bio, days, start, end) in enumerate(DOCTORS):
        hours = f'{label(start)} - {label(end)}'
        doctor = Doctor(specialization=specialization, bio=bio, availability=json.dumps({day: hours for day in days}))
        session.add(User(username=username, email=f'{username}@example.com', role='doctor', name=name, phone='00000 00000', address='City Hospital',
                         password_hash=generate_password_hash('password123') if number == 0 else '!', doctor_profile=doctor))
        for offset in range(-10, 8):
            day = today + timedelta(days=offset)
            if DAYS[day.weekday()] not in days:
                continue
            for hour in sorted(rng.sample(range(start, end), 2)):
                done = datetime.combine(day, time(hour)) < current
                status = 'Cancelled' if rng.random() < .08 else 'Completed' if done else 'Booked'
                book(session, rng.choice(patients[1:]), doctor, day, time(hour), status, rng.choice(CASES[specialization]))
        # The demo patient has seen two doctors and has one visit coming up. These half hours are never used above.
        if number in (0, 4):
            book(session, patients[0], doctor, working_day(today - timedelta(days=5 + number), days), time(11, 30), 'Completed', CASES[specialization][0])
        if number == 1:
            book(session, patients[0], doctor, working_day(today + timedelta(days=2), days), time(10, 30), 'Booked', CASES[specialization][0])
    session.commit()


def working_day(day, days):
    while DAYS[day.weekday()] not in days:
        day += timedelta(days=1)
    return day


def book(session, patient, doctor, day, slot, status, case):
    reason, diagnosis, prescription, advice = case
    appointment = Appointment(patient=patient, doctor=doctor, date=day, time=slot, notes=reason, status=status)
    if status == 'Completed':
        appointment.treatment = Treatment(diagnosis=diagnosis, prescription=prescription, notes=advice)
    session.add(appointment)
