from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from flask import Blueprint
from app.models import User, Doctor, Appointment
from app.forms import AppointmentForm
from functools import wraps
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from app.clinic import now

bp = Blueprint('patient', __name__)

def patient_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'patient':
            flash('You do not have permission to access this page.')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/dashboard')
@login_required
@patient_required
def dashboard():
    appointments = Appointment.query.filter_by(patient_id=current_user.id).order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    today = now().date()
    upcoming = [a for a in appointments if a.date >= today and a.status == 'Booked']
    past = [a for a in appointments if a.date < today or a.status != 'Booked']
    
    # Get available specializations
    specializations = db.session.query(Doctor.specialization).join(Doctor.user).filter(User.is_active).distinct().all()
    specializations = [s[0] for s in specializations]
    
    return render_template('patient/dashboard.html', upcoming=upcoming, past=past, specializations=specializations)

@bp.route('/search_doctors')
@login_required
@patient_required
def search_doctors():
    import json
    specialization = request.args.get('specialization')
    if specialization:
        doctors = Doctor.query.join(Doctor.user).filter(User.is_active, Doctor.specialization.ilike(f'%{specialization}%')).all()
    else:
        doctors = Doctor.query.join(Doctor.user).filter(User.is_active).all()
    
    # Parse availability for each doctor
    doctors_with_availability = []
    for doctor in doctors:
        availability = {}
        if doctor.availability:
            try:
                availability = json.loads(doctor.availability)
            except:
                availability = {'Legacy': doctor.availability}
        doctors_with_availability.append({
            'doctor': doctor,
            'availability': availability
        })
    
    # Get unique specializations for dropdown
    specializations = db.session.query(Doctor.specialization).join(Doctor.user).filter(User.is_active).distinct().all()
    specializations = [s[0] for s in specializations]
    
    return render_template('patient/search_doctors.html', doctors_data=doctors_with_availability, specializations=specializations)

@bp.route('/book_appointment/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
@patient_required
def book_appointment(doctor_id):
    import json
    doctor = Doctor.query.join(Doctor.user).filter(User.is_active, Doctor.id == doctor_id).first_or_404()
    form = AppointmentForm()
    
    # Parse availability
    availability = {}
    if doctor.availability:
        try:
            availability = json.loads(doctor.availability)
        except:
            availability = {'Legacy': doctor.availability}
    
    # Pre-select doctor in form (although we don't show the select field in this specific view usually, but for consistency)
    form.doctor.choices = [(d.id, d.user.name) for d in Doctor.query.all() if d.user]
    form.doctor.data = doctor.id
    
    if form.validate_on_submit():
        # Check for existing appointment at same time
        existing = Appointment.query.filter_by(doctor_id=doctor.id, date=form.date.data, time=form.time.data, status='Booked').first()
        weekday = form.date.data.strftime('%A')
        if existing:
            flash('Doctor is already booked at this time. Please choose another slot.')
        elif datetime.combine(form.date.data, form.time.data) <= now():
            flash('That time has already passed. Please choose a later one.')
        elif 'Legacy' not in availability and any(availability.values()) and not availability.get(weekday):
            flash(f'Doctor is not available on {weekday}. Please choose another day.')
        else:
            appointment = Appointment(patient_id=current_user.id, 
                                      doctor_id=doctor.id, 
                                      date=form.date.data, 
                                      time=form.time.data, 
                                      notes=form.notes.data)
            db.session.add(appointment)
            try:
                db.session.commit()
            except IntegrityError:
                # Someone else booked it a moment ago
                db.session.rollback()
                flash('Doctor is already booked at this time. Please choose another slot.')
                return redirect(url_for('patient.book_appointment', doctor_id=doctor_id))
            flash('Appointment booked successfully!')
            return redirect(url_for('patient.dashboard'))
            
    return render_template('patient/book_appointment.html', title='Book Appointment', form=form, doctor=doctor, availability=availability)

@bp.route('/cancel_appointment/<int:appointment_id>')
@login_required
@patient_required
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    if appointment.patient_id != current_user.id:
        flash('Invalid appointment.')
        return redirect(url_for('patient.dashboard'))
        
    if appointment.status == 'Booked':
        appointment.status = 'Cancelled'
        db.session.commit()
        flash('Appointment cancelled.')
    
    return redirect(url_for('patient.dashboard'))

@bp.route('/history')
@login_required
@patient_required
def history():
    appointments = Appointment.query.filter_by(patient_id=current_user.id, status='Completed').order_by(Appointment.date.desc()).all()
    return render_template('patient/history.html', appointments=appointments)

@bp.route('/profile', methods=['GET', 'POST'])
@login_required
@patient_required
def profile():
    from app.forms import PatientProfileForm
    form = PatientProfileForm()
    if form.validate_on_submit():
        current_user.name = form.name.data
        current_user.phone = form.phone.data
        current_user.address = form.address.data
        current_user.age = form.age.data
        current_user.gender = form.gender.data
        db.session.commit()
        flash('Profile updated.')
        return redirect(url_for('patient.dashboard'))
    elif request.method == 'GET':
        form.name.data = current_user.name
        form.phone.data = current_user.phone
        form.address.data = current_user.address
        form.age.data = current_user.age
        form.gender.data = current_user.gender
    return render_template('patient/profile.html', title='My Profile', form=form)
