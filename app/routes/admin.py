from datetime import time, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import db
from app.access import only
from app.clinic import DAYS, day_slots, now, slots_between
from app.forms import DoctorProfileForm, NewDoctorForm, PatientProfileForm
from app.models import Appointment, Doctor, User
from app.routes.doctor import chosen_day, read_hours

bp = Blueprint('admin', __name__)


@bp.get('/dashboard')
@only('admin')
def dashboard():
    day, columns = chosen_day(), list(slots_between(time(8), time(20)))
    visits = Appointment.query.filter(Appointment.date == day, Appointment.status != 'Cancelled').all()
    by_slot = {(v.doctor_id, v.time): v for v in visits}
    doctors = Doctor.query.join(User).filter(User.open).order_by(Doctor.specialization, User.name).all()
    rows = [(d, [(t, by_slot.get((d.id, t)), t in working) for t in columns]) for d in doctors for working in [set(day_slots(d, day))]]
    return render_template('admin/dashboard.html', rows=rows, columns=columns, day=day, one=timedelta(days=1), visits=visits,
                           waiting=sum(v.status == 'Booked' for v in visits))


@bp.get('/doctors')
@only('admin')
def doctors():
    return render_template('admin/doctors.html', doctors=Doctor.query.join(User).order_by(User.open.desc(), User.name).all())


@bp.route('/doctors/new', methods=['GET', 'POST'])
@only('admin')
def add_doctor():
    form = NewDoctorForm()
    if form.validate_on_submit():
        try:
            hours = read_hours(request.form)
        except ValueError as error:
            flash(str(error))
        else:
            user = User(username=form.username.data, email=form.email.data, role='doctor', name=form.name.data, phone=form.phone.data)
            user.set_password(form.password.data)
            user.doctor_profile = Doctor(specialization=form.specialization.data, bio=form.bio.data, availability=hours)
            db.session.add(user)
            db.session.commit()
            flash(f'{user.name} can now see patients.')
            return redirect(url_for('admin.doctors'))
    return render_template('form.html', title='Add a doctor', form=form, button='Add doctor', days=DAYS,
                           hours={d: ['09:00', '17:00'] for d in DAYS[:5]})


@bp.route('/doctors/<int:id>', methods=['GET', 'POST'])
@only('admin')
def edit_doctor(id):
    doctor = db.session.get(Doctor, id) or abort(404)
    form = DoctorProfileForm(obj=doctor)
    if form.validate_on_submit():
        try:
            doctor.availability = read_hours(request.form)
        except ValueError as error:
            flash(str(error))
            return redirect(url_for('admin.edit_doctor', id=id))
        form.populate_obj(doctor)
        db.session.commit()
        flash('Saved.')
        return redirect(url_for('admin.doctors'))
    return render_template('form.html', title=doctor.user.name, form=form, button='Save', hours=doctor.hours, days=DAYS)


@bp.get('/patients')
@only('admin')
def patients():
    q = request.args.get('q', '').strip()
    rows = User.query.filter_by(role='patient').order_by(User.open.desc(), User.name)
    if q:
        rows = rows.filter(User.name.icontains(q, autoescape=True) | User.phone.icontains(q, autoescape=True))
    return render_template('admin/patients.html', patients=rows.all(), q=q)


@bp.route('/patients/<int:id>', methods=['GET', 'POST'])
@only('admin')
def edit_patient(id):
    patient = db.session.get(User, id)
    if not patient or patient.role != 'patient':
        abort(404)
    form = PatientProfileForm(obj=patient)
    if form.validate_on_submit():
        form.populate_obj(patient)
        db.session.commit()
        flash('Saved.')
        return redirect(url_for('admin.patients'))
    return render_template('form.html', title=patient.name, form=form, button='Save')


@bp.post('/accounts/<int:id>')
@only('admin')
def set_open(id):
    """Closing an account cancels what is coming up but keeps every past record."""
    user = db.session.get(User, id)
    if not user or user.role == 'admin':
        abort(404)
    user.open = request.form.get('open') == '1'
    cancelled = 0
    if not user.open:
        mine = Appointment.patient_id == user.id if user.role == 'patient' else Appointment.doctor_id == user.doctor_profile.id
        for a in Appointment.query.filter(mine, Appointment.status == 'Booked', Appointment.date >= now().date()):
            a.status, cancelled = 'Cancelled', cancelled + 1
    db.session.commit()
    flash(f"{user.name}'s account is open again." if user.open else
          f"{user.name}'s account is closed" + (f' and {cancelled} coming visits were cancelled.' if cancelled else '.'))
    return redirect(url_for('admin.doctors' if user.role == 'doctor' else 'admin.patients'))


@bp.post('/cancel/<int:appointment_id>')
@only('admin')
def cancel(appointment_id):
    a = db.session.get(Appointment, appointment_id) or abort(404)
    if a.status == 'Booked':
        a.status = 'Cancelled'
        db.session.commit()
        flash(f"{a.patient.name}'s visit is cancelled.")
    return redirect(url_for('admin.dashboard', day=a.date))
