from flask import request, jsonify
from models_real_estate import db, User, Tenant, Manager, Profile, TenantDetail, ManagerDetail
from datetime import datetime

# Tenant Controllers
def create_tenant():
    """Create a new tenant profile"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['userId', 'name', 'email', 'phoneNumber']
        for field in required_fields:
            if field not in data:
                return jsonify({"message": f"Missing required field: {field}"}), 400

        # Check if user exists and is a tenant
        user = User.query.get(data['userId'])
        if not user:
            return jsonify({"message": "User not found"}), 404
        
        if user.role.value != 'tenant':
            return jsonify({"message": "User is not a tenant"}), 400

        # Check if tenant profile already exists
        existing_tenant = Tenant.query.filter_by(user_id=data['userId']).first()
        if existing_tenant:
            return jsonify({"message": "Tenant profile already exists"}), 409

        # Create tenant
        tenant = Tenant(
            user_id=data['userId'],
            name=data['name'],
            email=data['email'],
            phone_number=data['phoneNumber']
        )

        db.session.add(tenant)
        db.session.commit()

        return jsonify({
            "message": "Tenant created successfully",
            "tenant": tenant.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error creating tenant: {str(e)}"}), 500

def get_tenant_by_user_id(user_id):
    """Get tenant by user ID"""
    try:
        tenant = Tenant.query.filter_by(user_id=user_id).first()
        if not tenant:
            return jsonify({"message": "Tenant not found"}), 404

        return jsonify(tenant.to_dict()), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching tenant: {str(e)}"}), 500

def get_tenant_by_id(tenant_id):
    """Get tenant by tenant ID"""
    try:
        tenant = Tenant.query.get(tenant_id)
        if not tenant:
            return jsonify({"message": "Tenant not found"}), 404

        return jsonify(tenant.to_dict()), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching tenant: {str(e)}"}), 500

def update_tenant(tenant_id):
    """Update tenant information"""
    try:
        tenant = Tenant.query.get(tenant_id)
        if not tenant:
            return jsonify({"message": "Tenant not found"}), 404

        data = request.get_json()

        # Update allowed fields
        if 'name' in data:
            tenant.name = data['name']
        if 'email' in data:
            tenant.email = data['email']
        if 'phoneNumber' in data:
            tenant.phone_number = data['phoneNumber']

        db.session.commit()

        return jsonify({
            "message": "Tenant updated successfully",
            "tenant": tenant.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error updating tenant: {str(e)}"}), 500

def get_all_tenants():
    """Get all tenants (with pagination)"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('perPage', 20, type=int)

        tenants = Tenant.query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )

        return jsonify({
            'tenants': [tenant.to_dict() for tenant in tenants.items],
            'total': tenants.total,
            'pages': tenants.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': tenants.has_next,
            'has_prev': tenants.has_prev
        }), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching tenants: {str(e)}"}), 500

# Manager Controllers
def create_manager():
    """Create a new manager profile"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['userId', 'name', 'email', 'phoneNumber']
        for field in required_fields:
            if field not in data:
                return jsonify({"message": f"Missing required field: {field}"}), 400

        # Check if user exists and is a manager
        user = User.query.get(data['userId'])
        if not user:
            return jsonify({"message": "User not found"}), 404
        
        if user.role.value != 'manager':
            return jsonify({"message": "User is not a manager"}), 400

        # Check if manager profile already exists
        existing_manager = Manager.query.filter_by(user_id=data['userId']).first()
        if existing_manager:
            return jsonify({"message": "Manager profile already exists"}), 409

        # Create manager
        manager = Manager(
            user_id=data['userId'],
            name=data['name'],
            email=data['email'],
            phone_number=data['phoneNumber']
        )

        db.session.add(manager)
        db.session.commit()

        return jsonify({
            "message": "Manager created successfully",
            "manager": manager.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error creating manager: {str(e)}"}), 500

def get_manager_by_user_id(user_id):
    """Get manager by user ID"""
    try:
        manager = Manager.query.filter_by(user_id=user_id).first()
        if not manager:
            return jsonify({"message": "Manager not found"}), 404

        return jsonify(manager.to_dict()), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching manager: {str(e)}"}), 500

def get_manager_by_id(manager_id):
    """Get manager by manager ID"""
    try:
        manager = Manager.query.get(manager_id)
        if not manager:
            return jsonify({"message": "Manager not found"}), 404

        manager_dict = manager.to_dict()
        # Include property count
        manager_dict['property_count'] = len(manager.managed_properties)

        return jsonify(manager_dict), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching manager: {str(e)}"}), 500

def update_manager(manager_id):
    """Update manager information"""
    try:
        manager = Manager.query.get(manager_id)
        if not manager:
            return jsonify({"message": "Manager not found"}), 404

        data = request.get_json()

        # Update allowed fields
        if 'name' in data:
            manager.name = data['name']
        if 'email' in data:
            manager.email = data['email']
        if 'phoneNumber' in data:
            manager.phone_number = data['phoneNumber']

        db.session.commit()

        return jsonify({
            "message": "Manager updated successfully",
            "manager": manager.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error updating manager: {str(e)}"}), 500

def get_all_managers():
    """Get all managers (with pagination)"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('perPage', 20, type=int)

        managers = Manager.query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )

        return jsonify({
            'managers': [manager.to_dict() for manager in managers.items],
            'total': managers.total,
            'pages': managers.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': managers.has_next,
            'has_prev': managers.has_prev
        }), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching managers: {str(e)}"}), 500

