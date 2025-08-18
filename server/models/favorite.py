from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import db


class Favorite(db.Model):
    __tablename__ = 'favorites'  # Keep lowercase for now (compatibility)
    
    id = Column(Integer, primary_key=True)
    tenant_cognito_id = Column('tenant_cognito_id', String, nullable=False)  # Temporarily removed ForeignKey
    property_id = Column(Integer, ForeignKey('Property.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships - temporarily disabled back_populates for testing
    # tenant = relationship("Tenant", back_populates="favorites")
    property = relationship("Property", back_populates="favorites")
    
    def to_dict(self):
        return {
            'id': self.id,
            'tenant_cognito_id': self.tenant_cognito_id,
            'property_id': self.property_id,
            'created_at': self.created_at.isoformat(),
            'property': self.property.to_dict() if self.property else None
        }