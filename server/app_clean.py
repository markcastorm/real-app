"""
Professional Real Estate Application
Clean Architecture Flask App
"""

import os
from flask import Flask, jsonify, request
from flask_migrate import Migrate
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
from datetime import timedelta

# Import models (using existing working models)
from models import db, User, Profile, TenantDetail, ManagerDetail, UserRole, Property, Location

# Import controllers
from controllers import (
    AuthController, PropertyController, ApplicationController, ImageController
)
from controllers.lease_controller import LeaseController
from controllers.payment_controller import PaymentController
from controllers.tenant_controller import TenantController
from controllers.manager_controller import ManagerController

# Load environment variables
load_dotenv()

# Global variables
BLACKLIST = set()


def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration - Use SQLite for immediate testing
    sqlite_path = os.path.join(os.path.dirname(__file__), 'real_estate.db')
    sqlite_url = f"sqlite:///{sqlite_path}"
    # Force SQLite for now (override any PostgreSQL env vars)
    app.config["SQLALCHEMY_DATABASE_URI"] = sqlite_url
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
    
    # Property routes
    app.add_url_rule('/properties', 'get_properties', PropertyController.get_properties, methods=['GET'])
    app.add_url_rule('/properties/<int:property_id>', 'get_property_by_id', PropertyController.get_property_by_id, methods=['GET'])
    app.add_url_rule('/properties', 'create_property', PropertyController.create_property, methods=['POST'])
    app.add_url_rule('/properties/<int:property_id>', 'update_property', PropertyController.update_property, methods=['PUT'])
    app.add_url_rule('/properties/<int:property_id>', 'delete_property', PropertyController.delete_property, methods=['DELETE'])
    app.add_url_rule('/properties/<int:property_id>/analytics', 'get_property_analytics', PropertyController.get_property_analytics, methods=['GET'])
    app.add_url_rule('/managers/properties', 'get_manager_properties', PropertyController.get_manager_properties, methods=['GET'])
    app.add_url_rule('/tenants/favorites', 'get_tenant_favorites', PropertyController.get_tenant_favorites, methods=['GET'])
    app.add_url_rule('/favorites/toggle', 'toggle_favorite', PropertyController.toggle_favorite, methods=['POST'])
    
    # Application routes
    app.add_url_rule('/applications', 'create_application', ApplicationController.create_application, methods=['POST'])
    app.add_url_rule('/applications', 'get_user_applications', ApplicationController.get_user_applications, methods=['GET'])
    app.add_url_rule('/applications/<int:application_id>', 'get_application_by_id', ApplicationController.get_application_by_id, methods=['GET'])
    app.add_url_rule('/applications/<int:application_id>', 'delete_application', ApplicationController.delete_application, methods=['DELETE'])
    app.add_url_rule('/applications/<int:application_id>/status', 'update_application_status', ApplicationController.update_application_status, methods=['PUT'])
    app.add_url_rule('/properties/<int:property_id>/applications', 'get_property_applications', ApplicationController.get_property_applications, methods=['GET'])
    app.add_url_rule('/managers/applications', 'get_manager_applications', ApplicationController.get_manager_applications, methods=['GET'])
    
    # Image routes
    app.add_url_rule('/properties/<int:property_id>/images/upload', 'upload_property_images', ImageController.upload_property_images, methods=['POST'])
    app.add_url_rule('/properties/images/delete', 'delete_property_image', ImageController.delete_property_image, methods=['DELETE'])
    app.add_url_rule('/properties/images/reorder', 'reorder_property_images', ImageController.reorder_property_images, methods=['PUT'])
    app.add_url_rule('/properties/<int:property_id>/images', 'get_property_images', ImageController.get_property_images, methods=['GET'])
    
    # Lease routes
    app.add_url_rule('/leases', 'create_lease', LeaseController.create_lease, methods=['POST'])
    app.add_url_rule('/leases', 'get_leases', LeaseController.get_leases, methods=['GET'])
    app.add_url_rule('/leases/<int:lease_id>', 'get_lease_by_id', LeaseController.get_lease_by_id, methods=['GET'])
    app.add_url_rule('/leases/<int:lease_id>', 'update_lease', LeaseController.update_lease, methods=['PUT'])
    app.add_url_rule('/leases/<int:lease_id>/terminate', 'terminate_lease', LeaseController.terminate_lease, methods=['POST'])
    app.add_url_rule('/leases/<int:lease_id>/payments', 'get_lease_payments', LeaseController.get_lease_payments, methods=['GET'])
    
    # Payment routes
    app.add_url_rule('/payments', 'get_payments', PaymentController.get_payments, methods=['GET'])
    app.add_url_rule('/payments/<int:payment_id>', 'get_payment_by_id', PaymentController.get_payment_by_id, methods=['GET'])
    app.add_url_rule('/payments', 'create_payment', PaymentController.create_payment, methods=['POST'])
    app.add_url_rule('/payments/<int:payment_id>/status', 'update_payment_status', PaymentController.update_payment_status, methods=['PUT'])
    app.add_url_rule('/payments/overdue', 'get_overdue_payments', PaymentController.get_overdue_payments, methods=['GET'])
    app.add_url_rule('/payments/<int:payment_id>/late-fee', 'add_late_fee', PaymentController.add_late_fee, methods=['POST'])
    app.add_url_rule('/payments/summary', 'get_payment_summary', PaymentController.get_payment_summary, methods=['GET'])
    app.add_url_rule('/payments/auto-late-fees', 'process_automatic_late_fees', PaymentController.process_automatic_late_fees, methods=['POST'])
    
    # Tenant routes
    app.add_url_rule('/tenants/profile', 'get_tenant_profile', TenantController.get_tenant_profile, methods=['GET'])
    app.add_url_rule('/tenants/profile', 'update_tenant_profile', TenantController.update_tenant_profile, methods=['PUT'])
    app.add_url_rule('/tenants/residences', 'get_current_residences', TenantController.get_current_residences, methods=['GET'])
    app.add_url_rule('/tenants/rental-history', 'get_rental_history', TenantController.get_rental_history, methods=['GET'])
    app.add_url_rule('/tenants/payments', 'get_tenant_payment_history', TenantController.get_payment_history, methods=['GET'])
    app.add_url_rule('/tenants/payments/upcoming', 'get_upcoming_payments', TenantController.get_upcoming_payments, methods=['GET'])
    app.add_url_rule('/tenants/dashboard', 'get_tenant_dashboard', TenantController.get_tenant_dashboard, methods=['GET'])
    
    # Manager routes
    app.add_url_rule('/managers/profile', 'get_manager_profile', ManagerController.get_manager_profile, methods=['GET'])
    app.add_url_rule('/managers/profile', 'update_manager_profile', ManagerController.update_manager_profile, methods=['PUT'])
    app.add_url_rule('/managers/dashboard', 'get_manager_dashboard', ManagerController.get_manager_dashboard, methods=['GET'])
    app.add_url_rule('/managers/analytics/revenue', 'get_revenue_analytics', ManagerController.get_revenue_analytics, methods=['GET'])
    app.add_url_rule('/managers/analytics/tenants', 'get_tenant_analytics', ManagerController.get_tenant_analytics, methods=['GET'])
    app.add_url_rule('/managers/maintenance', 'get_maintenance_requests', ManagerController.get_maintenance_requests, methods=['GET'])
    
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
                "properties": [
                    "GET /properties",
                    "GET /properties/<id>",
                    "POST /properties",
                    "PUT /properties/<id>",
                    "DELETE /properties/<id>",
                    "GET /properties/<id>/analytics",
                    "GET /managers/properties",
                    "GET /tenants/favorites",
                    "POST /favorites/toggle"
                ],
                "applications": [
                    "POST /applications",
                    "GET /applications",
                    "GET /applications/<id>",
                    "DELETE /applications/<id>",
                    "PUT /applications/<id>/status",
                    "GET /properties/<id>/applications",
                    "GET /managers/applications"
                ],
                "leases": [
                    "POST /leases",
                    "GET /leases",
                    "GET /leases/<id>",
                    "PUT /leases/<id>",
                    "POST /leases/<id>/terminate",
                    "GET /leases/<id>/payments"
                ],
                "payments": [
                    "GET /payments",
                    "GET /payments/<id>",
                    "POST /payments",
                    "PUT /payments/<id>/status",
                    "GET /payments/overdue",
                    "POST /payments/<id>/late-fee",
                    "GET /payments/summary",
                    "POST /payments/auto-late-fees"
                ],
                "tenants": [
                    "GET /tenants/profile",
                    "PUT /tenants/profile",
                    "GET /tenants/residences",
                    "GET /tenants/rental-history",
                    "GET /tenants/payments",
                    "GET /tenants/payments/upcoming",
                    "GET /tenants/dashboard"
                ],
                "managers": [
                    "GET /managers/profile",
                    "PUT /managers/profile",
                    "GET /managers/dashboard",
                    "GET /managers/analytics/revenue",
                    "GET /managers/analytics/tenants",
                    "GET /managers/maintenance"
                ],
                "images": [
                    "POST /properties/<id>/images/upload",
                    "DELETE /properties/images/delete",
                    "PUT /properties/images/reorder",
                    "GET /properties/<id>/images"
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
    """Create database tables - disabled since SQLite DB already exists"""
    with app.app_context():
        # Skip table creation since we have a working SQLite database
        print("Using existing SQLite database - skipping table creation")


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