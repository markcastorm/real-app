from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Enum, Date, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import db


class PaymentStatus(enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentType(enum.Enum):
    RENT = "rent"
    SECURITY_DEPOSIT = "security_deposit"
    LATE_FEE = "late_fee"
    MAINTENANCE = "maintenance"
    UTILITY = "utility"
    OTHER = "other"


class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = Column(Integer, primary_key=True)
    lease_id = Column(Integer, ForeignKey('leases.id'), nullable=False)
    
    amount = Column(Numeric(10, 2), nullable=False)
    payment_type = Column(Enum(PaymentType), nullable=False)
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    
    due_date = Column(Date, nullable=False)
    payment_date = Column(Date)
    payment_method = Column(String(100))
    transaction_id = Column(String(255))
    
    description = Column(Text)
    late_fee = Column(Numeric(10, 2), default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    lease = relationship("Lease", back_populates="payments")
    
    def to_dict(self):
        return {
            'id': self.id,
            'lease_id': self.lease_id,
            'amount': float(self.amount),
            'payment_type': self.payment_type.value,
            'status': self.status.value,
            'due_date': self.due_date.isoformat(),
            'payment_date': self.payment_date.isoformat() if self.payment_date else None,
            'payment_method': self.payment_method,
            'transaction_id': self.transaction_id,
            'description': self.description,
            'late_fee': float(self.late_fee) if self.late_fee else 0,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }