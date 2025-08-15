from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean, DateTime, ForeignKey, Enum, Date
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import db


class PropertyType(enum.Enum):
    APARTMENT = "apartment"
    HOUSE = "house"
    CONDO = "condo"
    TOWNHOUSE = "townhouse"
    STUDIO = "studio"
    LOFT = "loft"
    DUPLEX = "duplex"


class AvailabilityStatus(enum.Enum):
    AVAILABLE = "available"
    RENTED = "rented"
    MAINTENANCE = "maintenance"
    PENDING = "pending"


class Location(db.Model):
    __tablename__ = 'locations'
    
    id = Column(Integer, primary_key=True)
    address = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(50), nullable=False)
    zip_code = Column(String(20), nullable=False)
    country = Column(String(100), default='United States', nullable=False)
    neighborhood = Column(String(100))
    latitude = Column(Numeric(10, 8))
    longitude = Column(Numeric(11, 8))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    properties = relationship("Property", back_populates="location")
    
    def to_dict(self):
        return {
            'id': self.id,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'zip_code': self.zip_code,
            'country': self.country,
            'neighborhood': self.neighborhood,
            'latitude': float(self.latitude) if self.latitude else None,
            'longitude': float(self.longitude) if self.longitude else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class Property(db.Model):
    __tablename__ = 'properties'
    
    id = Column(Integer, primary_key=True)
    manager_id = Column(Integer, ForeignKey('managers.id'), nullable=False)
    location_id = Column(Integer, ForeignKey('locations.id'), nullable=False)
    
    title = Column(String(200), nullable=False)
    description = Column(Text)
    property_type = Column(Enum(PropertyType), nullable=False)
    bedrooms = Column(Integer, nullable=False)
    bathrooms = Column(Numeric(3, 1), nullable=False)
    square_feet = Column(Integer)
    rent_amount = Column(Numeric(10, 2), nullable=False)
    security_deposit = Column(Numeric(10, 2))
    
    # Features
    furnished = Column(Boolean, default=False)
    parking_available = Column(Boolean, default=False)
    pets_allowed = Column(Boolean, default=False)
    smoking_allowed = Column(Boolean, default=False)
    
    # Lease terms
    lease_term_months = Column(Integer, default=12)
    available_date = Column(Date)
    availability_status = Column(Enum(AvailabilityStatus), default=AvailabilityStatus.AVAILABLE)
    
    # Additional info
    amenities = Column(Text)  # JSON string of amenities
    images = Column(Text)     # JSON string of image URLs
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    location = relationship("Location", back_populates="properties")
    manager = relationship("Manager", back_populates="properties")
    applications = relationship("Application", back_populates="property")
    favorites = relationship("Favorite", back_populates="property")
    leases = relationship("Lease", back_populates="property")
    
    def to_dict(self):
        return {
            'id': self.id,
            'manager_id': self.manager_id,
            'location_id': self.location_id,
            'title': self.title,
            'description': self.description,
            'property_type': self.property_type.value,
            'bedrooms': self.bedrooms,
            'bathrooms': float(self.bathrooms),
            'square_feet': self.square_feet,
            'rent_amount': float(self.rent_amount),
            'security_deposit': float(self.security_deposit) if self.security_deposit else None,
            'furnished': self.furnished,
            'parking_available': self.parking_available,
            'pets_allowed': self.pets_allowed,
            'smoking_allowed': self.smoking_allowed,
            'lease_term_months': self.lease_term_months,
            'available_date': self.available_date.isoformat() if self.available_date else None,
            'availability_status': self.availability_status.value,
            'amenities': self.amenities,
            'images': self.images,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'location': self.location.to_dict() if self.location else None
        }