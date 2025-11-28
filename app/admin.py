from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.decorators import role_required

admin = Blueprint('admin', __name__, url_prefix='/admin')

@admin.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    return render_template('admin_dashboard.html', user=current_user)