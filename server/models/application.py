from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Date
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import db


class ApplicationStatus(enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


class Application(db.Model):
    __tablename__ = 'applications'
    
    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id'), nullable=False)
    property_id = Column(Integer, ForeignKey('properties.id'), nullable=False)
    
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.PENDING, nullable=False)
    message = Column(Text)
    move_in_date = Column(Date)
    
    # Application details
    employment_info = Column(Text)
    income_verification = Column(Text)
    references = Column(Text)
    additional_notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="applications")
    property = relationship("Property", back_populates="applications")
    
    def to_dict(self):
        return {
            'id': self.id,
            'tenant_id': self.tenant_id,
            'property_id': self.property_id,
            'status': self.status.value,
            'message': self.message,
            'move_in_date': self.move_in_date.isoformat() if self.move_in_date else None,
            'employment_info': self.employment_info,
            'income_verification': self.income_verification,
            'references': self.references,
            'additional_notes': self.additional_notes,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'tenant': self.tenant.to_dict() if self.tenant else None,
            'property': self.property.to_dict() if self.property else None
        }