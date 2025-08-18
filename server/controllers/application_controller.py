from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.database import db
from models.application import Application, ApplicationStatus
from models.property import Property
from models.user import User
from models.lease import Lease, LeaseStatus
from models import Tenant
from models.payment import Payment, PaymentStatus
from datetime import datetime, date
from dateutil.relativedelta import relativedelta


class ApplicationController:
    
    @staticmethod
    @jwt_required()
    def create_application():
        """Create a new rental application"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['property_id', 'first_name', 'last_name', 'email', 'phone_number', 'current_address']
            for field in required_fields:
                if field not in data:
                    return jsonify({"message": f"Missing required field: {field}"}), 400
            
            # Check if property exists
            property = Property.query.get(data['property_id'])
            if not property:
                return jsonify({"message": "Property not found"}), 404
            
            # Check if user already has an application for this property
            existing_application = Application.query.filter_by(
                user_id=current_user_id,
                property_id=data['property_id']
            ).first()
            
            if existing_application:
                return jsonify({"message": "You have already applied for this property"}), 409
            
            # Create application
            application = Application(
                user_id=current_user_id,
                property_id=data['property_id'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                email=data['email'],
                phone_number=data['phone_number'],
                current_address=data['current_address'],
                employment_status=data.get('employment_status'),
                monthly_income=data.get('monthly_income'),
                move_in_date=datetime.strptime(data['move_in_date'], '%Y-%m-%d').date() if data.get('move_in_date') else None,
                additional_info=data.get('additional_info'),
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
    
    @staticmethod
    @jwt_required()
    def get_user_applications():
        """Get all applications for the current user"""
        try:
            current_user_id = get_jwt_identity()
            
            applications = Application.query.filter_by(user_id=current_user_id)\
                .order_by(Application.created_at.desc()).all()
            
            return jsonify([app.to_dict() for app in applications]), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching applications: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_property_applications(property_id):
        """Get all applications for a specific property (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            
            # Verify the property belongs to the current manager
            property = Property.query.filter_by(id=property_id, manager_id=current_user_id).first()
            if not property:
                return jsonify({"message": "Property not found or access denied"}), 404
            
            applications = Application.query.filter_by(property_id=property_id)\
                .order_by(Application.created_at.desc()).all()
            
            return jsonify([app.to_dict() for app in applications]), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching property applications: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_manager_applications():
        """Get all applications for properties managed by the current user"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get all applications for properties managed by this user
            applications = Application.query.join(Property)\
                .filter(Property.manager_id == current_user_id)\
                .order_by(Application.created_at.desc()).all()
            
            return jsonify([app.to_dict() for app in applications]), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching manager applications: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def update_application_status(application_id):
        """Update application status (Manager only) - Auto-creates lease when approved"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            if 'status' not in data:
                return jsonify({"message": "Status is required"}), 400
            
            # Validate status
            try:
                new_status = ApplicationStatus(data['status'])
            except ValueError:
                return jsonify({"message": "Invalid status"}), 400
            
            # Get application and verify manager ownership
            application = Application.query.join(Property)\
                .filter(
                    Application.id == application_id,
                    Property.manager_id == current_user_id
                ).first()
            
            if not application:
                return jsonify({"message": "Application not found or access denied"}), 404
            
            old_status = application.status
            application.status = new_status
            application.updated_at = datetime.utcnow()
            
            # Add review notes if provided
            if 'review_notes' in data:
                application.review_notes = data['review_notes']
            
            # AUTO-CREATE LEASE WHEN APPLICATION IS APPROVED
            lease_created = None
            if new_status == ApplicationStatus.APPROVED and old_status != ApplicationStatus.APPROVED:
                lease_created = ApplicationController._create_lease_from_application(application, data)
            
            db.session.commit()
            
            response_data = {
                "message": "Application status updated successfully",
                "application": application.to_dict()
            }
            
            # Include lease information if created
            if lease_created:
                response_data["lease_created"] = lease_created.to_dict()
                response_data["message"] = "Application approved and lease created successfully"
            
            return jsonify(response_data), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error updating application status: {str(e)}"}), 500
    
    @staticmethod
    def _create_lease_from_application(application, data):
        """Create a lease automatically from an approved application"""
        try:
            property = Property.query.get(application.property_id)
            
            # Get tenant record - create if doesn't exist
            tenant = Tenant.query.filter_by(user_id=application.user_id).first()
            if not tenant:
                # Create tenant record
                user = User.query.get(application.user_id)
                tenant = Tenant(
                    user_id=application.user_id,
                    first_name=application.first_name,
                    last_name=application.last_name,
                    email=application.email,
                    phone_number=application.phone_number,
                    current_address=application.current_address
                )
                db.session.add(tenant)
                db.session.flush()  # Get tenant ID
            
            # Calculate lease dates
            start_date = application.move_in_date or date.today()
            # Default to 1 year lease
            end_date = start_date + relativedelta(years=1)
            
            # Override dates if provided in request
            if 'lease_start_date' in data:
                start_date = datetime.strptime(data['lease_start_date'], '%Y-%m-%d').date()
            if 'lease_end_date' in data:
                end_date = datetime.strptime(data['lease_end_date'], '%Y-%m-%d').date()
            
            # Create lease
            lease = Lease(
                tenant_id=tenant.id,
                property_id=application.property_id,
                start_date=start_date,
                end_date=end_date,
                monthly_rent=property.rent_amount,
                security_deposit=property.security_deposit,
                status=LeaseStatus.ACTIVE,
                terms_and_conditions=data.get('lease_terms', 'Standard lease agreement'),
                special_provisions=f"Created from application #{application.id}"
            )
            
            db.session.add(lease)
            db.session.flush()  # Get lease ID
            
            # Auto-generate payment schedule
            ApplicationController._generate_lease_payments(lease)
            
            # Update property availability
            property.availability_status = 'rented'
            
            return lease
            
        except Exception as e:
            raise Exception(f"Error creating lease from application: {str(e)}")
    
    @staticmethod
    def _generate_lease_payments(lease):
        """Generate monthly payment records for a lease"""
        try:
            current_date = lease.start_date
            end_date = lease.end_date
            
            while current_date <= end_date:
                # Create monthly rent payment using Prisma schema
                payment = Payment(
                    lease_id=lease.id,
                    amount_due=lease.rent,  # Use new field name
                    amount_paid=0,  # Initially unpaid
                    payment_status=PaymentStatus.PENDING,
                    due_date=current_date,
                    payment_date=current_date  # Required field in Prisma
                )
                db.session.add(payment)
                
                # Move to next month
                current_date = current_date + relativedelta(months=1)
            
            # Create security deposit payment if applicable
            if lease.deposit and lease.deposit > 0:
                security_payment = Payment(
                    lease_id=lease.id,
                    amount_due=lease.deposit,  # Use new field name
                    amount_paid=0,  # Initially unpaid
                    payment_status=PaymentStatus.PENDING,
                    due_date=lease.start_date,
                    payment_date=lease.start_date  # Required field in Prisma
                )
                db.session.add(security_payment)
                
        except Exception as e:
            raise Exception(f"Error generating lease payments: {str(e)}")
    
    @staticmethod
    @jwt_required()
    def get_application_by_id(application_id):
        """Get a specific application by ID"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get application
            application = Application.query.get(application_id)
            if not application:
                return jsonify({"message": "Application not found"}), 404
            
            # Check if user has access to this application
            # Either the applicant or the property manager
            property = Property.query.get(application.property_id)
            if application.user_id != current_user_id and property.manager_id != current_user_id:
                return jsonify({"message": "Access denied"}), 403
            
            return jsonify(application.to_dict()), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching application: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def delete_application(application_id):
        """Delete an application (Applicant only, before review)"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get application
            application = Application.query.filter_by(
                id=application_id,
                user_id=current_user_id
            ).first()
            
            if not application:
                return jsonify({"message": "Application not found"}), 404
            
            # Only allow deletion if application is still pending
            if application.status != ApplicationStatus.PENDING:
                return jsonify({"message": "Cannot delete application that has been reviewed"}), 400
            
            db.session.delete(application)
            db.session.commit()
            
            return jsonify({"message": "Application deleted successfully"}), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error deleting application: {str(e)}"}), 500