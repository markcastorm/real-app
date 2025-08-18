from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from .database import db


class Manager(db.Model):
    __tablename__ = 'Manager'  # Match Prisma table name (capitalized)
    
    id = Column(Integer, primary_key=True)
    cognito_id = Column('cognitoId', String, nullable=False, unique=True)  # Match Prisma schema
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone_number = Column('phoneNumber', String, nullable=False)  # Match Prisma camelCase
    
    # Relationships
    # Note: Properties reference manager via cognitoId, not id
    
    def to_dict(self):
        return {
            'id': self.id,
            'cognito_id': self.cognito_id,
            'name': self.name,
            'email': self.email,
            'phone_number': self.phone_number,
            'phone': self.phone_number,  # Alias for compatibility
        }