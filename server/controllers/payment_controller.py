from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import and_, or_, func
from datetime import datetime, date, timedelta
from models.database import db
from models.payment import Payment, PaymentStatus
from models.lease import Lease, LeaseStatus
from models.property import Property
from models import Tenant
from models.user import User


class PaymentController:
    
    @staticmethod
    @jwt_required()
    def get_payments():
        """Get payments for the current user (tenant sees their payments, manager sees all their property payments)"""
        try:
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            
            if not current_user:
                return jsonify({"message": "User not found"}), 404
            
            # Get query parameters
            status = request.args.get('status')
            payment_type = request.args.get('payment_type')
            page = request.args.get('page', 1, type=int)
            per_page = min(request.args.get('per_page', 20, type=int), 100)
            
            if current_user.is_tenant():
                # Get tenant's payments
                tenant = Tenant.query.filter_by(user_id=current_user_id).first()
                if not tenant:
                    return jsonify({"message": "Tenant profile not found"}), 404
                
                query = Payment.query.join(Lease)\
                    .filter(Lease.tenant_id == tenant.id)
            
            elif current_user.is_manager():
                # Get payments for manager's properties
                query = Payment.query.join(Lease)\
                    .join(Property)\
                    .filter(Property.manager_id == current_user_id)
            
            else:
                return jsonify({"message": "Invalid user role"}), 403
            
            # Apply filters
            if status:
                try:
                    status_enum = PaymentStatus(status)
                    query = query.filter(Payment.status == status_enum)
                except ValueError:
                    return jsonify({"message": f"Invalid status: {status}"}), 400
            
            if payment_type:
                try:
                    type_enum = PaymentType(payment_type)
                    query = query.filter(Payment.payment_type == type_enum)
                except ValueError:
                    return jsonify({"message": f"Invalid payment type: {payment_type}"}), 400
            
            # Order by due date (most recent first)
            query = query.order_by(Payment.due_date.desc())
            
            # Paginate
            payments = query.paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
            
            return jsonify({
                'payments': [payment.to_dict() for payment in payments.items],
                'total': payments.total,
                'pages': payments.pages,
                'current_page': page,
                'per_page': per_page,
                'has_next': payments.has_next,
                'has_prev': payments.has_prev
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching payments: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_payment_by_id(payment_id):
        """Get a specific payment by ID"""
        try:
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            
            payment = Payment.query.get(payment_id)
            if not payment:
                return jsonify({"message": "Payment not found"}), 404
            
            # Check access permissions
            lease = Lease.query.get(payment.lease_id)
            has_access = False
            
            if current_user.is_tenant():
                tenant = Tenant.query.filter_by(user_id=current_user_id).first()
                has_access = tenant and lease.tenant_id == tenant.id
            elif current_user.is_manager():
                property = Property.query.get(lease.property_id)
                has_access = property and property.manager_id == current_user_id
            
            if not has_access:
                return jsonify({"message": "Access denied"}), 403
            
            return jsonify(payment.to_dict()), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching payment: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def create_payment():
        """Create a manual payment record (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['lease_id', 'amount', 'payment_type', 'due_date']
            for field in required_fields:
                if field not in data:
                    return jsonify({"message": f"Missing required field: {field}"}), 400
            
            # Verify lease and manager ownership
            lease = Lease.query.join(Property)\
                .filter(
                    Lease.id == data['lease_id'],
                    Property.manager_id == current_user_id
                ).first()
            
            if not lease:
                return jsonify({"message": "Lease not found or access denied"}), 404
            
            # Validate payment type
            try:
                payment_type = PaymentType(data['payment_type'])
            except ValueError:
                return jsonify({"message": f"Invalid payment type: {data['payment_type']}"}), 400
            
            # Create payment
            payment = Payment(
                lease_id=data['lease_id'],
                amount=data['amount'],
                payment_type=payment_type,
                status=data.get('status', PaymentStatus.PENDING),
                due_date=datetime.strptime(data['due_date'], '%Y-%m-%d').date(),
                description=data.get('description'),
                late_fee=data.get('late_fee', 0)
            )
            
            db.session.add(payment)
            db.session.commit()
            
            return jsonify({
                "message": "Payment created successfully",
                "payment": payment.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error creating payment: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def update_payment_status(payment_id):
        """Update payment status and details"""
        try:
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            data = request.get_json()
            
            # Get payment
            payment = Payment.query.get(payment_id)
            if not payment:
                return jsonify({"message": "Payment not found"}), 404
            
            # Check access permissions
            lease = Lease.query.get(payment.lease_id)
            has_access = False
            
            if current_user.is_tenant():
                tenant = Tenant.query.filter_by(user_id=current_user_id).first()
                has_access = tenant and lease.tenant_id == tenant.id
                # Tenants can only mark payments as completed (when they pay)
                allowed_statuses = [PaymentStatus.COMPLETED]
            elif current_user.is_manager():
                property = Property.query.get(lease.property_id)
                has_access = property and property.manager_id == current_user_id
                # Managers can update to any status
                allowed_statuses = list(PaymentStatus)
            
            if not has_access:
                return jsonify({"message": "Access denied"}), 403
            
            # Update payment status
            if 'status' in data:
                try:
                    new_status = PaymentStatus(data['status'])
                    if new_status not in allowed_statuses:
                        return jsonify({"message": "You are not allowed to set this status"}), 403
                    payment.status = new_status
                except ValueError:
                    return jsonify({"message": f"Invalid status: {data['status']}"}), 400
            
            # Update payment date when marked as completed
            if payment.status == PaymentStatus.COMPLETED and not payment.payment_date:
                payment.payment_date = date.today()
            
            # Update other fields (manager only)
            if current_user.is_manager():
                if 'payment_method' in data:
                    payment.payment_method = data['payment_method']
                if 'transaction_id' in data:
                    payment.transaction_id = data['transaction_id']
                if 'late_fee' in data:
                    payment.late_fee = data['late_fee']
                if 'description' in data:
                    payment.description = data['description']
            
            payment.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                "message": "Payment updated successfully",
                "payment": payment.to_dict()
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error updating payment: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_overdue_payments():
        """Get overdue payments (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get overdue payments for manager's properties
            today = date.today()
            overdue_payments = Payment.query.join(Lease)\
                .join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Payment.due_date < today,
                    Payment.status == PaymentStatus.PENDING
                )\
                .order_by(Payment.due_date.asc()).all()
            
            return jsonify([payment.to_dict() for payment in overdue_payments]), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching overdue payments: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def add_late_fee(payment_id):
        """Add late fee to a payment (Manager only)"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            if 'late_fee' not in data:
                return jsonify({"message": "late_fee is required"}), 400
            
            # Get payment and verify manager ownership
            payment = Payment.query.join(Lease)\
                .join(Property)\
                .filter(
                    Payment.id == payment_id,
                    Property.manager_id == current_user_id
                ).first()
            
            if not payment:
                return jsonify({"message": "Payment not found or access denied"}), 404
            
            # Add late fee
            payment.late_fee = float(data['late_fee'])
            payment.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            return jsonify({
                "message": "Late fee added successfully",
                "payment": payment.to_dict()
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error adding late fee: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_payment_summary():
        """Get payment summary/analytics for current user"""
        try:
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            
            if current_user.is_tenant():
                tenant = Tenant.query.filter_by(user_id=current_user_id).first()
                if not tenant:
                    return jsonify({"message": "Tenant profile not found"}), 404
                
                # Tenant payment summary
                base_query = Payment.query.join(Lease)\
                    .filter(Lease.tenant_id == tenant.id)
                
                total_paid = db.session.query(func.sum(Payment.amount))\
                    .join(Lease)\
                    .filter(
                        Lease.tenant_id == tenant.id,
                        Payment.status == PaymentStatus.COMPLETED
                    ).scalar() or 0
                
                total_pending = db.session.query(func.sum(Payment.amount))\
                    .join(Lease)\
                    .filter(
                        Lease.tenant_id == tenant.id,
                        Payment.status == PaymentStatus.PENDING
                    ).scalar() or 0
                
                overdue_amount = db.session.query(func.sum(Payment.amount))\
                    .join(Lease)\
                    .filter(
                        Lease.tenant_id == tenant.id,
                        Payment.status == PaymentStatus.PENDING,
                        Payment.due_date < date.today()
                    ).scalar() or 0
                
            elif current_user.is_manager():
                # Manager payment summary
                total_paid = db.session.query(func.sum(Payment.amount))\
                    .join(Lease)\
                    .join(Property)\
                    .filter(
                        Property.manager_id == current_user_id,
                        Payment.status == PaymentStatus.COMPLETED
                    ).scalar() or 0
                
                total_pending = db.session.query(func.sum(Payment.amount))\
                    .join(Lease)\
                    .join(Property)\
                    .filter(
                        Property.manager_id == current_user_id,
                        Payment.status == PaymentStatus.PENDING
                    ).scalar() or 0
                
                overdue_amount = db.session.query(func.sum(Payment.amount))\
                    .join(Lease)\
                    .join(Property)\
                    .filter(
                        Property.manager_id == current_user_id,
                        Payment.status == PaymentStatus.PENDING,
                        Payment.due_date < date.today()
                    ).scalar() or 0
            
            else:
                return jsonify({"message": "Invalid user role"}), 403
            
            return jsonify({
                "total_paid": float(total_paid),
                "total_pending": float(total_pending),
                "overdue_amount": float(overdue_amount),
                "total_revenue": float(total_paid) if current_user.is_manager() else None
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching payment summary: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def process_automatic_late_fees():
        """Process automatic late fees for overdue payments (Manager only - could be run as a cron job)"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get overdue payments that don't have late fees yet
            today = date.today()
            grace_period = 5  # 5 days grace period
            
            overdue_payments = Payment.query.join(Lease)\
                .join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Payment.due_date < (today - timedelta(days=grace_period)),
                    Payment.status == PaymentStatus.PENDING,
                    Payment.late_fee == 0
                ).all()
            
            late_fee_amount = 50.00  # $50 late fee
            updated_count = 0
            
            for payment in overdue_payments:
                payment.late_fee = late_fee_amount
                payment.updated_at = datetime.utcnow()
                updated_count += 1
            
            db.session.commit()
            
            return jsonify({
                "message": f"Late fees processed for {updated_count} payments",
                "updated_payments": updated_count
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error processing late fees: {str(e)}"}), 500