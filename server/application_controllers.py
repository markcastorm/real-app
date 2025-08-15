from flask import request, jsonify
from models_real_estate import db, Application, ApplicationStatus, Property, Tenant, Manager
from datetime import datetime

def create_application():
    """Create a new rental application"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['propertyId', 'tenantId', 'name', 'email', 'phoneNumber']
        for field in required_fields:
            if field not in data:
                return jsonify({"message": f"Missing required field: {field}"}), 400

        # Verify property and tenant exist
        property = Property.query.get(data['propertyId'])
        tenant = Tenant.query.get(data['tenantId'])

        if not property:
            return jsonify({"message": "Property not found"}), 404
        if not tenant:
            return jsonify({"message": "Tenant not found"}), 404

        # Check if application already exists for this tenant and property
        existing_app = Application.query.filter_by(
            property_id=data['propertyId'],
            tenant_id=data['tenantId']
        ).first()

        if existing_app:
            return jsonify({"message": "Application already exists for this property"}), 409

        # Create application
        application = Application(
            property_id=data['propertyId'],
            tenant_id=data['tenantId'],
            name=data['name'],
            email=data['email'],
            phone_number=data['phoneNumber'],
            message=data.get('message', ''),
            application_date=datetime.utcnow(),
            status=ApplicationStatus.PENDING
        )

        db.session.add(application)
        db.session.commit()

        return jsonify({
            "message": "Application submitted successfully",
            "application": application.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error creating application: {str(e)}"}), 500

def get_applications():
    """Get applications with optional filtering"""
    try:
        # Get query parameters
        manager_id = request.args.get('managerId', type=int)
        tenant_id = request.args.get('tenantId', type=int)
        property_id = request.args.get('propertyId', type=int)
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('perPage', 20, type=int)

        # Build query
        query = Application.query.join(Property).join(Tenant)

        # Apply filters
        if manager_id:
            query = query.join(Manager).filter(Manager.id == manager_id)

        if tenant_id:
            query = query.filter(Application.tenant_id == tenant_id)

        if property_id:
            query = query.filter(Application.property_id == property_id)

        if status:
            try:
                status_enum = ApplicationStatus(status)
                query = query.filter(Application.status == status_enum)
            except ValueError:
                return jsonify({"message": "Invalid status value"}), 400

        # Order by application date (newest first)
        query = query.order_by(Application.application_date.desc())

        # Paginate
        applications = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )

        # Convert to dict and include property details
        result = []
        for app in applications.items:
            app_dict = app.to_dict()
            app_dict['property'] = app.property.to_dict()
            app_dict['tenant'] = app.tenant.to_dict()
            result.append(app_dict)

        return jsonify({
            'applications': result,
            'total': applications.total,
            'pages': applications.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': applications.has_next,
            'has_prev': applications.has_prev
        }), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching applications: {str(e)}"}), 500

def get_application_by_id(application_id):
    """Get a single application by ID"""
    try:
        application = Application.query.options(
            db.joinedload(Application.property),
            db.joinedload(Application.tenant)
        ).get(application_id)

        if not application:
            return jsonify({"message": "Application not found"}), 404

        app_dict = application.to_dict()
        app_dict['property'] = application.property.to_dict()
        app_dict['tenant'] = application.tenant.to_dict()

        return jsonify(app_dict), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching application: {str(e)}"}), 500

def update_application_status(application_id):
    """Update application status (Manager only)"""
    try:
        data = request.get_json()
        
        if 'status' not in data:
            return jsonify({"message": "Status is required"}), 400

        application = Application.query.get(application_id)
        if not application:
            return jsonify({"message": "Application not found"}), 404

        try:
            new_status = ApplicationStatus(data['status'])
        except ValueError:
            return jsonify({"message": "Invalid status value"}), 400

        application.status = new_status
        db.session.commit()

        # Include property and tenant details in response
        app_dict = application.to_dict()
        app_dict['property'] = application.property.to_dict()
        app_dict['tenant'] = application.tenant.to_dict()

        return jsonify({
            "message": "Application status updated successfully",
            "application": app_dict
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error updating application: {str(e)}"}), 500

def delete_application(application_id):
    """Delete an application"""
    try:
        application = Application.query.get(application_id)
        if not application:
            return jsonify({"message": "Application not found"}), 404

        db.session.delete(application)
        db.session.commit()

        return jsonify({"message": "Application deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Error deleting application: {str(e)}"}), 500

def get_tenant_applications(tenant_id):
    """Get all applications for a specific tenant"""
    try:
        tenant = Tenant.query.get(tenant_id)
        if not tenant:
            return jsonify({"message": "Tenant not found"}), 404

        applications = Application.query.filter_by(tenant_id=tenant_id).order_by(
            Application.application_date.desc()
        ).all()

        result = []
        for app in applications:
            app_dict = app.to_dict()
            app_dict['property'] = app.property.to_dict()
            result.append(app_dict)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching tenant applications: {str(e)}"}), 500

def get_manager_applications(manager_id):
    """Get all applications for properties managed by a specific manager"""
    try:
        manager = Manager.query.get(manager_id)
        if not manager:
            return jsonify({"message": "Manager not found"}), 404

        # Get applications for all properties managed by this manager
        applications = Application.query.join(Property).filter(
            Property.manager_id == manager_id
        ).order_by(Application.application_date.desc()).all()

        result = []
        for app in applications:
            app_dict = app.to_dict()
            app_dict['property'] = app.property.to_dict()
            app_dict['tenant'] = app.tenant.to_dict()
            result.append(app_dict)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching manager applications: {str(e)}"}), 500

def get_property_applications(property_id):
    """Get all applications for a specific property"""
    try:
        property = Property.query.get(property_id)
        if not property:
            return jsonify({"message": "Property not found"}), 404

        applications = Application.query.filter_by(property_id=property_id).order_by(
            Application.application_date.desc()
        ).all()

        result = []
        for app in applications:
            app_dict = app.to_dict()
            app_dict['tenant'] = app.tenant.to_dict()
            result.append(app_dict)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching property applications: {str(e)}"}), 500

def get_application_stats():
    """Get application statistics"""
    try:
        total_applications = Application.query.count()
        pending_applications = Application.query.filter_by(status=ApplicationStatus.PENDING).count()
        approved_applications = Application.query.filter_by(status=ApplicationStatus.APPROVED).count()
        denied_applications = Application.query.filter_by(status=ApplicationStatus.DENIED).count()

        stats = {
            'total': total_applications,
            'pending': pending_applications,
            'approved': approved_applications,
            'denied': denied_applications,
            'pending_percentage': (pending_applications / total_applications * 100) if total_applications > 0 else 0,
            'approved_percentage': (approved_applications / total_applications * 100) if total_applications > 0 else 0,
            'denied_percentage': (denied_applications / total_applications * 100) if total_applications > 0 else 0
        }

        return jsonify(stats), 200

    except Exception as e:
        return jsonify({"message": f"Error fetching application stats: {str(e)}"}), 500