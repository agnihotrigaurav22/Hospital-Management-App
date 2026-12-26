"""Made-up doctors, patients and visits, dated around today."""
import json
import random
from datetime import time, timedelta

from app.clinic import DAYS, day_slots, now
from app.models import Appointment, Doctor, Treatment, User

DEMO_USERS = {'patient': 'tara', 'doctor': 'dr.iyer', 'admin': 'frontdesk'}
WEEK, ALL = DAYS[:6], DAYS

DOCTORS = [
    ('Dr. Meera Iyer', 'dr.iyer', 'General medicine', 'Twelve years in family medicine. Speaks Tamil, Hindi and English.', ALL, '09:00', '17:00'),
    ('Dr. Sameer Khanna', 'dr.khanna', 'General medicine', 'Looks after long-term conditions such as diabetes and asthma.', WEEK, '11:00', '19:00'),
    ('Dr. Leena Dutta', 'dr.dutta', 'Heart', 'Heart check-ups, blood pressure and ECGs.', WEEK, '09:00', '15:00'),
    ('Dr. Arvind Rao', 'dr.rao', 'Heart', 'Sees people recovering after a heart procedure.', DAYS[1:6], '12:00', '18:00'),
    ('Dr. Nisha Paul', 'dr.paul', 'Children', 'Newborn care, growth and vaccinations.', ALL, '09:00', '14:00'),
    ('Dr. Omar Siddiqui', 'dr.siddiqui', 'Children', 'Allergies and asthma in children.', WEEK, '13:00', '19:00'),
    ('Dr. Kunal Shah', 'dr.shah', 'Bones and joints', 'Sports injuries, knees and shoulders.', WEEK, '10:00', '17:00'),
    ('Dr. Farah Ansari', 'dr.ansari', 'Skin', 'Eczema, acne and skin allergies.', WEEK, '09:30', '16:30'),
]
FIRST = ['Ravi', 'Anita', 'Mohit', 'Sunita', 'Joel', 'Kavya', 'Harish', 'Priya', 'Imran', 'Geeta', 'Dev', 'Lata', 'Vikram', 'Zoya', 'Suresh', 'Nandini', 'Arun', 'Mina',
         'Rohit', 'Usha', 'Kabir', 'Deepa', 'Farhan', 'Ira', 'Manoj']
LAST = ['Kulkarni', 'Joseph', 'Arora', 'Devi', 'Mathew', 'Reddy', 'Nair', 'Bose', 'Shaikh', 'Saxena', 'Malhotra', 'Hegde', 'Gill', 'Khan', 'Patil', 'Roy', 'Thomas', 'Chawla',
        'Yadav', 'Menon', 'Sethi', 'Jain', 'Ali', 'Desai', 'Verma']
# reason, diagnosis, medicines, advice
CASES = {
    'General medicine': [('Fever for three days', 'Viral fever', [('Paracetamol 500 mg', '101', 3)], 'Rest, and drink plenty of water. Come back if the fever lasts beyond three more days.'),
                         ('Sore throat and cough', 'Throat infection', [('Cetirizine 10 mg', '001', 5)], 'Warm salt water twice a day.'),
                         ('Always tired', 'Low iron', [('Iron and folic acid', '010', 30)], 'Repeat the blood test in six weeks.')],
    'Heart': [('Blood pressure check', 'High blood pressure', [('Amlodipine 5 mg', '100', 30)], 'Less salt, and a thirty-minute walk every day.'),
              ('Routine check-up', 'Healthy, no treatment needed', [], 'Come back in a year.')],
    'Children': [('Vaccination due', 'Vaccination given', [], 'A mild fever tonight is normal.'),
                 ('Wheezing at night', 'Mild asthma', [('Salbutamol inhaler', '001', 14)], 'Keep the bedroom free of dust.')],
    'Bones and joints': [('Twisted ankle', 'Ankle sprain', [('Ibuprofen 400 mg', '101', 5)], 'Keep it raised, and no running for three weeks.'),
                         ('Lower back pain', 'Muscle strain', [('Ibuprofen 400 mg', '101', 4)], 'Do the stretches on the sheet every morning.')],
    'Skin': [('Itchy rash on both arms', 'Eczema', [('Moisturising cream', '101', 30)], 'Use soap without perfume.'),
             ('Acne', 'Mild acne', [('Benzoyl peroxide gel', '001', 30)], 'It takes about six weeks to see a change.')],
}


