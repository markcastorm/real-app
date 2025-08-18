from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Date, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import db


class LeaseStatus(enum.Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    TERMINATED = "terminated"
    PENDING = "pending"


class Lease(db.Model):
    __tablename__ = 'Lease'  # Match Prisma table name (capitalized)
    
    id = Column(Integer, primary_key=True)
    tenant_cognito_id = Column('tenantCognitoId', String, nullable=False)  # Temporarily removed ForeignKey
    property_id = Column('propertyId', Integer, ForeignKey('Property.id'), nullable=False)
    
    start_date = Column('startDate', DateTime, nullable=False)  # Prisma uses DateTime, not Date
    end_date = Column('endDate', DateTime, nullable=False)
    rent = Column(Numeric, nullable=False)  # Prisma field name is "rent"
    deposit = Column(Numeric, nullable=False)  # Prisma field name is "deposit"
    
    # Note: Prisma schema doesn't have status, terms, etc.
    # These are our business logic extensions
    
    # Relationships - temporarily disabled back_populates for testing
    # tenant = relationship("Tenant", back_populates="leases")
    # property = relationship("Property", back_populates="leases")  # Temporarily disabled
    payments = relationship("Payment", back_populates="lease")
    application = relationship("Application", back_populates="lease")
    
    def to_dict(self):
        return {
            'id': self.id,
            'tenant_cognito_id': self.tenant_cognito_id,
            'property_id': self.property_id,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'rent': float(self.rent),
            'monthly_rent': float(self.rent),  # Alias for compatibility
            'deposit': float(self.deposit),
            'security_deposit': float(self.deposit),  # Alias for compatibility
            'property': self.property.to_dict() if self.property else None
        }