from datetime import date, datetime, time, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from app import db
from app.access import only
from app.clinic import day_slots, free_slots, next_free, now, taken_slots
from app.forms import PatientProfileForm
from app.models import Appointment, Doctor, User

bp = Blueprint('patient', __name__)
DAYS_AHEAD = 14


@bp.get('/dashboard')
@only('patient')
def dashboard():
    current = now()
    coming = [a for a in current_user.appointments if a.status == 'Booked' and datetime.combine(a.date, a.time) + timedelta(minutes=30) > current]
    past = [a for a in reversed(current_user.appointments) if a.status == 'Completed']
    return render_template('patient/dashboard.html', coming=coming, past=past)


@bp.get('/doctors')
@only('patient')
def doctors():
    chosen = request.args.get('department', '')
    rows = Doctor.query.join(User).filter(User.open).order_by(Doctor.specialization, User.name)
    if chosen:
        rows = rows.filter(Doctor.specialization == chosen)
    return render_template('patient/doctors.html', doctors=[(d, next_free(d)) for d in rows], chosen=chosen)


@bp.route('/book/<int:doctor_id>', methods=['GET', 'POST'])
@only('patient')
def book(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor or not doctor.user.open:
        abort(404)
    today = now().date()
    taken = taken_slots(doctor, today, today + timedelta(days=DAYS_AHEAD))
    days = [(day, free_slots(doctor, day, taken), bool(day_slots(doctor, day))) for day in (today + timedelta(days=n) for n in range(DAYS_AHEAD))]

    if request.method == 'POST':
        try:
            day, slot = date.fromisoformat(request.form.get('date', '')), time.fromisoformat(request.form.get('time', ''))
        except ValueError:
            flash('Pick a time first.')
            return redirect(url_for('patient.book', doctor_id=doctor.id))
        if slot not in {d: free for d, free, _ in days}.get(day, []):
            flash('That time has just gone. Please pick another.')
            return redirect(url_for('patient.book', doctor_id=doctor.id))
        clash = Appointment.query.filter_by(patient_id=current_user.id, date=day, time=slot, status='Booked').first()
        if clash:
            flash(f'You are already seeing {clash.doctor.user.name} at that time.')
            return redirect(url_for('patient.book', doctor_id=doctor.id))
        db.session.add(Appointment(patient_id=current_user.id, doctor_id=doctor.id, date=day, time=slot, notes=request.form.get('notes', '').strip()[:500]))
        try:
            db.session.commit()
        except IntegrityError:  # someone else took it a moment ago
            db.session.rollback()
            flash('That time has just gone. Please pick another.')
            return redirect(url_for('patient.book', doctor_id=doctor_id))
        flash('Your appointment is booked.')
        return redirect(url_for('patient.dashboard'))
    return render_template('patient/book.html', doctor=doctor, days=days, noon=time(12))


@bp.post('/cancel/<int:appointment_id>')
@only('patient')
def cancel(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment or appointment.patient_id != current_user.id:
        abort(404)
    if appointment.status == 'Booked':
        appointment.status = 'Cancelled'
        db.session.commit()
        flash('Your appointment is cancelled.')
    return redirect(url_for('patient.dashboard'))


@bp.route('/profile', methods=['GET', 'POST'])
@only('patient')
def profile():
    form = PatientProfileForm(obj=current_user)
    if form.validate_on_submit():
        form.populate_obj(current_user)
        db.session.commit()
        flash('Saved.')
        return redirect(url_for('patient.profile'))
    return render_template('form.html', title='Your details', form=form, button='Save')
