import json
from datetime import date, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from app import db
from app.access import only
from app.clinic import DAYS, now
from app.forms import DoctorProfileForm, TreatmentForm
from app.models import Appointment, Treatment, User

bp = Blueprint('doctor', __name__)


def chosen_day():
    try:
        return date.fromisoformat(request.args.get('day', ''))
    except ValueError:
        return now().date()


def read_hours(form):
    """Reads Monday_from and Monday_to and so on. A day left empty is a day off."""
    hours = {}
    for day in DAYS:
        start, end = form.get(f'{day}_from', ''), form.get(f'{day}_to', '')
        if start and end:
            if start >= end:
                raise ValueError(f'{day} should end after it starts.')
            hours[day] = [start[:5], end[:5]]
    return json.dumps(hours)


def read_medicines(form):
    medicines = []
    for name, doses, days in zip(form.getlist('medicine'), form.getlist('doses'), form.getlist('days')):
        if name.strip():
            doses = ''.join('1' if c == '1' else '0' for c in doses[:3].ljust(3, '0'))
            medicines.append(dict(name=name.strip()[:100], doses=doses, days=max(1, min(365, int(days) if days.isdigit() else 5))))
    return json.dumps(medicines[:20])


@bp.get('/dashboard')
@only('doctor')
def dashboard():
    day = chosen_day()
    visits = (Appointment.query.filter_by(doctor_id=current_user.doctor_profile.id, date=day)
              .filter(Appointment.status != 'Cancelled').order_by(Appointment.time).all())
    return render_template('doctor/dashboard.html', visits=visits, day=day, one=timedelta(days=1),
                           up_next=next((v for v in visits if v.status == 'Booked'), None))


def own_appointment(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment or appointment.doctor_id != current_user.doctor_profile.id:
        abort(404)
    return appointment


@bp.post('/cancel/<int:appointment_id>')
@only('doctor')
def cancel(appointment_id):
    appointment = own_appointment(appointment_id)
    if appointment.status == 'Booked':
        appointment.status = 'Cancelled'
        db.session.commit()
        flash(f"{appointment.patient.name}'s visit is cancelled.")
    return redirect(url_for('doctor.dashboard', day=appointment.date))


@bp.route('/visit/<int:appointment_id>', methods=['GET', 'POST'])
@only('doctor')
def visit(appointment_id):
    appointment = own_appointment(appointment_id)
    if appointment.status == 'Cancelled':
        abort(404)
    form = TreatmentForm(obj=appointment.treatment)
    if form.validate_on_submit():
        treatment = appointment.treatment or Treatment(appointment=appointment)
        treatment.diagnosis, treatment.notes = form.diagnosis.data, form.notes.data
        treatment.prescription = read_medicines(request.form)
        appointment.status = 'Completed'
        db.session.add(treatment)
        db.session.commit()
        flash(f'{appointment.patient.name} is done. The prescription is on their account.')
        return redirect(url_for('doctor.dashboard', day=appointment.date))
    history = [a for a in reversed(appointment.patient.appointments) if a.status == 'Completed' and a.id != appointment.id]
    return render_template('doctor/visit.html', form=form, a=appointment, history=history)


@bp.route('/profile', methods=['GET', 'POST'])
@only('doctor')
def profile():
    doctor = current_user.doctor_profile
    form = DoctorProfileForm(obj=doctor)
    if form.validate_on_submit():
        try:
            doctor.availability = read_hours(request.form)
        except ValueError as error:
            flash(str(error))
            return redirect(url_for('doctor.profile'))
        form.populate_obj(doctor)
        db.session.commit()
        flash('Saved.')
        return redirect(url_for('doctor.profile'))
    return render_template('form.html', title='Your profile and hours', form=form, button='Save', hours=doctor.hours, days=DAYS)
