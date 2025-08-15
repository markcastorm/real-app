from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import db


class Profile(db.Model):
    __tablename__ = 'profiles'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    first_name = Column(String(50))
    last_name = Column(String(50))
    phone = Column(String(20))
    bio = Column(Text)
    profile_picture_url = Column(String(255))
    date_of_birth = Column(Date)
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
            'phone': self.phone,
            'bio': self.bio,
            'profile_picture_url': self.profile_picture_url,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class TenantDetail(db.Model):
    __tablename__ = 'tenant_details'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    current_income = Column(String(50))
    employment_status = Column(String(100))
    credit_score = Column(Integer)
    emergency_contact_name = Column(String(100))
    emergency_contact_phone = Column(String(20))
    pet_ownership = Column(String(200))
    rental_history = Column(Text)
    preferred_move_in_date = Column(Date)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="tenant_details")
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'current_income': self.current_income,
            'employment_status': self.employment_status,
            'credit_score': self.credit_score,
            'emergency_contact_name': self.emergency_contact_name,
            'emergency_contact_phone': self.emergency_contact_phone,
            'pet_ownership': self.pet_ownership,
            'rental_history': self.rental_history,
            'preferred_move_in_date': self.preferred_move_in_date.isoformat() if self.preferred_move_in_date else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class ManagerDetail(db.Model):
    __tablename__ = 'manager_details'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    company_name = Column(String(200))
    license_number = Column(String(100))
    business_address = Column(Text)
    years_of_experience = Column(Integer)
    specialization = Column(String(200))
    website_url = Column(String(255))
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
            'business_address': self.business_address,
            'years_of_experience': self.years_of_experience,
            'specialization': self.specialization,
            'website_url': self.website_url,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }