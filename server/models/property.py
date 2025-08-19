from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean, DateTime, ForeignKey, Enum, Date
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import db


class PropertyType(enum.Enum):
    APARTMENT = "apartment"
    HOUSE = "house"
    VILLA = "villa"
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
    __tablename__ = 'Location'  # Match Prisma table name (capitalized)
    
    id = Column(Integer, primary_key=True)
    address = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(50), nullable=False)
    postal_code = Column('postalCode', String(20), nullable=False)  # Match actual DB column name
    country = Column(String(100), default='United States', nullable=False)
    # neighborhood = Column(String(100))  # Not in original schema
    coordinates = Column('coordinates', String)  # PostGIS geography field
    latitude = Column(Numeric(10, 8))  # Computed from coordinates if needed
    longitude = Column(Numeric(11, 8))  # Computed from coordinates if needed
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
            'postal_code': self.postal_code,
            'zip_code': self.postal_code,  # Alias for backward compatibility
            'country': self.country,
            'coordinates': self.coordinates,
            'latitude': float(self.latitude) if self.latitude else None,
            'longitude': float(self.longitude) if self.longitude else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class Property(db.Model):
    __tablename__ = 'Property'  # Match Prisma table name (capitalized)
    
    id = Column(Integer, primary_key=True)
    manager_cognito_id = Column('managerCognitoId', String, nullable=False)  # Match Prisma schema
    manager_id = Column(Integer, ForeignKey('Manager.id'), nullable=True)  # New field for direct reference
    location_id = Column('locationId', Integer, ForeignKey('Location.id'), nullable=False)
    
    name = Column(String, nullable=False)  # Match Prisma schema
    description = Column(String, nullable=False)  # Match Prisma schema 
    property_type = Column('propertyType', String, nullable=False)
    beds = Column(Integer, nullable=False)
    baths = Column(Numeric, nullable=False)  # DOUBLE PRECISION in Prisma
    square_feet = Column('squareFeet', Integer, nullable=False)
    price_per_month = Column('pricePerMonth', Numeric, nullable=False)  # Match Prisma camelCase
    security_deposit = Column('securityDeposit', Numeric, nullable=False)
    application_fee = Column('applicationFee', Numeric, nullable=False)
    
    # Features from Prisma schema
    is_parking_included = Column('isParkingIncluded', Boolean, default=False)
    is_pets_allowed = Column('isPetsAllowed', Boolean, default=False)
    
    # Arrays in Prisma schema
    photo_urls = Column('photoUrls', String)  # TEXT[] in Prisma becomes String in SQLAlchemy  
    amenities = Column(String)  # Amenity[] in Prisma
    highlights = Column(String)  # Highlight[] in Prisma
    
    # Metadata fields from Prisma
    posted_date = Column('postedDate', DateTime, default=datetime.utcnow)
    average_rating = Column('averageRating', Numeric, default=0.0)
    number_of_reviews = Column('numberOfReviews', Integer, default=0)
    
    # Relationships  
    location = relationship("Location", back_populates="properties")
    # Note: manager relationship will need to be handled differently with cognito_id
    applications = relationship("Application", back_populates="property")
    favorites = relationship("Favorite", back_populates="property")
    # leases = relationship("Lease", back_populates="property")  # Temporarily disabled
    
    def to_dict(self):
        return {
            'id': self.id,
            'manager_cognito_id': self.manager_cognito_id,
            'location_id': self.location_id,
            'name': self.name,
            'title': self.name,  # Alias for API compatibility
            'description': self.description,
            'property_type': self.property_type,
            'beds': self.beds,
            'bedrooms': self.beds,  # Alias for API compatibility
            'baths': float(self.baths) if self.baths else None,
            'bathrooms': float(self.baths) if self.baths else None,  # Alias for API compatibility
            'square_feet': self.square_feet,
            'price_per_month': float(self.price_per_month) if self.price_per_month else None,
            'rent_amount': float(self.price_per_month) if self.price_per_month else None,  # Alias for API compatibility
            'security_deposit': float(self.security_deposit) if self.security_deposit else None,
            'application_fee': float(self.application_fee) if self.application_fee else None,
            'is_parking_included': self.is_parking_included,
            'parking_available': self.is_parking_included,  # Alias for API compatibility
            'is_pets_allowed': self.is_pets_allowed,
            'pets_allowed': self.is_pets_allowed,  # Alias for compatibility
            'amenities': self.amenities,
            'photo_urls': self.photo_urls,
            'highlights': self.highlights,
            'posted_date': self.posted_date.isoformat() if self.posted_date else None,
            'average_rating': float(self.average_rating) if self.average_rating else 0.0,
            'number_of_reviews': self.number_of_reviews or 0,
            'location': self.location.to_dict() if self.location else None
        }