from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import and_, or_
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
from models.database import db
from models.lease import Lease, LeaseStatus
from models.property import Property
from models import Tenant
from models.payment import Payment, PaymentStatus
from models.user import User


class LeaseController:
    
    @staticmethod
    @jwt_required()
    def create_lease():
        """Create a new lease (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['tenant_id', 'property_id', 'start_date', 'end_date', 'monthly_rent']
            for field in required_fields:
                if field not in data:
                    return jsonify({"message": f"Missing required field: {field}"}), 400
            
            # Verify the property belongs to the current manager
            property = Property.query.filter_by(id=data['property_id'], manager_id=current_user_id).first()
            if not property:
                return jsonify({"message": "Property not found or access denied"}), 404
            
            # Verify tenant exists
            tenant = Tenant.query.get(data['tenant_id'])
            if not tenant:
                return jsonify({"message": "Tenant not found"}), 404
            
            # Check for overlapping leases on the same property
            start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
            end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
            
            overlapping_lease = Lease.query.filter(
                and_(
                    Lease.property_id == data['property_id'],
                    Lease.status.in_([LeaseStatus.ACTIVE, LeaseStatus.PENDING]),
                    or_(
                        and_(Lease.start_date <= start_date, Lease.end_date >= start_date),
                        and_(Lease.start_date <= end_date, Lease.end_date >= end_date),
                        and_(Lease.start_date >= start_date, Lease.end_date <= end_date)
                    )
                )
            ).first()
            
            if overlapping_lease:
                return jsonify({"message": "Property already has an active lease during this period"}), 409
            
            # Create lease
            lease = Lease(
                tenant_id=data['tenant_id'],
                property_id=data['property_id'],
                start_date=start_date,
                end_date=end_date,
                monthly_rent=data['monthly_rent'],
                security_deposit=data.get('security_deposit'),
                status=data.get('status', LeaseStatus.PENDING),
                terms_and_conditions=data.get('terms_and_conditions'),
                special_provisions=data.get('special_provisions')
            )
            
            db.session.add(lease)
            db.session.flush()  # Get the lease ID
            
            # Auto-generate monthly payment records
            LeaseController._generate_lease_payments(lease)
            
            # Update property availability
            if lease.status == LeaseStatus.ACTIVE:
                property.availability_status = 'rented'
            
            db.session.commit()
            
            return jsonify({
                "message": "Lease created successfully",
                "lease": lease.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error creating lease: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_leases():
        """Get leases for the current user (tenant sees their leases, manager sees all their property leases)"""
        try:
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            
            if not current_user:
                return jsonify({"message": "User not found"}), 404
            
            if current_user.is_tenant():
                # Get tenant's leases
                tenant = Tenant.query.filter_by(user_id=current_user_id).first()
                if not tenant:
                    return jsonify({"message": "Tenant profile not found"}), 404
                
                leases = Lease.query.filter_by(tenant_id=tenant.id)\
                    .order_by(Lease.start_date.desc()).all()
            
            elif current_user.is_manager():
                # Get leases for manager's properties
                leases = Lease.query.join(Property)\
                    .filter(Property.manager_id == current_user_id)\
                    .order_by(Lease.start_date.desc()).all()
            
            else:
                return jsonify({"message": "Invalid user role"}), 403
            
            return jsonify([lease.to_dict() for lease in leases]), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching leases: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_lease_by_id(lease_id):
        """Get a specific lease by ID"""
        try:
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            
            lease = Lease.query.get(lease_id)
            if not lease:
                return jsonify({"message": "Lease not found"}), 404
            
            # Check access permissions
            has_access = False
            if current_user.is_tenant():
                tenant = Tenant.query.filter_by(user_id=current_user_id).first()
                has_access = tenant and lease.tenant_id == tenant.id
            elif current_user.is_manager():
                property = Property.query.get(lease.property_id)
                has_access = property and property.manager_id == current_user_id
            
            if not has_access:
                return jsonify({"message": "Access denied"}), 403
            
            return jsonify(lease.to_dict()), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching lease: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def update_lease(lease_id):
        """Update lease details (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Get lease and verify manager ownership
            lease = Lease.query.join(Property)\
                .filter(
                    Lease.id == lease_id,
                    Property.manager_id == current_user_id
                ).first()
            
            if not lease:
                return jsonify({"message": "Lease not found or access denied"}), 404
            
            # Update allowed fields
            updatable_fields = [
                'monthly_rent', 'security_deposit', 'status', 
                'terms_and_conditions', 'special_provisions'
            ]
            
            for field in updatable_fields:
                if field in data:
                    if field == 'status':
                        try:
                            lease.status = LeaseStatus(data[field])
                        except ValueError:
                            return jsonify({"message": f"Invalid status: {data[field]}"}), 400
                    else:
                        setattr(lease, field, data[field])
            
            lease.updated_at = datetime.utcnow()
            
            # Update property availability based on lease status
            property = Property.query.get(lease.property_id)
            if lease.status == LeaseStatus.ACTIVE:
                property.availability_status = 'rented'
            elif lease.status in [LeaseStatus.EXPIRED, LeaseStatus.TERMINATED]:
                property.availability_status = 'available'
            
            db.session.commit()
            
            return jsonify({
                "message": "Lease updated successfully",
                "lease": lease.to_dict()
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error updating lease: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def terminate_lease(lease_id):
        """Terminate a lease early (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Get lease and verify manager ownership
            lease = Lease.query.join(Property)\
                .filter(
                    Lease.id == lease_id,
                    Property.manager_id == current_user_id
                ).first()
            
            if not lease:
                return jsonify({"message": "Lease not found or access denied"}), 404
            
            if lease.status != LeaseStatus.ACTIVE:
                return jsonify({"message": "Only active leases can be terminated"}), 400
            
            # Set termination date
            termination_date = date.today()
            if 'termination_date' in data:
                termination_date = datetime.strptime(data['termination_date'], '%Y-%m-%d').date()
            
            lease.end_date = termination_date
            lease.status = LeaseStatus.TERMINATED
            lease.special_provisions = f"Terminated early on {termination_date}. " + \
                                     (lease.special_provisions or "")
            
            # Update property availability
            property = Property.query.get(lease.property_id)
            property.availability_status = 'available'
            
            # Cancel future payments
            future_payments = Payment.query.filter(
                and_(
                    Payment.lease_id == lease_id,
                    Payment.due_date > termination_date,
                    Payment.status == PaymentStatus.PENDING
                )
            ).all()
            
            for payment in future_payments:
                db.session.delete(payment)
            
            db.session.commit()
            
            return jsonify({
                "message": "Lease terminated successfully",
                "lease": lease.to_dict()
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error terminating lease: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_lease_payments(lease_id):
        """Get all payments for a specific lease"""
        try:
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            
            lease = Lease.query.get(lease_id)
            if not lease:
                return jsonify({"message": "Lease not found"}), 404
            
            # Check access permissions
            has_access = False
            if current_user.is_tenant():
                tenant = Tenant.query.filter_by(user_id=current_user_id).first()
                has_access = tenant and lease.tenant_id == tenant.id
            elif current_user.is_manager():
                property = Property.query.get(lease.property_id)
                has_access = property and property.manager_id == current_user_id
            
            if not has_access:
                return jsonify({"message": "Access denied"}), 403
            
            payments = Payment.query.filter_by(lease_id=lease_id)\
                .order_by(Payment.due_date.desc()).all()
            
            return jsonify([payment.to_dict() for payment in payments]), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching lease payments: {str(e)}"}), 500
    
    @staticmethod
    def _generate_lease_payments(lease):
        """Generate monthly payment records for a lease"""
        try:
            current_date = lease.start_date
            end_date = lease.end_date
            
            while current_date <= end_date:
                # Create monthly rent payment
                payment = Payment(
                    lease_id=lease.id,
                    amount=lease.monthly_rent,
                    payment_type=PaymentType.RENT,
                    status=PaymentStatus.PENDING,
                    due_date=current_date,
                    description=f"Monthly rent for {current_date.strftime('%B %Y')}"
                )
                db.session.add(payment)
                
                # Move to next month
                current_date = current_date + relativedelta(months=1)
            
            # Create security deposit payment if applicable
            if lease.security_deposit and lease.security_deposit > 0:
                security_payment = Payment(
                    lease_id=lease.id,
                    amount=lease.security_deposit,
                    payment_type=PaymentType.SECURITY_DEPOSIT,
                    status=PaymentStatus.PENDING,
                    due_date=lease.start_date,
                    description="Security deposit"
                )
                db.session.add(security_payment)
                
        except Exception as e:
            raise Exception(f"Error generating lease payments: {str(e)}")