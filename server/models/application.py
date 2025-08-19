from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Date
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import db


class ApplicationStatus(enum.Enum):
    PENDING = "Pending"  # Match Prisma enum values (capitalized)
    APPROVED = "Approved"
    DENIED = "Denied"  # Prisma uses "Denied" not "Rejected"


class Application(db.Model):
    __tablename__ = 'Application'  # Match Prisma table name (capitalized)
    
    id = Column(Integer, primary_key=True)
    tenant_cognito_id = Column('tenantCognitoId', String, nullable=False)  # Temporarily removed ForeignKey
    property_id = Column('propertyId', Integer, ForeignKey('Property.id'), nullable=False)
    lease_id = Column('leaseId', Integer, ForeignKey('Lease.id'), nullable=True)  # Prisma schema has this
    
    application_date = Column('applicationDate', DateTime, nullable=False, default=datetime.utcnow)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.PENDING, nullable=False)
    
    # Basic application fields from Prisma
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone_number = Column('phoneNumber', String, nullable=False)
    message = Column(String)  # Optional message field
    
    # Relationships - temporarily disabled back_populates for testing
    # tenant = relationship("Tenant", back_populates="applications")
    property = relationship("Property", back_populates="applications")
    lease = relationship("Lease", back_populates="application", uselist=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'tenant_cognito_id': self.tenant_cognito_id,
            'property_id': self.property_id,
            'lease_id': self.lease_id,
            'application_date': self.application_date.isoformat(),
            'status': self.status.value,
            'name': self.name,
            'email': self.email,
            'phone_number': self.phone_number,
            'message': self.message,
            'property': self.property.to_dict() if self.property else None,
            'lease': self.lease.to_dict() if self.lease else None
        }