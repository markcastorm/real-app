from sqlalchemy import Column, Integer, Numeric, DateTime, ForeignKey, Date, Text, Enum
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
    __tablename__ = 'leases'
    
    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id'), nullable=False)
    property_id = Column(Integer, ForeignKey('properties.id'), nullable=False)
    
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    monthly_rent = Column(Numeric(10, 2), nullable=False)
    security_deposit = Column(Numeric(10, 2))
    status = Column(Enum(LeaseStatus), default=LeaseStatus.PENDING, nullable=False)
    
    terms_and_conditions = Column(Text)
    special_provisions = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="leases")
    property = relationship("Property", back_populates="leases")
    payments = relationship("Payment", back_populates="lease")
    
    def to_dict(self):
        return {
            'id': self.id,
            'tenant_id': self.tenant_id,
            'property_id': self.property_id,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'monthly_rent': float(self.monthly_rent),
            'security_deposit': float(self.security_deposit) if self.security_deposit else None,
            'status': self.status.value,
            'terms_and_conditions': self.terms_and_conditions,
            'special_provisions': self.special_provisions,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }