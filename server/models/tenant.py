from sqlalchemy import Column, Integer, String
from .database import db


class Tenant(db.Model):
    __tablename__ = 'Tenant'  # Match Prisma table name (capitalized)
    
    id = Column(Integer, primary_key=True)
    cognito_id = Column('cognitoId', String, nullable=False, unique=True)  # Match Prisma schema
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone_number = Column('phoneNumber', String, nullable=False)  # Match Prisma camelCase
    
    # NO RELATIONSHIPS - clean version
    
    def to_dict(self):
        return {
            'id': self.id,
            'cognito_id': self.cognito_id,
            'name': self.name,
            'email': self.email,
            'phone_number': self.phone_number,
            'phone': self.phone_number,  # Alias for compatibility
        }