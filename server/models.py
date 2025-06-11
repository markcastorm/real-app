from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.orm import relationship
from sqlalchemy import Numeric
from datetime import datetime
from enum import Enum

db = SQLAlchemy()

class UserRole(Enum):
    TENANT = "tenant"
    MANAGER = "manager"

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(250), nullable=True)  # Nullable for Google OAuth users
    role = db.Column(db.Enum(UserRole), nullable=False, default=UserRole.TENANT)
    is_active = db.Column(db.Boolean, default=True)
    email_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # OAuth fields
    google_id = db.Column(db.String(100), unique=True, nullable=True)
    
    # Relationships
    profile = db.relationship('Profile', backref='user', uselist=False, cascade='all, delete-orphan')
    tenant_details = db.relationship('TenantDetail', backref='user', uselist=False, cascade='all, delete-orphan')
    manager_details = db.relationship('ManagerDetail', backref='user', uselist=False, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    def is_tenant(self):
        return self.role == UserRole.TENANT

    def is_manager(self):
        return self.role == UserRole.MANAGER

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role.value,
            'is_active': self.is_active,
            'email_verified': self.email_verified,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<User {self.email} ({self.role.value})>'

class Profile(db.Model):
    __tablename__ = 'profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    image = db.Column(db.String(255), nullable=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    bio = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def to_dict(self):
        return {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone_number': self.phone_number,
            'location': self.location,
            'image': self.image,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'bio': self.bio,
            'full_name': self.get_full_name()
        }

    def __repr__(self):
        return f'<Profile {self.first_name} {self.last_name}>'

class TenantDetail(db.Model):
    __tablename__ = 'tenant_details'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    lease_start_date = db.Column(db.Date, nullable=True)
    lease_end_date = db.Column(db.Date, nullable=True)
    monthly_rent = db.Column(Numeric(10, 2), nullable=True)
    security_deposit = db.Column(Numeric(10, 2), nullable=True)
    property_address = db.Column(db.String(255), nullable=True)
    unit_number = db.Column(db.String(20), nullable=True)
    emergency_contact_name = db.Column(db.String(100), nullable=True)
    emergency_contact_phone = db.Column(db.String(15), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'lease_start_date': self.lease_start_date.isoformat() if self.lease_start_date else None,
            'lease_end_date': self.lease_end_date.isoformat() if self.lease_end_date else None,
            'monthly_rent': float(self.monthly_rent) if self.monthly_rent else None,
            'security_deposit': float(self.security_deposit) if self.security_deposit else None,
            'property_address': self.property_address,
            'unit_number': self.unit_number,
            'emergency_contact_name': self.emergency_contact_name,
            'emergency_contact_phone': self.emergency_contact_phone
        }

    def __repr__(self):
        return f'<TenantDetail for User {self.user_id}>'

class ManagerDetail(db.Model):
    __tablename__ = 'manager_details'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    company_name = db.Column(db.String(100), nullable=True)
    license_number = db.Column(db.String(50), nullable=True)
    years_experience = db.Column(db.Integer, nullable=True)
    specializations = db.Column(db.Text, nullable=True)  # JSON string for multiple specializations
    service_areas = db.Column(db.Text, nullable=True)    # JSON string for multiple areas
    hourly_rate = db.Column(Numeric(8, 2), nullable=True)
    is_verified = db.Column(db.Boolean, default=False)
    verification_documents = db.Column(db.Text, nullable=True)  # JSON string for document URLs
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'company_name': self.company_name,
            'license_number': self.license_number,
            'years_experience': self.years_experience,
            'specializations': self.specializations,
            'service_areas': self.service_areas,
            'hourly_rate': float(self.hourly_rate) if self.hourly_rate else None,
            'is_verified': self.is_verified,
            'verification_documents': self.verification_documents
        }

    def __repr__(self):
        return f'<ManagerDetail for User {self.user_id}>'