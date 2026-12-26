from app import db, login
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

@login.user_loader
def load_user(id):
    return User.query.get(int(id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(255))
    role = db.Column(db.String(20)) # 'admin', 'doctor', 'patient'
    name = db.Column(db.String(64))
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10)) # 'Male', 'Female', 'Other'
    is_active = db.Column(db.Boolean, nullable=False, default=True) # False once a doctor is deleted

    # Relationships
    doctor_profile = db.relationship('Doctor', backref='user', uselist=False)
    appointments_as_patient = db.relationship('Appointment', foreign_keys='Appointment.patient_id', backref='patient', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return '<User {}>'.format(self.username)

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    specialization = db.Column(db.String(100))
    bio = db.Column(db.String(500))
    availability = db.Column(db.String(500)) # JSON string or simple text description

    appointments = db.relationship('Appointment', foreign_keys='Appointment.doctor_id', backref='doctor', lazy='dynamic')

    def __repr__(self):
        return '<Doctor {}>'.format(self.specialization)

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'))
    date = db.Column(db.Date)
    time = db.Column(db.Time)
    status = db.Column(db.String(20), default='Booked') # Booked, Completed, Cancelled
    notes = db.Column(db.String(500))

    treatment = db.relationship('Treatment', backref='appointment', uselist=False, cascade='all, delete-orphan')

    # The database itself refuses to give one time to two people
    __table_args__ = (db.Index('one_booking_per_time', 'doctor_id', 'date', 'time', unique=True,
                               sqlite_where=db.text("status != 'Cancelled'"), postgresql_where=db.text("status != 'Cancelled'")),)

    def __repr__(self):
        return '<Appointment {}>'.format(self.id)

class Treatment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'))
    diagnosis = db.Column(db.String(500))
    prescription = db.Column(db.String(500))
    notes = db.Column(db.String(500))

    def __repr__(self):
        return '<Treatment {}>'.format(self.id)
