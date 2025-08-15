from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.orm import relationship
from sqlalchemy import Numeric, Text, ARRAY, String, Float, DateTime, Boolean, ForeignKey
from datetime import datetime
from enum import Enum

db = SQLAlchemy()

# Enums
class UserRole(Enum):
    TENANT = "tenant"
    MANAGER = "manager"

class PropertyType(Enum):
    ROOMS = "Rooms"
    TINYHOUSE = "Tinyhouse"
    APARTMENT = "Apartment"
    VILLA = "Villa"
    TOWNHOUSE = "Townhouse"
    COTTAGE = "Cottage"

class ApplicationStatus(Enum):
    PENDING = "Pending"
    DENIED = "Denied"
    APPROVED = "Approved"

class PaymentStatus(Enum):
    PENDING = "Pending"
    PAID = "Paid"
    PARTIALLY_PAID = "PartiallyPaid"
    OVERDUE = "Overdue"

class Amenity(Enum):
    WASHER_DRYER = "WasherDryer"
    AIR_CONDITIONING = "AirConditioning"
    DISHWASHER = "Dishwasher"
    HIGH_SPEED_INTERNET = "HighSpeedInternet"
    HARDWOOD_FLOORS = "HardwoodFloors"
    WALK_IN_CLOSETS = "WalkInClosets"
    MICROWAVE = "Microwave"
    REFRIGERATOR = "Refrigerator"
    POOL = "Pool"
    GYM = "Gym"
    PARKING = "Parking"
    PETS_ALLOWED = "PetsAllowed"
    WIFI = "WiFi"

class Highlight(Enum):
    HIGH_SPEED_INTERNET_ACCESS = "HighSpeedInternetAccess"
    WASHER_DRYER = "WasherDryer"
    AIR_CONDITIONING = "AirConditioning"
    HEATING = "Heating"
    SMOKE_FREE = "SmokeFree"
    CABLE_READY = "CableReady"
    SATELLITE_TV = "SatelliteTV"
    DOUBLE_VANITIES = "DoubleVanities"
    TUB_SHOWER = "TubShower"
    INTERCOM = "Intercom"
    SPRINKLER_SYSTEM = "SprinklerSystem"
    RECENTLY_RENOVATED = "RecentlyRenovated"
    CLOSE_TO_TRANSIT = "CloseToTransit"
    GREAT_VIEW = "GreatView"
    QUIET_NEIGHBORHOOD = "QuietNeighborhood"

# Association tables for many-to-many relationships
tenant_favorites = db.Table('tenant_favorites',
    db.Column('tenant_id', db.Integer, db.ForeignKey('tenants.id'), primary_key=True),
    db.Column('property_id', db.Integer, db.ForeignKey('properties.id'), primary_key=True)
)

tenant_properties = db.Table('tenant_properties',
    db.Column('tenant_id', db.Integer, db.ForeignKey('tenants.id'), primary_key=True),
    db.Column('property_id', db.Integer, db.ForeignKey('properties.id'), primary_key=True)
)

# Main Models
class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(250), nullable=True)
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

