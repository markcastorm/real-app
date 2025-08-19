from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Date, Numeric, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import db


class Profile(db.Model):
    __tablename__ = 'profiles'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    first_name = Column(String(50))
    last_name = Column(String(50))
    phone_number = Column(String(20))  # Match DB field name
    location = Column(String(100))  # Missing field in model
    image = Column(String(255))  # Match DB field name 
    date_of_birth = Column(Date)
    bio = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="profile")
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone_number': self.phone_number,
            'phone': self.phone_number,  # Alias for compatibility
            'location': self.location,
            'image': self.image,
            'profile_picture_url': self.image,  # Alias for compatibility
            'bio': self.bio,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class TenantDetail(db.Model):
    __tablename__ = 'tenant_details'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    lease_start_date = Column(Date)
    lease_end_date = Column(Date)
    monthly_rent = Column(Numeric(10, 2))
    security_deposit = Column(Numeric(10, 2))
    property_address = Column(String(255))
    unit_number = Column(String(20))
    emergency_contact_name = Column(String(100))
    emergency_contact_phone = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="tenant_details")
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'lease_start_date': self.lease_start_date.isoformat() if self.lease_start_date else None,
            'lease_end_date': self.lease_end_date.isoformat() if self.lease_end_date else None,
            'monthly_rent': float(self.monthly_rent) if self.monthly_rent else None,
            'security_deposit': float(self.security_deposit) if self.security_deposit else None,
            'property_address': self.property_address,
            'unit_number': self.unit_number,
            'emergency_contact_name': self.emergency_contact_name,
            'emergency_contact_phone': self.emergency_contact_phone,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class ManagerDetail(db.Model):
    __tablename__ = 'manager_details'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    company_name = Column(String(200))
    license_number = Column(String(100))
    years_experience = Column(Integer)  # Match DB field name
    specializations = Column(Text)  # Match DB field name
    service_areas = Column(Text)
    hourly_rate = Column(Numeric(8, 2))
    is_verified = Column(Boolean, default=False)
    verification_documents = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="manager_details")
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'company_name': self.company_name,
            'license_number': self.license_number,
            'years_experience': self.years_experience,
            'specializations': self.specializations,
            'service_areas': self.service_areas,
            'hourly_rate': float(self.hourly_rate) if self.hourly_rate else None,
            'is_verified': self.is_verified,
            'verification_documents': self.verification_documents,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }