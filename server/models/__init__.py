from .database import db

# Import base models first
from .user import User, UserRole
from .profile import Profile, TenantDetail, ManagerDetail
from .property import Property, Location, PropertyType, AvailabilityStatus

# Import clean Tenant without relationships
from .tenant import Tenant
from .manager import Manager

# Import models that reference Tenant
from .application import Application, ApplicationStatus
from .lease import Lease, LeaseStatus
from .payment import Payment, PaymentStatus
from .favorite import Favorite

__all__ = [
    'db',
    'User', 'UserRole',
    'Profile', 'TenantDetail', 'ManagerDetail', 
    'Property', 'Location', 'PropertyType', 'AvailabilityStatus',
    'Application', 'ApplicationStatus',
    'Tenant', 'Manager',
    'Lease', 'LeaseStatus',
    'Payment', 'PaymentStatus', 
    'Favorite'
]