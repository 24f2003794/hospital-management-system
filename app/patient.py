from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.decorators import role_required

patient = Blueprint('patient', __name__, url_prefix='/patient')

@patient.route('/dashboard')
@login_required
@role_required('patient')
def dashboard():
    return render_template('patient_dashboard.html', user=current_user)