class Location(db.Model):
    __tablename__ = 'locations'

    id = db.Column(db.Integer, primary_key=True)
    address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    country = db.Column(db.String(50), nullable=False)
    postal_code = db.Column(db.String(20), nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    properties = db.relationship('Property', backref='location', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'country': self.country,
            'postal_code': self.postal_code,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'created_at': self.created_at.isoformat()
        }

class Manager(db.Model):
    __tablename__ = 'managers'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    managed_properties = db.relationship('Property', backref='manager', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email,
            'phone_number': self.phone_number,
            'created_at': self.created_at.isoformat()
        }

class Tenant(db.Model):
    __tablename__ = 'tenants'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    favorites = db.relationship('Property', secondary=tenant_favorites, lazy='subquery',
                               backref=db.backref('favorited_by', lazy=True))
    properties = db.relationship('Property', secondary=tenant_properties, lazy='subquery',
                                backref=db.backref('tenants', lazy=True))
    applications = db.relationship('Application', backref='tenant', lazy=True)
    leases = db.relationship('Lease', backref='tenant', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email,
            'phone_number': self.phone_number,
            'created_at': self.created_at.isoformat(),
            'favorites': [{'id': fav.id, 'name': fav.name} for fav in self.favorites]
        }

class Property(db.Model):
    __tablename__ = 'properties'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price_per_month = db.Column(db.Float, nullable=False)
    security_deposit = db.Column(db.Float, nullable=False)
    application_fee = db.Column(db.Float, nullable=False)
    photo_urls = db.Column(ARRAY(String), nullable=True)
    amenities = db.Column(ARRAY(String), nullable=True)  # Store as strings
    highlights = db.Column(ARRAY(String), nullable=True)  # Store as strings
    is_pets_allowed = db.Column(db.Boolean, default=False)
    is_parking_included = db.Column(db.Boolean, default=False)
    beds = db.Column(db.Integer, nullable=False)
    baths = db.Column(db.Float, nullable=False)
    square_feet = db.Column(db.Integer, nullable=False)
    property_type = db.Column(db.Enum(PropertyType), nullable=False)
    posted_date = db.Column(db.DateTime, default=datetime.utcnow)
    average_rating = db.Column(db.Float, default=0.0)
    number_of_reviews = db.Column(db.Integer, default=0)
    
    # Foreign Keys
    location_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable=False)
    manager_id = db.Column(db.Integer, db.ForeignKey('managers.id'), nullable=False)

    # Relationships
    applications = db.relationship('Application', backref='property', lazy=True)
    leases = db.relationship('Lease', backref='property', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'pricePerMonth': self.price_per_month,
            'securityDeposit': self.security_deposit,
            'applicationFee': self.application_fee,
            'photoUrls': self.photo_urls or [],
            'amenities': self.amenities or [],
            'highlights': self.highlights or [],
            'isPetsAllowed': self.is_pets_allowed,
            'isParkingIncluded': self.is_parking_included,
            'beds': self.beds,
            'baths': self.baths,
            'squareFeet': self.square_feet,
            'propertyType': self.property_type.value,
            'postedDate': self.posted_date.isoformat(),
            'averageRating': self.average_rating,
            'numberOfReviews': self.number_of_reviews,
            'location': self.location.to_dict() if self.location else None,
            'manager': self.manager.to_dict() if self.manager else None
        }

class Application(db.Model):
    __tablename__ = 'applications'

    id = db.Column(db.Integer, primary_key=True)
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum(ApplicationStatus), default=ApplicationStatus.PENDING)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)
    message = db.Column(db.Text, nullable=True)
    
    # Foreign Keys
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    tenant_id = db.Column(db.Integer, db.ForeignKey('tenants.id'), nullable=False)
    lease_id = db.Column(db.Integer, db.ForeignKey('leases.id'), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'applicationDate': self.application_date.isoformat(),
            'status': self.status.value,
            'name': self.name,
            'email': self.email,
            'phoneNumber': self.phone_number,
            'message': self.message,
            'propertyId': self.property_id,
            'tenantId': self.tenant_id,
            'leaseId': self.lease_id
        }

class Lease(db.Model):
    __tablename__ = 'leases'

    id = db.Column(db.Integer, primary_key=True)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    rent = db.Column(db.Float, nullable=False)
    deposit = db.Column(db.Float, nullable=False)
    
    # Foreign Keys
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    tenant_id = db.Column(db.Integer, db.ForeignKey('tenants.id'), nullable=False)

    # Relationships
    application = db.relationship('Application', backref='lease', uselist=False)
    payments = db.relationship('Payment', backref='lease', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'startDate': self.start_date.isoformat(),
            'endDate': self.end_date.isoformat(),
            'rent': self.rent,
            'deposit': self.deposit,
            'propertyId': self.property_id,
            'tenantId': self.tenant_id
        }

class Payment(db.Model):
    __tablename__ = 'payments'

    id = db.Column(db.Integer, primary_key=True)
    amount_due = db.Column(db.Float, nullable=False)
    amount_paid = db.Column(db.Float, nullable=False)
    due_date = db.Column(db.DateTime, nullable=False)
    payment_date = db.Column(db.DateTime, nullable=True)
    payment_status = db.Column(db.Enum(PaymentStatus), default=PaymentStatus.PENDING)
    
    # Foreign Keys
    lease_id = db.Column(db.Integer, db.ForeignKey('leases.id'), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'amountDue': self.amount_due,
            'amountPaid': self.amount_paid,
            'dueDate': self.due_date.isoformat(),
            'paymentDate': self.payment_date.isoformat() if self.payment_date else None,
            'paymentStatus': self.payment_status.value,
            'leaseId': self.lease_id
        }

# Detail models for extended user information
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

class ManagerDetail(db.Model):
    __tablename__ = 'manager_details'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    company_name = db.Column(db.String(100), nullable=True)
    license_number = db.Column(db.String(50), nullable=True)
    years_experience = db.Column(db.Integer, nullable=True)
    specializations = db.Column(db.Text, nullable=True)
    service_areas = db.Column(db.Text, nullable=True)
    hourly_rate = db.Column(Numeric(8, 2), nullable=True)
    is_verified = db.Column(db.Boolean, default=False)
    verification_documents = db.Column(db.Text, nullable=True)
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