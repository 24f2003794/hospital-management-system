from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import date
from app import db
from app.models import Appointment, Treatment, Patient, Doctor
from app.decorators import role_required

doctor = Blueprint('doctor', __name__, url_prefix='/doctor')

# DASHBOARD
@doctor.route('/dashboard')
@login_required
@role_required('doctor')
def dashboard():
    # get current logged in user's doctor profile
    doc_profile = current_user.doctor_profile
    
    if not doc_profile:
        flash('Doctor profile not found.', 'danger')
        return redirect(url_for('auth.login'))

    # upcoming (booked) appointments
    upcoming_appts = Appointment.query.filter_by(
        doctor_id=doc_profile.id, 
        status='Booked'
    ).order_by(Appointment.date.asc(), Appointment.time.asc()).all()
    
    return render_template('doctor/dashboard.html', 
                         user=current_user, 
                         appointments=upcoming_appts)

# treatment
@doctor.route('/appointment/<int:id>/treat', methods=['GET', 'POST'])
@login_required
@role_required('doctor')
def treat_appointment(id):
    appt = Appointment.query.get_or_404(id)
    
    # ensure appointment is of the logged in doctor
    if appt.doctor_id != current_user.doctor_profile.id:
        flash('Unauthorized access to this appointment.', 'danger')
        return redirect(url_for('doctor.dashboard'))

    if request.method == 'POST':
        diagnosis = request.form.get('diagnosis')
        prescription = request.form.get('prescription')
        notes = request.form.get('notes')
        
        treatment = Treatment(
            appointment_id=appt.id,
            diagnosis=diagnosis,
            prescription=prescription,
            notes=notes
        )
        db.session.add(treatment)
        
        # to mark appointment completed
        appt.status = 'Completed'
        db.session.commit()
        
        flash('Treatment recorded and appointment marked as Completed.', 'success')
        return redirect(url_for('doctor.dashboard'))
        
    return render_template('doctor/treatment.html', appointment=appt)

# cancel appointment
@doctor.route('/appointment/<int:id>/cancel')
@login_required
@role_required('doctor')
def cancel_appointment(id):
    appt = Appointment.query.get_or_404(id)
    
    if appt.doctor_id != current_user.doctor_profile.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('doctor.dashboard'))
        
    appt.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled.', 'warning')
    return redirect(url_for('doctor.dashboard'))

# patient history
@doctor.route('/patient/<int:id>/history')
@login_required
@role_required('doctor')
def patient_history(id):
    patient = Patient.query.get_or_404(id)
    
    # all completed treatments for patient
    # join Appointment to filter by patient_id
    history = Treatment.query.join(Appointment).filter(
        Appointment.patient_id == patient.id
    ).order_by(Treatment.date_created.desc()).all()
    
    return render_template('doctor/patient_history.html', patient=patient, history=history)

# doctor availability
@doctor.route('/availability', methods=['GET', 'POST'])
@login_required
@role_required('doctor')
def availability():
    doc = current_user.doctor_profile
    
    if request.method == 'POST':
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        schedule_parts = []
        
        for day in days:
            is_active = request.form.get(f'active_{day}')
            if is_active:
                start = request.form.get(f'start_{day}')
                end = request.form.get(f'end_{day}')
                schedule_parts.append(f"{day}: {start}-{end}")
        
        if not schedule_parts:
            flash('Please select at least one active day.', 'danger')
        else:
            final_schedule = " | ".join(schedule_parts)
            doc.available_days = final_schedule
            db.session.commit()
            flash('Weekly schedule updated successfully.', 'success')
            return redirect(url_for('doctor.dashboard'))
        
    return render_template('doctor/availability.html', doctor=doc)