def seed(session, admin_hash='!', when=None):
    """'!' is not a valid hash, so sample accounts can't be signed into with a password."""
    rng, current = random.Random(11), now(when)
    today = current.date()
    session.add(User(username='frontdesk', email='frontdesk@example.com', password_hash=admin_hash, role='admin', name='Front desk'))

    names = ['Tara Pillai'] + rng.sample([f'{f} {l}' for f in FIRST for l in LAST], 170)
    patients = []
    for i, name in enumerate(names):
        username = 'tara' if i == 0 else name.lower().replace(' ', '.')
        # Every third person is a child, so the children's doctors see children.
        age = 29 if i == 0 else rng.randint(1, 15) if i % 3 == 0 else rng.randint(19, 78)
        patients.append(User(username=username, email=f'{username}@example.com', password_hash='!', role='patient', name=name, phone=f'00000 {10000 + i * 137}',
                             address=f'{rng.randint(1, 90)} Example Road', age=age, gender='Female' if i == 0 else None))
    session.add_all(patients)

    doctors = []
    for name, username, department, bio, days, start, end in DOCTORS:
        profile = Doctor(specialization=department, bio=bio, availability=json.dumps({d: [start, end] for d in days}))
        session.add(User(username=username, email=f'{username}@example.com', password_hash='!', role='doctor', name=name, phone='00000 00000', doctor_profile=profile))
        doctors.append(profile)

    # Tara, the demo patient, has two past visits and one coming up.
    tara = patients[0]
    reserved = set()
    for doctor, offset, slot, case in [(doctors[0], -19, time(10, 30), 0), (doctors[7], -8, time(11), 0), (doctors[0], 1, time(10, 30), 2)]:
        day = today + timedelta(days=offset)
        while slot not in day_slots(doctor, day):
            day += timedelta(days=1 if offset > 0 else -1)
        reserved.add((doctors.index(doctor), day, slot))
        visit(session, tara, doctor, day, slot, CASES[doctor.specialization][case], done=offset < 0)

    seen = {}  # when each person was last given a visit, so nobody comes every day
    for offset in range(-8, 8):
        day = today + timedelta(days=offset)
        for d, doctor in enumerate(doctors):
            slots = day_slots(doctor, day)
            for n, slot in enumerate(slots):
                busy = .62 if offset <= 0 else .5 - offset * .05
                if (d, day, slot) in reserved or rng.random() > busy:
                    continue
                # The demo doctor always has a few people still waiting, whatever the time is.
                done = offset < 0 or (offset == 0 and slot < current.time() and not (d == 0 and n >= len(slots) - 6))
                child = doctor.specialization == 'Children'
                group = [p for p in patients[1:] if (p.age < 16) == child]
                someone = min(rng.sample(group, 12), key=lambda p: seen.get(p.name, -99))
                if seen.get(someone.name) == offset:
                    continue
                seen[someone.name] = offset
                visit(session, someone, doctor, day, slot, rng.choice(CASES[doctor.specialization]), done)
    session.commit()


def visit(session, patient, doctor, day, slot, case, done):
    reason, diagnosis, medicines, advice = case
    a = Appointment(patient=patient, doctor=doctor, date=day, time=slot, notes=reason, status='Completed' if done else 'Booked')
    if done:
        a.treatment = Treatment(diagnosis=diagnosis, notes=advice, prescription=json.dumps([dict(name=n, doses=d, days=t) for n, d, t in medicines]))
    session.add(a)
