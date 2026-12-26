from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from flask import Blueprint
from app.models import User, Appointment, Treatment
from app.forms import TreatmentForm, DoctorProfileForm
from app.clinic import now
from functools import wraps
import json
bp = Blueprint('doctor', __name__)

def doctor_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'doctor':
            flash('You do not have permission to access this page.')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/dashboard')
@login_required
@doctor_required
def dashboard():
    appointments = Appointment.query.filter_by(doctor_id=current_user.doctor_profile.id).order_by(Appointment.date, Appointment.time).all()
    today = now().date()
    upcoming_appointments = [a for a in appointments if a.date >= today and a.status == 'Booked']
    
    # Parse availability
    availability = {}
    if current_user.doctor_profile.availability:
        try:
            availability = json.loads(current_user.doctor_profile.availability)
        except:
            availability = {'Legacy': current_user.doctor_profile.availability}
            
    return render_template('doctor/dashboard.html', appointments=upcoming_appointments, availability=availability)

@bp.route('/cancel_appointment/<int:appointment_id>')
@login_required
@doctor_required
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    if appointment.doctor_id != current_user.doctor_profile.id:
        flash('You cannot access this appointment.')
        return redirect(url_for('doctor.dashboard'))
        
    if appointment.status == 'Booked':
        appointment.status = 'Cancelled'
        db.session.commit()
        flash('Appointment cancelled.')
    
    return redirect(url_for('doctor.dashboard'))

@bp.route('/treatment/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
@doctor_required
def treatment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    if appointment.doctor_id != current_user.doctor_profile.id:
        flash('You cannot view this appointment.')
        return redirect(url_for('doctor.dashboard'))
        
    if appointment.status != 'Booked':
        flash('This appointment is already ' + appointment.status.lower() + '.')
        return redirect(url_for('doctor.dashboard'))
        
    form = TreatmentForm()
    if form.validate_on_submit():
        treatment = Treatment(appointment_id=appointment.id, 
                              diagnosis=form.diagnosis.data, 
                              prescription=form.prescription.data, 
                              notes=form.notes.data)
        appointment.status = 'Completed'
        db.session.add(treatment)
        db.session.commit()
        flash('Treatment recorded successfully.')
        return redirect(url_for('doctor.dashboard'))
        
    return render_template('doctor/treatment.html', title='Record Treatment', form=form, appointment=appointment)

@bp.route('/patient_history/<int:patient_id>')
@login_required
@doctor_required
def patient_history(patient_id):
    patient = User.query.get_or_404(patient_id)
    appointments = Appointment.query.filter_by(patient_id=patient.id, status='Completed').all()
    return render_template('doctor/patient_history.html', patient=patient, appointments=appointments)

@bp.route('/profile', methods=['GET', 'POST'])
@login_required
@doctor_required
def profile():
    form = DoctorProfileForm()
    if form.validate_on_submit():
        current_user.doctor_profile.specialization = form.specialization.data
        current_user.doctor_profile.bio = form.bio.data
        
        # Save availability as JSON
        availability_data = {
            'Monday': form.monday.data,
            'Tuesday': form.tuesday.data,
            'Wednesday': form.wednesday.data,
            'Thursday': form.thursday.data,
            'Friday': form.friday.data,
            'Saturday': form.saturday.data,
            'Sunday': form.sunday.data
        }
        current_user.doctor_profile.availability = json.dumps(availability_data)
        
        db.session.commit()
        flash('Profile updated.')
        return redirect(url_for('doctor.dashboard'))
    elif request.method == 'GET':
        form.specialization.data = current_user.doctor_profile.specialization
        form.bio.data = current_user.doctor_profile.bio
        
        # Load availability
        if current_user.doctor_profile.availability:
            try:
                data = json.loads(current_user.doctor_profile.availability)
                form.monday.data = data.get('Monday', '')
                form.tuesday.data = data.get('Tuesday', '')
                form.wednesday.data = data.get('Wednesday', '')
                form.thursday.data = data.get('Thursday', '')
                form.friday.data = data.get('Friday', '')
                form.saturday.data = data.get('Saturday', '')
                form.sunday.data = data.get('Sunday', '')
            except:
                pass # Legacy data or empty
                
    return render_template('doctor/profile.html', title='My Profile', form=form)
