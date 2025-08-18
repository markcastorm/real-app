from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Enum, Date, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import db


class PaymentStatus(enum.Enum):
    PENDING = "Pending"  # Match Prisma enum values (capitalized)
    PAID = "Paid"  # Prisma uses "Paid" not "Completed"
    PARTIALLY_PAID = "PartiallyPaid"
    OVERDUE = "Overdue"


class Payment(db.Model):
    __tablename__ = 'Payment'  # Match Prisma table name (capitalized)
    
    id = Column(Integer, primary_key=True)
    lease_id = Column('leaseId', Integer, ForeignKey('Lease.id'), nullable=False)
    
    # Prisma schema fields
    amount_due = Column('amountDue', Numeric, nullable=False)
    amount_paid = Column('amountPaid', Numeric, nullable=False)
    due_date = Column('dueDate', DateTime, nullable=False)  # Prisma uses DateTime
    payment_date = Column('paymentDate', DateTime, nullable=False)
    payment_status = Column('paymentStatus', Enum(PaymentStatus), nullable=False)
    
    # Relationships
    lease = relationship("Lease", back_populates="payments")
    
    def to_dict(self):
        return {
            'id': self.id,
            'lease_id': self.lease_id,
            'amount_due': float(self.amount_due),
            'amount_paid': float(self.amount_paid),
            'amount': float(self.amount_due),  # Alias for compatibility
            'due_date': self.due_date.isoformat(),
            'payment_date': self.payment_date.isoformat(),
            'payment_status': self.payment_status.value,
            'status': self.payment_status.value,  # Alias for compatibility
        }