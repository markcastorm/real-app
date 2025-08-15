"""
Professional Real Estate Application
Clean Architecture Flask App
"""

import os
from flask import Flask, jsonify
from flask_migrate import Migrate
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
from datetime import timedelta

# Import models (using existing working models)
from models import db, User, Profile, TenantDetail, ManagerDetail, UserRole

# Import controllers
from controllers import AuthController

# Load environment variables
load_dotenv()

# Global variables
BLACKLIST = set()


def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration (simplified to match working app)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv('DATABASE_URL', "postgresql://postgres:password@localhost/real_app")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = os.getenv('JWT_SECRET_KEY', 'your-secret-key-here')
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(seconds=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 86400)))
    app.config["SECRET_KEY"] = os.getenv('SECRET_KEY', 'your-flask-secret-here')
    
    # Initialize extensions
    init_extensions(app)
    
    # Register blueprints/routes
    register_routes(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    return app


def init_extensions(app):
    """Initialize Flask extensions"""
    # Database
    db.init_app(app)
    
    # Migrations
    Migrate(app, db)
    
    # CORS  
    cors_origins = os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(',')
    CORS(app, origins=cors_origins, supports_credentials=True)
    
    # Bcrypt for password hashing
    Bcrypt(app)
    
    # JWT Manager
    jwt = JWTManager(app)
    
    # JWT configuration callbacks
    configure_jwt(jwt)


def configure_jwt(jwt):
    """Configure JWT callbacks"""
    # Token blacklist for logout functionality
    global BLACKLIST
    BLACKLIST = set()
    
    @jwt.token_in_blocklist_loader
    def check_if_token_in_blocklist(jwt_header, jwt_payload):
        return jwt_payload['jti'] in BLACKLIST
    
    @jwt.user_identity_loader
    def user_identity_lookup(user):
        return user

    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        from models import User
        identity = jwt_data["sub"]
        return User.query.filter_by(id=identity).one_or_none()


def register_routes(app):
    """Register application routes"""
    
    # Authentication routes
    app.add_url_rule('/signup', 'signup', AuthController.signup, methods=['POST'])
    app.add_url_rule('/google_signup', 'google_signup', AuthController.google_signup, methods=['POST'])
    app.add_url_rule('/login', 'login', AuthController.login, methods=['POST'])
    app.add_url_rule('/google_login', 'google_login', AuthController.google_login, methods=['POST'])
    app.add_url_rule('/me', 'get_current_user', AuthController.get_current_user, methods=['GET'])
    app.add_url_rule('/logout', 'logout', AuthController.logout, methods=['POST'])
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return jsonify({
            "status": "healthy",
            "message": "Real Estate API is running",
            "version": "1.0.0"
        })
    
    # API info endpoint
    @app.route('/api/info')
    def api_info():
        return jsonify({
            "name": "Real Estate API",
            "version": "1.0.0",
            "description": "Professional real estate management platform",
            "endpoints": {
                "authentication": [
                    "POST /signup",
                    "POST /google_signup", 
                    "POST /login",
                    "POST /google_login",
                    "GET /me",
                    "POST /logout"
                ],
                "health": [
                    "GET /health",
                    "GET /api/info"
                ]
            }
        })


def register_error_handlers(app):
    """Register error handlers"""
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "error": "Bad Request",
            "message": "The request was invalid or malformed",
            "status_code": 400
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            "error": "Unauthorized", 
            "message": "Authentication required",
            "status_code": 401
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            "error": "Forbidden",
            "message": "Insufficient permissions", 
            "status_code": 403
        }), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Not Found",
            "message": "The requested resource was not found",
            "status_code": 404
        }), 404
    
    @app.errorhandler(409)
    def conflict(error):
        return jsonify({
            "error": "Conflict",
            "message": "The request conflicts with the current state",
            "status_code": 409
        }), 409
    
    @app.errorhandler(422)
    def unprocessable_entity(error):
        return jsonify({
            "error": "Unprocessable Entity",
            "message": "The request was well-formed but contains semantic errors",
            "status_code": 422
        }), 422
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "status_code": 500
        }), 500


def create_tables(app):
    """Create database tables"""
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")


# Create the application
app = create_app()

# The BLACKLIST is already defined globally above

if __name__ == '__main__':
    # Create database tables
    create_tables(app)
    
    # Run the application
    print("Starting Real Estate API...")
    print(f"Environment: {os.getenv('FLASK_ENV', 'development')}")
    print(f"Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print("=" * 50)
    
    app.run(
        debug=app.config.get('DEBUG', True),
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000))
    )