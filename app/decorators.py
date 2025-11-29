from functools import wraps
from flask import abort
from flask_login import current_user

# flask_login
def role_required(role_name):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return abort(401) # Unauthorized
            
            if current_user.role != role_name:
                return abort(403) # Forbidden
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator