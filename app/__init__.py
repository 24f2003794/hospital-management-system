from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    # load app with templates
    app = Flask(__name__, template_folder='../templates')
    
    app.config.from_object(Config)

    # Ensure instance folder exists
    try:
        os.makedirs(os.path.join(os.getcwd(), 'instance'))
    except OSError:
        pass

    # Initialize
    db.init_app(app)
    login_manager.init_app(app)
    
    # Configuration for Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    # User Loader
    from app.models import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Import and register Blueprints
    from app.main import main as main_bp
    from app.auth import auth as auth_bp
    from app.admin import admin as admin_bp
    from app.doctor import doctor as doctor_bp
    from app.patient import patient as patient_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(patient_bp)

    return app