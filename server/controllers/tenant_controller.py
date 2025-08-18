from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import and_, or_, func
from datetime import datetime, date
from models.database import db
from models import Tenant
from models.user import User
from models.property import Property
from models.lease import Lease, LeaseStatus
from models.payment import Payment, PaymentStatus
from models.application import Application
from models.favorite import Favorite


class TenantController:
    
    @staticmethod
    @jwt_required()
    def get_tenant_profile():
        """Get current tenant's profile"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get or create tenant profile
            tenant = Tenant.query.filter_by(user_id=current_user_id).first()
            if not tenant:
                # Create basic tenant profile if doesn't exist
                user = User.query.get(current_user_id)
                tenant = Tenant(
                    user_id=current_user_id,
                    first_name=user.username,
                    last_name="",
                    email=user.email,
                    phone_number="",
                    current_address=""
                )
                db.session.add(tenant)
                db.session.commit()
            
            return jsonify(tenant.to_dict()), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching tenant profile: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def update_tenant_profile():
        """Update tenant profile"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Get or create tenant profile
            tenant = Tenant.query.filter_by(user_id=current_user_id).first()
            if not tenant:
                user = User.query.get(current_user_id)
                tenant = Tenant(user_id=current_user_id)
                db.session.add(tenant)
            
            # Update allowed fields
            updatable_fields = [
                'first_name', 'last_name', 'email', 'phone_number', 
                'current_address', 'emergency_contact_name', 'emergency_contact_phone',
                'employment_status', 'employer_name', 'monthly_income',
                'previous_address', 'rental_history'
            ]
            
            for field in updatable_fields:
                if field in data:
                    setattr(tenant, field, data[field])
            
            tenant.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                "message": "Profile updated successfully",
                "profile": tenant.to_dict()
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error updating profile: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_current_residences():
        """Get tenant's current active residences"""
        try:
            current_user_id = get_jwt_identity()
            
            tenant = Tenant.query.filter_by(user_id=current_user_id).first()
            if not tenant:
                return jsonify({"message": "Tenant profile not found"}), 404
            
            # Get active leases
            active_leases = Lease.query.filter_by(
                tenant_id=tenant.id,
                status=LeaseStatus.ACTIVE
            ).all()
            
            residences = []
            for lease in active_leases:
                property = Property.query.get(lease.property_id)
                if property:
                    residence_data = {
                        "lease": lease.to_dict(),
                        "property": property.to_dict(),
                        "next_payment_due": TenantController._get_next_payment_due(lease.id),
                        "rent_amount": float(lease.monthly_rent),
                        "lease_end_date": lease.end_date.isoformat()
                    }
                    residences.append(residence_data)
            
            return jsonify(residences), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching current residences: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_rental_history():
        """Get tenant's complete rental history"""
        try:
            current_user_id = get_jwt_identity()
            
            tenant = Tenant.query.filter_by(user_id=current_user_id).first()
            if not tenant:
                return jsonify({"message": "Tenant profile not found"}), 404
            
            # Get all leases (past and present)
            all_leases = Lease.query.filter_by(tenant_id=tenant.id)\
                .order_by(Lease.start_date.desc()).all()
            
            rental_history = []
            for lease in all_leases:
                property = Property.query.get(lease.property_id)
                if property:
                    # Calculate total payments made
                    total_paid = db.session.query(func.sum(Payment.amount))\
                        .filter(
                            Payment.lease_id == lease.id,
                            Payment.status == PaymentStatus.COMPLETED
                        ).scalar() or 0
                    
                    history_entry = {
                        "lease": lease.to_dict(),
                        "property": {
                            "id": property.id,
                            "title": property.title,
                            "address": property.location.address if property.location else "",
                            "rent_amount": float(property.rent_amount)
                        },
                        "total_paid": float(total_paid),
                        "duration_months": TenantController._calculate_lease_duration(lease),
                        "status": lease.status.value
                    }
                    rental_history.append(history_entry)
            
            return jsonify(rental_history), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching rental history: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_payment_history():
        """Get tenant's payment history"""
        try:
            current_user_id = get_jwt_identity()
            
            tenant = Tenant.query.filter_by(user_id=current_user_id).first()
            if not tenant:
                return jsonify({"message": "Tenant profile not found"}), 404
            
            # Get query parameters
            page = request.args.get('page', 1, type=int)
            per_page = min(request.args.get('per_page', 20, type=int), 100)
            status = request.args.get('status')
            
            # Build query
            query = Payment.query.join(Lease)\
                .filter(Lease.tenant_id == tenant.id)
            
            # Filter by status if provided
            if status:
                try:
                    status_enum = PaymentStatus(status)
                    query = query.filter(Payment.status == status_enum)
                except ValueError:
                    return jsonify({"message": f"Invalid status: {status}"}), 400
            
            # Order by due date (most recent first)
            query = query.order_by(Payment.due_date.desc())
            
            # Paginate
            payments = query.paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
            
            # Calculate summary
            total_paid = db.session.query(func.sum(Payment.amount))\
                .join(Lease)\
                .filter(
                    Lease.tenant_id == tenant.id,
                    Payment.status == PaymentStatus.COMPLETED
                ).scalar() or 0
            
            return jsonify({
                'payments': [payment.to_dict() for payment in payments.items],
                'summary': {
                    'total_paid': float(total_paid),
                    'total_payments': payments.total
                },
                'pagination': {
                    'total': payments.total,
                    'pages': payments.pages,
                    'current_page': page,
                    'per_page': per_page,
                    'has_next': payments.has_next,
                    'has_prev': payments.has_prev
                }
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching payment history: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_upcoming_payments():
        """Get tenant's upcoming payments"""
        try:
            current_user_id = get_jwt_identity()
            
            tenant = Tenant.query.filter_by(user_id=current_user_id).first()
            if not tenant:
                return jsonify({"message": "Tenant profile not found"}), 404
            
            # Get upcoming payments (next 60 days)
            from datetime import timedelta
            future_date = date.today() + timedelta(days=60)
            
            upcoming_payments = Payment.query.join(Lease)\
                .filter(
                    Lease.tenant_id == tenant.id,
                    Payment.status == PaymentStatus.PENDING,
                    Payment.due_date >= date.today(),
                    Payment.due_date <= future_date
                )\
                .order_by(Payment.due_date.asc()).all()
            
            return jsonify([payment.to_dict() for payment in upcoming_payments]), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching upcoming payments: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_tenant_dashboard():
        """Get tenant dashboard summary"""
        try:
            current_user_id = get_jwt_identity()
            
            tenant = Tenant.query.filter_by(user_id=current_user_id).first()
            if not tenant:
                return jsonify({"message": "Tenant profile not found"}), 404
            
            # Active leases count
            active_leases_count = Lease.query.filter_by(
                tenant_id=tenant.id,
                status=LeaseStatus.ACTIVE
            ).count()
            
            # Total applications
            total_applications = Application.query.filter_by(tenant_id=tenant.id).count()
            
            # Pending applications
            pending_applications = Application.query.filter_by(
                tenant_id=tenant.id,
                status='pending'
            ).count()
            
            # Overdue payments
            overdue_payments = Payment.query.join(Lease)\
                .filter(
                    Lease.tenant_id == tenant.id,
                    Payment.status == PaymentStatus.PENDING,
                    Payment.due_date < date.today()
                ).count()
            
            # Next payment amount and date
            next_payment = Payment.query.join(Lease)\
                .filter(
                    Lease.tenant_id == tenant.id,
                    Payment.status == PaymentStatus.PENDING,
                    Payment.due_date >= date.today()
                )\
                .order_by(Payment.due_date.asc()).first()
            
            # Favorite properties count
            favorites_count = Favorite.query.filter_by(tenant_id=tenant.id).count()
            
            dashboard_data = {
                "active_leases": active_leases_count,
                "total_applications": total_applications,
                "pending_applications": pending_applications,
                "overdue_payments": overdue_payments,
                "favorites_count": favorites_count,
                "next_payment": {
                    "amount": float(next_payment.amount) if next_payment else 0,
                    "due_date": next_payment.due_date.isoformat() if next_payment else None,
                    "description": next_payment.description if next_payment else None
                } if next_payment else None
            }
            
            return jsonify(dashboard_data), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching dashboard data: {str(e)}"}), 500
    
    @staticmethod
    def _get_next_payment_due(lease_id):
        """Get the next payment due for a lease"""
        try:
            next_payment = Payment.query.filter_by(
                lease_id=lease_id,
                status=PaymentStatus.PENDING
            ).filter(Payment.due_date >= date.today())\
                .order_by(Payment.due_date.asc()).first()
            
            if next_payment:
                return {
                    "amount": float(next_payment.amount),
                    "due_date": next_payment.due_date.isoformat(),
                    "description": next_payment.description
                }
            return None
            
        except Exception:
            return None
    
    @staticmethod
    def _calculate_lease_duration(lease):
        """Calculate lease duration in months"""
        try:
            if lease.start_date and lease.end_date:
                delta = lease.end_date - lease.start_date
                return round(delta.days / 30.44)  # Average days per month
            return 0
        except Exception:
            return 0