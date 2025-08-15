from flask_bcrypt import generate_password_hash, check_password_hash
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import db


class UserRole(enum.Enum):
    TENANT = "tenant"
    MANAGER = "manager"


class User(db.Model):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=True)  # Nullable for Google users
    role = Column(Enum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    email_verified = Column(Boolean, default=False, nullable=False)
    google_id = Column(String(255), unique=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    profile = relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    tenant_details = relationship("TenantDetail", back_populates="user", uselist=False, cascade="all, delete-orphan")
    manager_details = relationship("ManagerDetail", back_populates="user", uselist=False, cascade="all, delete-orphan")
    
    def set_password(self, password):
        """Hash and set the user's password."""
        self.password_hash = generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Check if the provided password matches the user's password."""
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)
    
    def is_tenant(self):
        """Check if the user is a tenant."""
        return self.role == UserRole.TENANT
    
    def is_manager(self):
        """Check if the user is a manager."""
        return self.role == UserRole.MANAGER
    
    def to_dict(self):
        """Convert user instance to dictionary."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role.value,
            'is_active': self.is_active,
            'email_verified': self.email_verified,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<User {self.username}>'