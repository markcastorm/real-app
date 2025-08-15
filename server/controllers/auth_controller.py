from flask import request, jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required, get_jwt
from sqlalchemy import or_
from models import db, User, UserRole, Profile, TenantDetail, ManagerDetail, Tenant, Manager
from services.auth_service import AuthService


class AuthController:
    
    @staticmethod
    def signup():
        """Handle user registration"""
        try:
            data = request.get_json()
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            role = data.get('role', 'tenant')
            
            # Validate required fields
            if not all([username, email, password]):
                return jsonify({"message": "Username, email, and password are required"}), 400
            
            # Validate role
            if role not in ['tenant', 'manager']:
                return jsonify({"message": "Role must be either 'tenant' or 'manager'"}), 400
            
            # Check if user already exists
            existing_user = User.query.filter(
                or_(User.email == email, User.username == username)
            ).first()
            
            if existing_user:
                return jsonify({"message": "User with this email or username already exists"}), 409
            
            # Create new user using service
            user = AuthService.create_user(username, email, password, role)
            
            # Create access token
            access_token = create_access_token(identity=str(user.id))
            
            return jsonify({
                "message": "User created successfully!",
                "access_token": access_token,
                "user": user.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error creating user: {str(e)}"}), 500
    
    @staticmethod
    def google_signup():
        """Handle Google OAuth registration"""
        try:
            data = request.get_json()
            email = data.get('email')
            google_id = data.get('google_id')
            name = data.get('name', '')
            role = data.get('role', 'tenant')
            
            if not email or not google_id:
                return jsonify({"error": "Email and Google ID are required"}), 400
            
            # Validate role
            if role not in ['tenant', 'manager']:
                return jsonify({"message": "Role must be either 'tenant' or 'manager'"}), 400
            
            # Check if user already exists
            existing_user = User.query.filter(
                or_(User.email == email, User.google_id == google_id)
            ).first()
            
            if existing_user:
                return jsonify({"message": "User already exists. Please log in."}), 409
            
            # Create new user using service
            user = AuthService.create_google_user(email, google_id, name, role)
            
            # Create access token
            access_token = create_access_token(identity=str(user.id))
            
            return jsonify({
                "message": "User created successfully!",
                "access_token": access_token,
                "user": user.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error creating user: {str(e)}"}), 500
    
    @staticmethod
    def login():
        """Handle user login"""
        try:
            data = request.get_json()
            email = data.get('email')
            password = data.get('password')
            
            if not email or not password:
                return jsonify({"message": "Email and password are required"}), 400
            
            user = User.query.filter_by(email=email).first()
            
            if user and user.check_password(password):
                if not user.is_active:
                    return jsonify({"message": "Account is deactivated"}), 403
                    
                access_token = create_access_token(identity=str(user.id))
                return jsonify({
                    "access_token": access_token,
                    "user": user.to_dict()
                }), 200
            else:
                return jsonify({"message": "Invalid email or password"}), 401
                
        except Exception as e:
            return jsonify({"message": f"Login error: {str(e)}"}), 500
    
    @staticmethod
    def google_login():
        """Handle Google OAuth login"""
        try:
            data = request.get_json()
            email = data.get('email')
            google_id = data.get('google_id')

            if not email or not google_id:
                return jsonify({"message": "Email and Google ID are required"}), 400
                
            user = User.query.filter_by(email=email, google_id=google_id).first()
            
            if not user:
                return jsonify({"message": "User not found. Please sign up first."}), 404
                
            if not user.is_active:
                return jsonify({"message": "Account is deactivated"}), 403
                
            access_token = create_access_token(identity=str(user.id))
            return jsonify({
                "access_token": access_token,
                "user": user.to_dict()
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Login error: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_current_user():
        """Get current authenticated user"""
        try:
            current_user_id = get_jwt_identity()
            # Handle both string and integer user IDs
            if isinstance(current_user_id, str):
                current_user_id = int(current_user_id)
            
            user = User.query.get(current_user_id)
            
            if not user:
                return jsonify({"message": "User not found"}), 404
                
            user_data = user.to_dict()
            
            # Include profile data if exists
            if user.profile:
                user_data['profile'] = user.profile.to_dict()
                
            # Include role-specific details
            if user.is_tenant() and user.tenant_details:
                user_data['tenant_details'] = user.tenant_details.to_dict()
            elif user.is_manager() and user.manager_details:
                user_data['manager_details'] = user.manager_details.to_dict()
                
            return jsonify({"user": user_data}), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching user: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def logout():
        """Handle user logout"""
        try:
            from app import BLACKLIST
            jti = get_jwt()["jti"]
            BLACKLIST.add(jti)
            return jsonify({"message": "Successfully logged out"}), 200
        except Exception as e:
            return jsonify({"message": f"Logout error: {str(e)}"}), 500