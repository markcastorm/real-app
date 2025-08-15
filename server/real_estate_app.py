from flask import Flask, request, jsonify
from flask_migrate import Migrate
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity, jwt_required, get_jwt
import os
from sqlalchemy import or_ 
from datetime import timedelta
from models_real_estate import db, User, UserRole, Tenant, Manager
from tenant_manager_controllers import create_user_profile_on_signup
from property_controllers import (
    get_properties, get_property_by_id, create_property, update_property, 
    delete_property, get_manager_properties, toggle_favorite, get_tenant_favorites
)
from application_controllers import (
    create_application, get_applications, get_application_by_id, 
    update_application_status, delete_application, get_tenant_applications,
    get_manager_applications, get_property_applications, get_application_stats
)
from tenant_manager_controllers import (
    create_tenant, get_tenant_by_user_id, get_tenant_by_id, update_tenant, get_all_tenants,
    create_manager, get_manager_by_user_id, get_manager_by_id, update_manager, get_all_managers,
    create_or_update_profile, get_profile_by_user_id, delete_tenant, delete_manager
)
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# CORS configuration
cors_origins = os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(',')
CORS(app, origins=cors_origins, supports_credentials=True)

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv('DATABASE_URL', "postgresql://postgres:password@localhost/real_app")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# JWT configuration
app.config["JWT_SECRET_KEY"] = os.getenv('JWT_SECRET_KEY', 'your-secret-key-here')
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(seconds=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 86400)))
app.config["SECRET_KEY"] = os.getenv('SECRET_KEY', 'your-flask-secret-here')
app.config["JWT_IDENTITY_CLAIM"] = "sub"
app.config["JWT_ALGORITHM"] = "HS256"

bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# JWT callbacks
@jwt.user_identity_loader
def user_identity_lookup(user):
    return user

@jwt.user_lookup_loader
def user_lookup_callback(_jwt_header, jwt_data):
    identity = jwt_data["sub"]
    return User.query.filter_by(id=identity).one_or_none()

# Initialize database
db.init_app(app)
migrate = Migrate(app, db)

# ===== AUTHENTICATION ROUTES =====

