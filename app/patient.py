from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime, date
from app import db
import re
from app.models import User, Patient, Doctor, Appointment, Department, Treatment
from app.decorators import role_required

patient = Blueprint('patient', __name__, url_prefix='/patient')

# check doctor availability
def is_doctor_available(doctor, appt_date, appt_time):
    avail_str = doctor.available_days
    if not avail_str:
        return False, "Doctor has no schedule set."
    
    day_name = appt_date.strftime("%a")
    day_rules = avail_str.split('|')
    
    target_rule = None
    for rule in day_rules:
        if rule.strip().startswith(day_name + ":"):
            target_rule = rule.strip()
            break
            
    if not target_rule:
        return False, f"Doctor is not available on {day_name}s."
    
    try:
        time_part = target_rule.split(': ', 1)[1]
        start_str, end_str = time_part.split('-')
        
        start_time = datetime.strptime(start_str.strip(), "%I:%M %p").time()
        end_time = datetime.strptime(end_str.strip(), "%I:%M %p").time()
        
        if not (start_time <= appt_time <= end_time):
            return False, f"On {day_name}, doctor is only available between {start_str} and {end_str}."
            
    except (ValueError, IndexError):
        return False, "Error parsing doctor schedule."

    return True, "Available"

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
        
        if appt_date < date.today():
            flash('Cannot book past dates.', 'danger')
            return redirect(url_for('patient.book', doctor_id=doctor.id))

        is_avail, msg = is_doctor_available(doctor, appt_date, appt_time)
        if not is_avail:
            flash(msg, 'danger')
            return redirect(url_for('patient.book', doctor_id=doctor.id))

        existing = Appointment.query.filter_by(
            doctor_id=doctor.id, date=appt_date, time=appt_time
        ).filter(Appointment.status != 'Cancelled').first()
        
        if existing:
            flash('Slot already taken.', 'danger')
            return redirect(url_for('patient.book', doctor_id=doctor.id))

        new_appt = Appointment(
            doctor_id=doctor.id,
            patient_id=current_user.patient_profile.id,
            date=appt_date,
            time=appt_time,
            status='Booked'
        )
        db.session.add(new_appt)
        db.session.commit()
        
        flash('Booked successfully!', 'success')
        return redirect(url_for('patient.dashboard'))
        
    return render_template('patient/book.html', doctor=doctor)

# DASHBOARD
@patient.route('/dashboard')
@login_required
@role_required('patient')
def dashboard():
    patient_profile = current_user.patient_profile
    if not patient_profile:
        return redirect(url_for('patient.profile'))

    # Departments
    departments = Department.query.all()

    # Upcoming appointments
    upcoming = Appointment.query.filter(
        Appointment.patient_id == patient_profile.id,
        Appointment.date >= date.today()
    ).order_by(Appointment.date.asc(), Appointment.time.asc()).all()

    # Medical history
    history = Treatment.query.join(Appointment).filter(
        Appointment.patient_id == patient_profile.id
    ).order_by(Appointment.date.desc()).all()

    return render_template('patient/dashboard.html', 
                         user=current_user, 
                         upcoming=upcoming, 
                         history=history,
                         departments=departments)

@patient.route('/department/<int:id>')
@login_required
@role_required('patient')
def department_details(id):
    dept = Department.query.get_or_404(id)
    return render_template('patient/department_details.html', department=dept)

# doctor info
@patient.route('/doctor/info/<int:id>')
@login_required
@role_required('patient')
def doctor_details(id):
    doctor = Doctor.query.get_or_404(id)
    return render_template('patient/doctor_details.html', doctor=doctor)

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