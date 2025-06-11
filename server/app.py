from flask import Flask, request, jsonify
from flask_migrate import Migrate
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity, jwt_required, get_jwt
import random
from sqlalchemy import or_ 
from datetime import timedelta
from models import db, User, Profile, TenantDetail, ManagerDetail, UserRole

app = Flask(__name__)
CORS(app)

# Database configuration
#app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://postgres:password@localhost/aqua_db"
app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://real_app_user:CqOeemRwpV0J4FotBAihjrPjfyFoR9NY@dpg-d1377qbuibrs73fssem0-a.oregon-postgres.render.com/real_app"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "fsbdgfnhgvjnvhmvh" + str(random.randint(1, 1000000000000))
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(days=1)
app.config["SECRET_KEY"] = "JKSRVHJVFBSRDFV" + str(random.randint(1, 1000000000000))

bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# Initialize database
db.init_app(app)
migrate = Migrate(app, db)

# Signup endpoint
@app.route('/signup', methods=['POST'])
def SignUp():
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'tenant')  # Default to tenant
        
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
        
        # Create access token
        access_token = create_access_token(identity=new_user.id)
        
        return jsonify({
            "message": "User created successfully!",
            "access_token": access_token,
            "user": new_user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error creating user: {str(e)}"}), 500

@app.route('/google_signup', methods=['POST'])
def google_signup():
    try:
        data = request.get_json()
        email = data.get('email')
        google_id = data.get('google_id')
        name = data.get('name', '')
        role = data.get('role', 'tenant')
        
        if not email:
            return jsonify({"error": "Email is required"}), 400
        
        if not google_id:
            return jsonify({"error": "Google ID is required"}), 400
        
        # Validate role
        if role not in ['tenant', 'manager']:
            return jsonify({"message": "Role must be either 'tenant' or 'manager'"}), 400
        
        # Check if user already exists
        existing_user = User.query.filter(
            or_(User.email == email, User.google_id == google_id)
        ).first()
        
        if existing_user:
            return jsonify({"message": "User already exists. Please log in."}), 409
        
        # Create new user
        username = name.replace(' ', '_').lower() or email.split('@')[0]
        user_role = UserRole.TENANT if role == 'tenant' else UserRole.MANAGER
        
        new_user = User(
            username=username, 
            email=email, 
            role=user_role,
            google_id=google_id,
            email_verified=True  # Google emails are pre-verified
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=new_user.id)
        
        return jsonify({
            "message": "User created successfully!",
            "access_token": access_token,
            "user": new_user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error creating user: {str(e)}"}), 500

# Login endpoint
@app.route('/login', methods=['POST'])
def Login():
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
                
            access_token = create_access_token(identity=user.id)
            return jsonify({
                "access_token": access_token,
                "user": user.to_dict()
            }), 200
        else:
            return jsonify({"message": "Invalid email or password"}), 401
            
    except Exception as e:
        return jsonify({"message": f"Login error: {str(e)}"}), 500

@app.route('/google_login', methods=['POST'])
def google_login():
    try:
        data = request.get_json()
        email = data.get('email')
        google_id = data.get('google_id')

        if not email:
            return jsonify({"message": "Email is required"}), 400
            
        if not google_id:
            return jsonify({"message": "Google ID is required"}), 400
            
        user = User.query.filter_by(email=email, google_id=google_id).first()
        
        if not user:
            return jsonify({"message": "User not found. Please sign up first."}), 404
            
        if not user.is_active:
            return jsonify({"message": "Account is deactivated"}), 403
            
        access_token = create_access_token(identity=user.id)
        return jsonify({
            "access_token": access_token,
            "user": user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({"message": f"Login error: {str(e)}"}), 500

# Get current user info
@app.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    try:
        current_user_id = get_jwt_identity()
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

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"message": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({"message": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(debug=True)