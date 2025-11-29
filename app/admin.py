from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from app import db
from app.models import User, Doctor, Patient, Appointment, Department, Treatment
from app.decorators import role_required

admin = Blueprint('admin', __name__, url_prefix='/admin')

@admin.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    # Dashboard showing total doctors, patients, and appointments.
    doc_count = User.query.filter_by(role='doctor').count()
    pat_count = User.query.filter_by(role='patient').count()
    appt_count = Appointment.query.count()
    
    return render_template('admin/dashboard.html', 
                         user=current_user,
                         doc_count=doc_count,
                         pat_count=pat_count,
                         appt_count=appt_count)

# manage doctors
@admin.route('/doctors')
@login_required
@role_required('admin')
def doctors():
    q = request.args.get('q')
    dept_id = request.args.get('department_id')
    query = Doctor.query.join(User).join(Department)
    if q:
        query = query.filter(
            (Doctor.first_name.contains(q)) | 
            (Doctor.last_name.contains(q)) | 
            (Department.name.contains(q))
        )
    if dept_id:
        query = query.filter(Doctor.department_id == dept_id)
    doctors = query.all()
    departments = Department.query.all()
    return render_template('admin/doctors.html', doctors=doctors, departments=departments)

@admin.route('/doctors/add', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add_doctor():
    if request.method == 'POST':
        # Login Details
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Profile Details
        fname = request.form.get('first_name')
        lname = request.form.get('last_name')
        dept_id = request.form.get('department_id')
        qual = request.form.get('qualification')
        contact = request.form.get('contact')
        avail = request.form.get('availability')

        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('admin.add_doctor'))

        # Create user with role = doctor
        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, password=hashed_pw, role='doctor')
        db.session.add(new_user)
        db.session.commit()

        # Create doctor profile linked to user
        new_doc = Doctor(
            user_id=new_user.id,
            first_name=fname, 
            last_name=lname,
            department_id=dept_id,
            qualification=qual,
            contact_info=contact,
            available_days=avail
        )
        db.session.add(new_doc)
        db.session.commit()
        
        flash('Doctor added successfully!', 'success')
        return redirect(url_for('admin.doctors'))

    departments = Department.query.all()
    return render_template('admin/add_doctor.html', departments=departments)

@admin.route('/doctors/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def edit_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    if request.method == 'POST':
        doctor.first_name = request.form.get('first_name')
        doctor.last_name = request.form.get('last_name')
        doctor.department_id = request.form.get('department_id')
        doctor.qualification = request.form.get('qualification')
        doctor.contact_info = request.form.get('contact')
        doctor.available_days = request.form.get('availability')
        
        db.session.commit()
        flash('Doctor profile updated.', 'success')
        return redirect(url_for('admin.doctors'))

    departments = Department.query.all()
    return render_template('admin/edit_doctor.html', doctor=doctor, departments=departments)

@admin.route('/doctors/delete/<int:id>')
@login_required
@role_required('admin')
def delete_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    user = User.query.get(doctor.user_id)
    db.session.delete(doctor)
    db.session.delete(user)
    db.session.commit()
    
    flash('Doctor removed from system.', 'warning')
    return redirect(url_for('admin.doctors'))

# MANAGE PATIENTS
@admin.route('/patients')
@login_required
@role_required('admin')
def patients():
    q = request.args.get('q')
    if q:
        patients = Patient.query.join(User).filter(
            (Patient.first_name.contains(q)) | 
            (Patient.last_name.contains(q)) |
            (User.username.contains(q))
        ).all()
    else:
        patients = Patient.query.all()
    return render_template('admin/patients.html', patients=patients)

@admin.route('/patients/history/<int:id>')
@login_required
@role_required('admin')
def patient_history(id):
    patient = Patient.query.get_or_404(id)
    history = Treatment.query.join(Appointment).filter(
        Appointment.patient_id == patient.id
    ).order_by(Appointment.date.desc()).all()
    
    return render_template('admin/patient_history.html', patient=patient, history=history)

@admin.route('/patients/delete/<int:id>')
@login_required
@role_required('admin')
def delete_patient(id):
    patient = Patient.query.get_or_404(id)
    user = User.query.get(patient.user_id)
    db.session.delete(patient)
    db.session.delete(user)
    db.session.commit()
    flash('Patient blacklisted/removed.', 'danger')
    return redirect(url_for('admin.patients'))

# MANAGE APPOINTMENTS
@admin.route('/appointments')
@login_required
@role_required('admin')
def appointments():
    all_appts = Appointment.query.order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    return render_template('admin/appointments.html', appointments=all_appts)

@admin.route('/appointments/cancel/<int:id>')
@login_required
@role_required('admin')
def cancel_appointment(id):
    appt = Appointment.query.get_or_404(id)
    appt.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled by Admin.', 'warning')
    return redirect(url_for('admin.appointments'))