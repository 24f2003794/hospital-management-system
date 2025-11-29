from app import create_app, db
from app.models import User, Admin, Department
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    print("-> Dropping all existing tables...")
    db.drop_all()
    
    print("-> Creating new tables...")
    db.create_all()
    
    # SEED DEPARTMENTS
    print("-> Seeding Departments...")
    
    departments_data = [
        {
            "name": "Cardiology",
            "desc": "Specializes in the diagnosis and treatment of heart and blood vessel disorders, including coronary artery disease and heart failure."
        },
        {
            "name": "Neurology",
            "desc": "Focuses on disorders of the nervous system, including the brain, spinal cord, and nerves, treating conditions like epilepsy and stroke."
        },
        {
            "name": "Orthopedics",
            "desc": "Dedicated to the correction of deformities or functional impairments of the skeletal system, including bones, joints, and muscles."
        },
        {
            "name": "Pediatrics",
            "desc": "Provides medical care for infants, children, and adolescents, managing their physical, mental, and behavioral health."
        },
        {
            "name": "Dermatology",
            "desc": "Specializes in conditions affecting the skin, hair, and nails, offering both medical and cosmetic treatments."
        },
        {
            "name": "General Surgery",
            "desc": "Focuses on abdominal contents including esophagus, stomach, small intestine, large intestine, liver, pancreas, gallbladder, and thyroid."
        }
    ]

    for dept in departments_data:
        d = Department(name=dept["name"], description=dept["desc"])
        db.session.add(d)
    
    db.session.commit()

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