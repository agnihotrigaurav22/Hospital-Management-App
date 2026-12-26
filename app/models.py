import json

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login
from app.clinic import DEPARTMENTS


@login.user_loader
def load_user(id):
    return db.session.get(User, int(id))


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, doctor, patient
    name = db.Column(db.String(64), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    open = db.Column(db.Boolean, nullable=False, default=True)  # closed accounts keep their records

    doctor_profile = db.relationship('Doctor', back_populates='user', uselist=False)
    appointments = db.relationship('Appointment', back_populates='patient', order_by='Appointment.date, Appointment.time')

    @property
    def is_active(self):
        return self.open

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    bio = db.Column(db.String(500), default='')
    availability = db.Column(db.String(500), default='{}')  # {"Monday": ["09:00", "17:00"]}

    user = db.relationship('User', back_populates='doctor_profile')
    appointments = db.relationship('Appointment', back_populates='doctor')

    @property
    def hours(self):
        return json.loads(self.availability or '{}')

    @property
    def colour(self):
        return DEPARTMENTS.get(self.specialization, {}).get('colour', '#5b6b66')


class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Booked')  # Booked, Completed, Cancelled
    notes = db.Column(db.String(500), default='')

    patient = db.relationship('User', back_populates='appointments')
    doctor = db.relationship('Doctor', back_populates='appointments')
    treatment = db.relationship('Treatment', back_populates='appointment', uselist=False)

    # The database itself refuses to put two people in the same half hour.
    __table_args__ = (db.Index('one_person_per_slot', 'doctor_id', 'date', 'time', unique=True,
                               sqlite_where=db.text("status != 'Cancelled'"), postgresql_where=db.text("status != 'Cancelled'")),)


class Treatment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), unique=True, nullable=False)
    diagnosis = db.Column(db.String(500), nullable=False)
    prescription = db.Column(db.Text, default='[]')  # [{"name": ..., "doses": "101", "days": 5}]
    notes = db.Column(db.String(500), default='')

    appointment = db.relationship('Appointment', back_populates='treatment')

    @property
    def medicines(self):
        return json.loads(self.prescription or '[]')