@app.route('/signup', methods=['POST'])
def signup():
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
        
        # Create new user
        user_role = UserRole.TENANT if role == 'tenant' else UserRole.MANAGER
        new_user = User(username=username, email=email, role=user_role)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        # Create corresponding tenant or manager profile
        create_user_profile_on_signup(new_user.id, role, username, email)
        
        # Create access token
        access_token = create_access_token(identity=str(new_user.id))
        
        return jsonify({
            "message": "User created successfully!",
            "access_token": access_token,
            "user": new_user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error creating user: {str(e)}"}), 500

@app.route('/login', methods=['POST'])
def login():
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

@app.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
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
        if user.is_tenant():
            tenant = Tenant.query.filter_by(user_id=user.id).first()
            if tenant:
                user_data['tenant_details'] = tenant.to_dict()
        elif user.is_manager():
            manager = Manager.query.filter_by(user_id=user.id).first()
            if manager:
                user_data['manager_details'] = manager.to_dict()
            
        return jsonify({"user": user_data}), 200
        
    except Exception as e:
        return jsonify({"message": f"Error fetching user: {str(e)}"}), 500

# Logout
BLACKLIST = set()

@jwt.token_in_blocklist_loader
def check_if_token_in_blocklist(jwt_header, decrypted_token):
    return decrypted_token['jti'] in BLACKLIST

@app.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    try:
        jti = get_jwt()["jti"]
        BLACKLIST.add(jti)
        return jsonify({"message": "Successfully logged out"}), 200
    except Exception as e:
        return jsonify({"message": f"Logout error: {str(e)}"}), 500

# ===== PROPERTY ROUTES =====

@app.route('/properties', methods=['GET'])
def properties():
    return get_properties()

@app.route('/properties/<int:property_id>', methods=['GET'])
def property_details(property_id):
    return get_property_by_id(property_id)

@app.route('/properties', methods=['POST'])
@jwt_required()
def create_new_property():
    return create_property()

@app.route('/properties/<int:property_id>', methods=['PUT'])
@jwt_required()
def update_existing_property(property_id):
    return update_property(property_id)

@app.route('/properties/<int:property_id>', methods=['DELETE'])
@jwt_required()
def delete_existing_property(property_id):
    return delete_property(property_id)

@app.route('/managers/<int:manager_id>/properties', methods=['GET'])
def manager_properties(manager_id):
    return get_manager_properties(manager_id)

@app.route('/favorites/toggle', methods=['POST'])
@jwt_required()
def toggle_favorite_property():
    return toggle_favorite()

@app.route('/tenants/<int:tenant_id>/favorites', methods=['GET'])
def tenant_favorites(tenant_id):
    return get_tenant_favorites(tenant_id)

# ===== APPLICATION ROUTES =====

@app.route('/applications', methods=['POST'])
@jwt_required()
def create_new_application():
    return create_application()

@app.route('/applications', methods=['GET'])
def applications():
    return get_applications()

@app.route('/applications/<int:application_id>', methods=['GET'])
def application_details(application_id):
    return get_application_by_id(application_id)

@app.route('/applications/<int:application_id>/status', methods=['PUT'])
@jwt_required()
def update_application_status_route(application_id):
    return update_application_status(application_id)

@app.route('/applications/<int:application_id>', methods=['DELETE'])
@jwt_required()
def delete_application_route(application_id):
    return delete_application(application_id)

@app.route('/tenants/<int:tenant_id>/applications', methods=['GET'])
def tenant_applications(tenant_id):
    return get_tenant_applications(tenant_id)

@app.route('/managers/<int:manager_id>/applications', methods=['GET'])
def manager_applications(manager_id):
    return get_manager_applications(manager_id)

@app.route('/properties/<int:property_id>/applications', methods=['GET'])
def property_applications(property_id):
    return get_property_applications(property_id)

@app.route('/applications/stats', methods=['GET'])
def application_statistics():
    return get_application_stats()

# ===== TENANT ROUTES =====

@app.route('/tenants', methods=['POST'])
@jwt_required()
def create_new_tenant():
    return create_tenant()

@app.route('/tenants/user/<int:user_id>', methods=['GET'])
def tenant_by_user(user_id):
    return get_tenant_by_user_id(user_id)

@app.route('/tenants/<int:tenant_id>', methods=['GET'])
def tenant_details_route(tenant_id):
    return get_tenant_by_id(tenant_id)

@app.route('/tenants/<int:tenant_id>', methods=['PUT'])
@jwt_required()
def update_tenant_route(tenant_id):
    return update_tenant(tenant_id)

@app.route('/tenants', methods=['GET'])
def all_tenants():
    return get_all_tenants()

@app.route('/tenants/<int:tenant_id>', methods=['DELETE'])
@jwt_required()
def delete_tenant_route(tenant_id):
    return delete_tenant(tenant_id)

# ===== MANAGER ROUTES =====

@app.route('/managers', methods=['POST'])
@jwt_required()
def create_new_manager():
    return create_manager()

@app.route('/managers/user/<int:user_id>', methods=['GET'])
def manager_by_user(user_id):
    return get_manager_by_user_id(user_id)

@app.route('/managers/<int:manager_id>', methods=['GET'])
def manager_details_route(manager_id):
    return get_manager_by_id(manager_id)

@app.route('/managers/<int:manager_id>', methods=['PUT'])
@jwt_required()
def update_manager_route(manager_id):
    return update_manager(manager_id)

@app.route('/managers', methods=['GET'])
def all_managers():
    return get_all_managers()

@app.route('/managers/<int:manager_id>', methods=['DELETE'])
@jwt_required()
def delete_manager_route(manager_id):
    return delete_manager(manager_id)

# ===== PROFILE ROUTES =====

@app.route('/profiles', methods=['POST', 'PUT'])
@jwt_required()
def manage_profile():
    return create_or_update_profile()

@app.route('/profiles/user/<int:user_id>', methods=['GET'])
def profile_by_user(user_id):
    return get_profile_by_user_id(user_id)

# ===== ERROR HANDLERS =====

@app.errorhandler(404)
def not_found(error):
    return jsonify({"message": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({"message": "Internal server error"}), 500

# ===== DATABASE INITIALIZATION =====

def create_tables():
    with app.app_context():
        db.create_all()

if __name__ == '__main__':
    create_tables()
    app.run(debug=True, port=5000)