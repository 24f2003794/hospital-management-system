from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.decorators import role_required

doctor = Blueprint('doctor', __name__, url_prefix='/doctor')

@doctor.route('/dashboard')
@login_required
@role_required('doctor')
def dashboard():
    return render_template('doctor_dashboard.html', user=current_user)