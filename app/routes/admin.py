from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from flask import Blueprint
from app.models import User, Doctor, Appointment, Treatment
from app.clinic import now
from app.forms import RegistrationForm, DoctorProfileForm, PatientProfileForm
from functools import wraps

bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('You do not have permission to access this page.')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    doctors = User.query.filter_by(role='doctor', is_active=True).all()
    patients = User.query.filter_by(role='patient').all()
    appointments = Appointment.query.order_by(Appointment.date.desc()).all()
    
    doctor_count = len(doctors)
    patient_count = len(patients)
    appointment_count = len(appointments)
    
    # Search Logic
    search_query = request.args.get('q')
    if search_query:
        doctors = User.query.filter(User.role == 'doctor', User.is_active, (User.name.ilike(f'%{search_query}%') | User.username.ilike(f'%{search_query}%'))).all()
        patients = User.query.filter(User.role == 'patient', (User.name.ilike(f'%{search_query}%') | User.username.ilike(f'%{search_query}%') | User.phone.ilike(f'%{search_query}%'))).all()
    
    return render_template('admin/dashboard.html', 
                           doctor_count=doctor_count, 
                           patient_count=patient_count, 
                           appointment_count=appointment_count,
                           doctors=doctors,
                           patients=patients,
                           appointments=appointments,
                           search_query=search_query)

@bp.route('/doctors')
@login_required
@admin_required
def doctors():
    doctors = User.query.filter_by(role='doctor', is_active=True).all()
    return render_template('admin/doctors.html', doctors=doctors)

@bp.route('/add_doctor', methods=['GET', 'POST'])
@login_required
@admin_required
def add_doctor():
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, 
                    role='doctor', name=form.name.data, 
                    phone=form.phone.data, address=form.address.data)
        user.set_password(form.password.data)
        
        # Create empty doctor profile
        doctor_profile = Doctor(specialization='General', bio='', availability='')
        user.doctor_profile = doctor_profile
        
        db.session.add(user)
        db.session.add(doctor_profile)
        db.session.commit()
        flash('New doctor added successfully!')
        return redirect(url_for('admin.doctors'))
    return render_template('admin/add_doctor.html', title='Add Doctor', form=form)

@bp.route('/edit_doctor/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_doctor(id):
    import json
    doctor_user = User.query.get_or_404(id)
    if doctor_user.role != 'doctor':
        flash('Invalid doctor ID')
        return redirect(url_for('admin.doctors'))
        
    form = DoctorProfileForm()
    if form.validate_on_submit():
        doctor_user.doctor_profile.specialization = form.specialization.data
        doctor_user.doctor_profile.bio = form.bio.data
        
        # Store weekly availability as JSON
        availability_data = {
            'Monday': form.monday.data,
            'Tuesday': form.tuesday.data,
            'Wednesday': form.wednesday.data,
            'Thursday': form.thursday.data,
            'Friday': form.friday.data,
            'Saturday': form.saturday.data,
            'Sunday': form.sunday.data
        }
        # Remove empty days
        availability_data = {day: time for day, time in availability_data.items() if time}
        doctor_user.doctor_profile.availability = json.dumps(availability_data)
        
        db.session.commit()
        flash('Doctor profile updated.')
        return redirect(url_for('admin.doctors'))
    elif request.method == 'GET':
        form.specialization.data = doctor_user.doctor_profile.specialization
        form.bio.data = doctor_user.doctor_profile.bio
        
        # Load availability from JSON
        try:
            availability = json.loads(doctor_user.doctor_profile.availability or '{}')
            form.monday.data = availability.get('Monday', '')
            form.tuesday.data = availability.get('Tuesday', '')
            form.wednesday.data = availability.get('Wednesday', '')
            form.thursday.data = availability.get('Thursday', '')
            form.friday.data = availability.get('Friday', '')
            form.saturday.data = availability.get('Saturday', '')
            form.sunday.data = availability.get('Sunday', '')
        except:
            # If old format or invalid JSON, leave fields empty
            pass
        
    return render_template('admin/edit_doctor.html', title='Edit Doctor', form=form, doctor=doctor_user)

@bp.route('/delete_doctor/<int:id>')
@login_required
@admin_required
def delete_doctor(id):
    doctor_user = User.query.get_or_404(id)
    if doctor_user.role == 'doctor':
        # Keep the record, because patients' past visits still name this doctor
        doctor_user.is_active = False
        for appt in doctor_user.doctor_profile.appointments.filter_by(status='Booked').filter(Appointment.date >= now().date()):
            appt.status = 'Cancelled'
        db.session.commit()
        flash('Doctor deleted.')
    return redirect(url_for('admin.doctors'))

@bp.route('/appointments')
@login_required
@admin_required
def appointments():
    appointments = Appointment.query.all()
    return render_template('admin/appointments.html', appointments=appointments)

@bp.route('/patients')
@login_required
@admin_required
def patients():
    patients = User.query.filter_by(role='patient').all()
    return render_template('admin/patients.html', patients=patients)

@bp.route('/edit_patient/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_patient(id):
    patient = User.query.get_or_404(id)
    if patient.role != 'patient':
        flash('Invalid patient ID')
        return redirect(url_for('admin.patients'))
    
    form = PatientProfileForm()
    if form.validate_on_submit():
        patient.name = form.name.data
        patient.phone = form.phone.data
        patient.address = form.address.data
        db.session.commit()
        flash('Patient profile updated.')
        return redirect(url_for('admin.patients'))
    elif request.method == 'GET':
        form.name.data = patient.name
        form.phone.data = patient.phone
        form.address.data = patient.address
        
    return render_template('admin/edit_patient.html', title='Edit Patient', form=form, patient=patient)

@bp.route('/delete_patient/<int:id>')
@login_required
@admin_required
def delete_patient(id):
    patient = User.query.get_or_404(id)
    if patient.role == 'patient':
        # Delete appointments first to avoid foreign key constraint issues if not cascaded
        appointments = Appointment.query.filter_by(patient_id=patient.id).all()
        for appt in appointments:
            db.session.delete(appt)
        db.session.delete(patient)
        db.session.commit()
        flash('Patient deleted.')
    return redirect(url_for('admin.patients'))
