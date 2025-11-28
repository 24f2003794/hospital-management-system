from app import create_app, db
from app.models import User, Admin, Department
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    print("-> Dropping all existing tables...")
    db.drop_all()
    
    print("-> Creating new tables...")
    db.create_all()
    
    # SEED DEPARTMENTS (for Doctor Specialization) 
    print("-> Seeding Departments...")
    depts = [
        'Cardiology', 'Neurology', 'Orthopedics', 
        'Pediatrics', 'Dermatology', 'General Surgery'
    ]
    for name in depts:
        d = Department(name=name, description=f"Department of {name}")
        db.session.add(d)
    db.session.commit()

    # SEED ADMIN USER
    print("-> Creating Admin User")
    hashed_pw = generate_password_hash('admin123')
    admin_user = User(username='admin', password=hashed_pw, role='admin')
    db.session.add(admin_user)
    db.session.commit()
    
    admin_profile = Admin(user_id=admin_user.id, full_name='Super Admin')
    db.session.add(admin_profile)
    db.session.commit()
    
    print("-> Database reset complete!")
    print("-> Login: admin / admin123")