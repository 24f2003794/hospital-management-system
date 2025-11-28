from app import create_app, db
from app.models import User, Admin
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    print("-> Dropping all tables...")
    db.drop_all()
    print("-> Creating tables...")
    db.create_all()
    
    print("-> Creating Admin User...")
    admin_user = User(
        username='admin', 
        password=generate_password_hash('admin123'), 
        role='admin'
    )
    db.session.add(admin_user)
    db.session.commit()
    
    # 2. Create the Profile Details (Admin Table)
    # We use admin_user.id to link them together
    admin_profile = Admin(
        user_id=admin_user.id, 
        full_name='Super Admin'
    )
    db.session.add(admin_profile)
    db.session.commit()
    
    print("-> Database setup complete! For login, username=admin and password=admin123")