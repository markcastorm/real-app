from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from models import User


def role_required(*allowed_roles):
    """Decorator to require specific user roles"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            current_user_id = get_jwt_identity()
            if isinstance(current_user_id, str):
                current_user_id = int(current_user_id)
            
            user = User.query.get(current_user_id)
            if not user:
                return jsonify({"message": "User not found"}), 404
            
            if user.role.value not in allowed_roles:
                return jsonify({"message": "Insufficient permissions"}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        current_user_id = get_jwt_identity()
        if isinstance(current_user_id, str):
            current_user_id = int(current_user_id)
        
        user = User.query.get(current_user_id)
        if not user:
            return jsonify({"message": "User not found"}), 404
        
        # For now, we don't have admin role, but you can extend this
        if not user.is_active:
            return jsonify({"message": "User account is not active"}), 403
        
        return f(*args, **kwargs)
    return decorated_function