# Profile Controllers
def create_or_update_profile():
    """Create or update user profile"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['userId', 'firstName', 'lastName', 'phoneNumber', 'location']
        for field in required_fields:
            if field not in data:
                return jsonify({"message": f"Missing required field: {field}"}), 400

        # Check if user exists
        user = User.query.get(data['userId'])
        if not user:
            return jsonify({"message": "User not found"}), 404

        # Check if profile exists
        profile = Profile.query.filter_by(user_id=data['userId']).first()

        if profile:
            # Update existing profile
            profile.first_name = data['firstName']
            profile.last_name = data['lastName']
            profile.phone_number = data['phoneNumber']
            profile.location = data['location']
            profile.image = data.get('image')
            profile.bio = data.get('bio')
            if 'dateOfBirth' in data and data['dateOfBirth']:
                profile.date_of_birth = datetime.strptime(data['dateOfBirth'], '%Y-%m-%d').date()
            profile.updated_at = datetime.utcnow()
            
            message = "Profile updated successfully"
        else:
            # Create new profile
            profile = Profile(
                user_id=data['userId'],
                first_name=data['firstName'],
                last_name=data['lastName'],
                phone_number=data['phoneNumber'],
                location=data['location'],
                image=data.get('image'),
                bio=data.get('bio')
            )
            
            if 'dateOfBirth' in data and data['dateOfBirth']:
                profile.date_of_birth = datetime.strptime(data['dateOfBirth'], '%Y-%m-%d').date()
            
            db.session.add(profile)
            message = "Profile created successfully"

        db.session.commit()

        return jsonify({
            "message": message,
            "profile": profile.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error managing profile: {str(e)}"}), 500

def get_profile_by_user_id(user_id):
    """Get user profile by user ID"""
    try:
        profile = Profile.query.filter_by(user_id=user_id).first()
        if not profile:
            return jsonify({"message": "Profile not found"}), 404

        return jsonify(profile.to_dict()), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching profile: {str(e)}"}), 500

# Helper function to create tenant/manager profile on user creation
def create_user_profile_on_signup(user_id, role, name, email):
    """Automatically create tenant or manager profile when user signs up"""
    try:
        if role == 'tenant':
            # Create tenant profile with default phone number
            tenant = Tenant(
                user_id=user_id,
                name=name,
                email=email,
                phone_number=""  # Will be updated when user completes profile
            )
            db.session.add(tenant)
        elif role == 'manager':
            # Create manager profile with default phone number
            manager = Manager(
                user_id=user_id,
                name=name,
                email=email,
                phone_number=""  # Will be updated when user completes profile
            )
            db.session.add(manager)
        
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f"Error creating user profile: {str(e)}")
        return False

def delete_tenant(tenant_id):
    """Delete a tenant (admin only)"""
    try:
        tenant = Tenant.query.get(tenant_id)
        if not tenant:
            return jsonify({"message": "Tenant not found"}), 404

        db.session.delete(tenant)
        db.session.commit()

        return jsonify({"message": "Tenant deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error deleting tenant: {str(e)}"}), 500

def delete_manager(manager_id):
    """Delete a manager (admin only)"""
    try:
        manager = Manager.query.get(manager_id)
        if not manager:
            return jsonify({"message": "Manager not found"}), 404

        # Check if manager has properties
        if manager.managed_properties:
            return jsonify({"message": "Cannot delete manager with active properties"}), 400

        db.session.delete(manager)
        db.session.commit()

        return jsonify({"message": "Manager deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error deleting manager: {str(e)}"}), 500