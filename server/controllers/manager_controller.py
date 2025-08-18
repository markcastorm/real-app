from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import and_, or_, func, extract
from datetime import datetime, date, timedelta
from models.database import db
from models.profile import ManagerDetail
from models.user import User
from models.property import Property
from models.lease import Lease, LeaseStatus
from models.payment import Payment, PaymentStatus
from models.application import Application, ApplicationStatus
from models import Tenant


class ManagerController:
    
    @staticmethod
    @jwt_required()
    def get_manager_profile():
        """Get current manager's profile"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get or create manager profile
            manager = ManagerDetail.query.filter_by(user_id=current_user_id).first()
            if not manager:
                # Create basic manager profile if doesn't exist
                user = User.query.get(current_user_id)
                manager = ManagerDetail(
                    user_id=current_user_id,
                    company_name="",
                    license_number="",
                    years_experience=0,
                    specializations=""
                )
                db.session.add(manager)
                db.session.commit()
            
            return jsonify(manager.to_dict()), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching manager profile: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def update_manager_profile():
        """Update manager profile"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Get or create manager profile
            manager = ManagerDetail.query.filter_by(user_id=current_user_id).first()
            if not manager:
                user = User.query.get(current_user_id)
                manager = ManagerDetail(user_id=current_user_id)
                db.session.add(manager)
            
            # Update allowed fields
            updatable_fields = [
                'company_name', 'license_number', 'years_experience',
                'specializations', 'service_areas', 'hourly_rate', 
                'is_verified', 'verification_documents'
            ]
            
            for field in updatable_fields:
                if field in data:
                    setattr(manager, field, data[field])
            
            manager.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                "message": "Profile updated successfully",
                "profile": manager.to_dict()
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error updating profile: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_manager_dashboard():
        """Get comprehensive manager dashboard analytics"""
        try:
            current_user_id = get_jwt_identity()
            
            # Property statistics
            total_properties = Property.query.filter_by(manager_id=current_user_id).count()
            available_properties = Property.query.filter_by(
                manager_id=current_user_id,
                availability_status=AvailabilityStatus.AVAILABLE
            ).count()
            rented_properties = Property.query.filter_by(
                manager_id=current_user_id,
                availability_status=AvailabilityStatus.RENTED
            ).count()
            
            # Lease statistics
            active_leases = Lease.query.join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Lease.status == LeaseStatus.ACTIVE
                ).count()
            
            # Application statistics
            total_applications = Application.query.join(Property)\
                .filter(Property.manager_id == current_user_id).count()
            
            pending_applications = Application.query.join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Application.status == ApplicationStatus.PENDING
                ).count()
            
            # Revenue analytics
            total_revenue = db.session.query(func.sum(Payment.amount))\
                .join(Lease)\
                .join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Payment.status == PaymentStatus.COMPLETED
                ).scalar() or 0
            
            pending_revenue = db.session.query(func.sum(Payment.amount))\
                .join(Lease)\
                .join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Payment.status == PaymentStatus.PENDING
                ).scalar() or 0
            
            overdue_revenue = db.session.query(func.sum(Payment.amount))\
                .join(Lease)\
                .join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Payment.status == PaymentStatus.PENDING,
                    Payment.due_date < date.today()
                ).scalar() or 0
            
            # Calculate occupancy rate
            occupancy_rate = (rented_properties / total_properties * 100) if total_properties > 0 else 0
            
            # Monthly revenue (last 12 months)
            monthly_revenue = ManagerController._get_monthly_revenue(current_user_id)
            
            dashboard_data = {
                "properties": {
                    "total": total_properties,
                    "available": available_properties,
                    "rented": rented_properties,
                    "occupancy_rate": round(occupancy_rate, 2)
                },
                "leases": {
                    "active": active_leases
                },
                "applications": {
                    "total": total_applications,
                    "pending": pending_applications
                },
                "revenue": {
                    "total": float(total_revenue),
                    "pending": float(pending_revenue),
                    "overdue": float(overdue_revenue),
                    "monthly_breakdown": monthly_revenue
                }
            }
            
            return jsonify(dashboard_data), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching dashboard data: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_revenue_analytics():
        """Get detailed revenue analytics"""
        try:
            current_user_id = get_jwt_identity()
            
            # Get query parameters
            period = request.args.get('period', 'year')  # month, quarter, year
            year = request.args.get('year', date.today().year, type=int)
            
            if period == 'month':
                revenue_data = ManagerController._get_daily_revenue(current_user_id, year)
            elif period == 'quarter':
                revenue_data = ManagerController._get_quarterly_revenue(current_user_id, year)
            else:  # year
                revenue_data = ManagerController._get_monthly_revenue(current_user_id, year)
            
            # Property performance
            property_performance = ManagerController._get_property_performance(current_user_id)
            
            # Payment type breakdown
            payment_breakdown = ManagerController._get_payment_type_breakdown(current_user_id)
            
            return jsonify({
                "period": period,
                "year": year,
                "revenue_timeline": revenue_data,
                "property_performance": property_performance,
                "payment_breakdown": payment_breakdown
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching revenue analytics: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_tenant_analytics():
        """Get tenant-related analytics"""
        try:
            current_user_id = get_jwt_identity()
            
            # Total unique tenants
            total_tenants = db.session.query(func.count(func.distinct(Lease.tenant_id)))\
                .join(Property)\
                .filter(Property.manager_id == current_user_id).scalar() or 0
            
            # Current tenants (active leases)
            current_tenants = db.session.query(func.count(func.distinct(Lease.tenant_id)))\
                .join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Lease.status == LeaseStatus.ACTIVE
                ).scalar() or 0
            
            # Tenant retention rate (simplified)
            repeat_tenants = db.session.query(Lease.tenant_id)\
                .join(Property)\
                .filter(Property.manager_id == current_user_id)\
                .group_by(Lease.tenant_id)\
                .having(func.count(Lease.id) > 1).count()
            
            retention_rate = (repeat_tenants / total_tenants * 100) if total_tenants > 0 else 0
            
            # Average lease duration
            avg_lease_duration = db.session.query(
                func.avg(func.extract('epoch', Lease.end_date - Lease.start_date) / 86400)
            ).join(Property)\
                .filter(Property.manager_id == current_user_id).scalar() or 0
            
            # Payment reliability
            on_time_payments = Payment.query.join(Lease)\
                .join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Payment.status == PaymentStatus.COMPLETED,
                    Payment.payment_date <= Payment.due_date
                ).count()
            
            total_completed_payments = Payment.query.join(Lease)\
                .join(Property)\
                .filter(
                    Property.manager_id == current_user_id,
                    Payment.status == PaymentStatus.COMPLETED
                ).count()
            
            payment_reliability = (on_time_payments / total_completed_payments * 100) if total_completed_payments > 0 else 0
            
            return jsonify({
                "total_tenants": total_tenants,
                "current_tenants": current_tenants,
                "retention_rate": round(retention_rate, 2),
                "average_lease_duration_days": round(avg_lease_duration, 0),
                "payment_reliability": round(payment_reliability, 2)
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching tenant analytics: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_maintenance_requests():
        """Get maintenance requests (placeholder for future feature)"""
        try:
            # This would integrate with a maintenance request system
            # For now, return empty structure
            return jsonify({
                "total_requests": 0,
                "pending_requests": 0,
                "completed_requests": 0,
                "urgent_requests": 0,
                "requests": []
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching maintenance requests: {str(e)}"}), 500
    
    @staticmethod
    def _get_monthly_revenue(manager_id, year=None):
        """Get monthly revenue breakdown"""
        try:
            if year is None:
                year = date.today().year
            
            monthly_data = []
            for month in range(1, 13):
                monthly_revenue = db.session.query(func.sum(Payment.amount))\
                    .join(Lease)\
                    .join(Property)\
                    .filter(
                        Property.manager_id == manager_id,
                        Payment.status == PaymentStatus.COMPLETED,
                        extract('year', Payment.payment_date) == year,
                        extract('month', Payment.payment_date) == month
                    ).scalar() or 0
                
                monthly_data.append({
                    "month": month,
                    "revenue": float(monthly_revenue)
                })
            
            return monthly_data
            
        except Exception:
            return []
    
    @staticmethod
    def _get_property_performance(manager_id):
        """Get individual property performance"""
        try:
            properties = Property.query.filter_by(manager_id=manager_id).all()
            performance_data = []
            
            for property in properties:
                # Calculate revenue for this property
                property_revenue = db.session.query(func.sum(Payment.amount))\
                    .join(Lease)\
                    .filter(
                        Lease.property_id == property.id,
                        Payment.status == PaymentStatus.COMPLETED
                    ).scalar() or 0
                
                # Calculate occupancy (simplified)
                active_lease = Lease.query.filter_by(
                    property_id=property.id,
                    status=LeaseStatus.ACTIVE
                ).first()
                
                performance_data.append({
                    "property_id": property.id,
                    "property_title": property.title,
                    "revenue": float(property_revenue),
                    "occupancy_status": "occupied" if active_lease else "vacant",
                    "monthly_rent": float(property.rent_amount)
                })
            
            return performance_data
            
        except Exception:
            return []
    
    @staticmethod
    def _get_payment_type_breakdown(manager_id):
        """Get breakdown by payment type"""
        try:
            payment_types = db.session.query(
                Payment.payment_type,
                func.sum(Payment.amount).label('total_amount'),
                func.count(Payment.id).label('count')
            ).join(Lease)\
                .join(Property)\
                .filter(
                    Property.manager_id == manager_id,
                    Payment.status == PaymentStatus.COMPLETED
                )\
                .group_by(Payment.payment_type).all()
            
            breakdown = []
            for payment_type, total_amount, count in payment_types:
                breakdown.append({
                    "type": payment_type.value,
                    "total_amount": float(total_amount),
                    "count": count
                })
            
            return breakdown
            
        except Exception:
            return []