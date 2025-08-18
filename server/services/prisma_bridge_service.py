"""
Bridge service to connect Flask authentication with Prisma database schema
Handles conversion between user_id (Flask) and cognito_id (Prisma)
"""

from models import db, User, Manager, Tenant


class PrismaBridgeService:
    
    @staticmethod
    def get_or_create_manager(user_id):
        """
        Get or create a Manager record from Flask User
        Uses user.email as cognito_id for compatibility
        """
        user = User.query.get(user_id)
        if not user or user.role.value != 'MANAGER':
            return None
        
        # Use email as cognito_id for bridge compatibility
        cognito_id = f"flask_{user.id}_{user.email}"
        
        # Check if Manager already exists
        manager = Manager.query.filter_by(cognito_id=cognito_id).first()
        if manager:
            return manager
        
        # Create new Manager record
        manager = Manager(
            cognito_id=cognito_id,
            name=user.username,
            email=user.email,
            phone_number="000-000-0000"  # Default phone number
        )
        
        db.session.add(manager)
        db.session.commit()
        return manager
    
    @staticmethod
    def get_or_create_tenant(user_id):
        """
        Get or create a Tenant record from Flask User
        Uses user.email as cognito_id for compatibility
        """
        user = User.query.get(user_id)
        if not user or user.role.value != 'TENANT':
            return None
        
        # Use email as cognito_id for bridge compatibility
        cognito_id = f"flask_{user.id}_{user.email}"
        
        # Check if Tenant already exists
        tenant = Tenant.query.filter_by(cognito_id=cognito_id).first()
        if tenant:
            return tenant
        
        # Create new Tenant record
        tenant = Tenant(
            cognito_id=cognito_id,
            name=user.username,
            email=user.email,
            phone_number="000-000-0000"  # Default phone number
        )
        
        db.session.add(tenant)
        db.session.commit()
        return tenant
    
    @staticmethod
    def get_manager_cognito_id(user_id):
        """Get manager cognito_id from Flask user_id"""
        manager = PrismaBridgeService.get_or_create_manager(user_id)
        return manager.cognito_id if manager else None
    
    @staticmethod
    def get_tenant_cognito_id(user_id):
        """Get tenant cognito_id from Flask user_id"""
        tenant = PrismaBridgeService.get_or_create_tenant(user_id)
        return tenant.cognito_id if tenant else None
    
    @staticmethod
    def get_user_id_from_cognito_id(cognito_id):
        """Extract Flask user_id from cognito_id"""
        if cognito_id.startswith('flask_'):
            parts = cognito_id.split('_')
            if len(parts) >= 3:
                return int(parts[1])
        return None