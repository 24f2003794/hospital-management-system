# Hospital Management System (HMS)

A full-stack web application designed to streamline hospital operations, managing interactions between Admins, Doctors, and Patients. Built with Flask, SQLite, and Bootstrap 5, focusing on role-based security, conflict-free appointment scheduling, and comprehensive medical history tracking.

## 🚀 Features

### 🔐 Core Security & Architecture
- **Role-Based Access Control (RBAC):** Strict separation of routes for Admins, Doctors, and Patients using custom decorators.
- **Secure Authentication:** Password hashing and session management via Flask-Login.
- **Modular Design:** Uses the Application Factory Pattern with Flask Blueprints for scalability.

### 👨‍💼 Admin Module
- **Dashboard:** View live statistics of total doctors, patients, and appointments.
- **Doctor Management:** Onboard new doctors, assign departments, and manage profiles.
- **Patient Oversight:** Search for patients, view their full medical history, and blacklist/remove accounts if necessary.
- **Appointment Control:** View all system appointments and cancel them in emergencies.

### 👨‍⚕️ Doctor Module
- **Schedule Management:** Granular control over weekly availability (specific days and time slots).
- **Consultation Workspace:** View assigned patients, record detailed diagnoses, prescriptions, and notes.
- **Status Automation:** Marking an appointment as "Treated" automatically updates its status to "Completed".
- **Patient History:** Access the complete medical timeline of treating patients.

### 👤 Patient Module
- **Smart Booking System:** Search doctors by Department or Name.
- **Conflict Prevention:** Logic ensures appointments can only be booked during a doctor's active slots and prevents double-booking.
- **Medical Dashboard:** View upcoming appointments, booking status, and past digital prescriptions.
- **Profile Management:** Update personal details and contact information.

## 🛠️ Tech Stack
**Backend:** Python, Flask, Flask-Login, Werkzeug Security  
**Database:** SQLite, SQLAlchemy (ORM)  
**Frontend:** HTML5, Jinja2 Templating, Bootstrap 5 (Responsive UI)  
**Styling:** Custom Glassmorphism CSS, Bootstrap Utility Classes  

## ⚙️ Installation & Setup

Follow these steps to run the application locally.

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd hospital-management-system
```

### 2. Create & Activate Virtual Environment
```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
python setup_db.py
```

### 5. Run the Application
```bash
python app.py
```

Access the app at: **http://127.0.0.1:5000**

## 🔑 Default Credentials

| Role    | Username | Password  | Notes                          |
|---------|----------|-----------|--------------------------------|
| Admin   | admin    | admin123  | Full Access                    |
| Doctor  | Admin-registered   | Admin Defined   | Log in through admin defined credentials |
| Patient | Self-Registered | User Defined | Create via "Sign Up" |
