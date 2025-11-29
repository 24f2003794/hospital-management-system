from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime, date
from app import db
from app.models import User, Patient, Doctor, Appointment, Department, Treatment
from app.decorators import role_required

patient = Blueprint('patient', __name__, url_prefix='/patient')

# DASHBOARD
@patient.route('/dashboard')
@login_required
@role_required('patient')
def dashboard():
    patient_profile = current_user.patient_profile
    if not patient_profile:
        return redirect(url_for('patient.profile')) # Force profile creation if missing

    # upcoming appointments
    upcoming = Appointment.query.filter(
        Appointment.patient_id == patient_profile.id,
        Appointment.date >= date.today()
    ).order_by(Appointment.date.asc(), Appointment.time.asc()).all()

    # medical history (past appointments)
    history = Treatment.query.join(Appointment).filter(
        Appointment.patient_id == patient_profile.id
    ).order_by(Appointment.date.desc()).all()

    return render_template('patient/dashboard.html', 
                         user=current_user, 
                         upcoming=upcoming, 
                         history=history)

# manage profile
@patient.route('/profile', methods=['GET', 'POST'])
@login_required
@role_required('patient')
def profile():
    profile = current_user.patient_profile
    
    if request.method == 'POST':
        raw_age = request.form.get('age')
        raw_contact = request.form.get('contact')
        
        # validation: check if age is valid
        try:
            age_int = int(raw_age)
            if age_int < 0 or age_int > 120:
                raise ValueError
        except (ValueError, TypeError):
            flash('Invalid Age. Please enter a number between 0 and 120.', 'danger')
            return render_template('patient/profile.html', patient=profile)

        # validation: check contact info length
        if len(raw_contact) < 10:
            flash('Contact info is too short. Please provide a valid number.', 'danger')
            return render_template('patient/profile.html', patient=profile)
        
        profile.first_name = request.form.get('first_name')
        profile.last_name = request.form.get('last_name')
        profile.age = age_int
        profile.gender = request.form.get('gender')
        profile.contact_info = raw_contact
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('patient.dashboard'))
        
    return render_template('patient/profile.html', patient=profile)

# doctors search
@patient.route('/search')
@login_required
@role_required('patient')
def search():
    q = request.args.get('q')
    dept_id = request.args.get('department_id')
    
    query = Doctor.query.join(Department)
    
    if q:
        query = query.filter(
            (Doctor.first_name.contains(q)) | 
            (Doctor.last_name.contains(q))
        )
    if dept_id:
        query = query.filter(Doctor.department_id == dept_id)
        
    doctors = query.all()
    departments = Department.query.all()
    
    return render_template('patient/search.html', doctors=doctors, departments=departments)

# book appointment
@patient.route('/book/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
@role_required('patient')
def book(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    
    if request.method == 'POST':
        date_str = request.form.get('date')
        time_str = request.form.get('time')
        
        appt_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        appt_time = datetime.strptime(time_str, '%H:%M').time()
        
        # ensure appointment not booked in past
        if appt_date < date.today():
            flash('Cannot book appointments in the past.', 'danger')
            return redirect(url_for('patient.book', doctor_id=doctor.id))

        # check doctor availability to avoid multiple bookings
        existing = Appointment.query.filter_by(
            doctor_id=doctor.id, 
            date=appt_date, 
            time=appt_time
        ).filter(Appointment.status != 'Cancelled').first()
        
        if existing:
            flash('Doctor is already booked at this time. Please choose another slot.', 'danger')
            return redirect(url_for('patient.book', doctor_id=doctor.id))

        # Create Appointment
        new_appt = Appointment(
            doctor_id=doctor.id,
            patient_id=current_user.patient_profile.id,
            date=appt_date,
            time=appt_time,
            status='Booked'
        )
        db.session.add(new_appt)
        db.session.commit()
        
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('patient.dashboard'))
        
    return render_template('patient/book.html', doctor=doctor)

# cancel appointment
@patient.route('/appointment/<int:id>/cancel')
@login_required
@role_required('patient')
def cancel(id):
    appt = Appointment.query.get_or_404(id)
    if appt.patient_id != current_user.patient_profile.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('patient.dashboard'))
        
    appt.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled.', 'info')
    return redirect(url_for('patient.dashboard'))