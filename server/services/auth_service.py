from models import db, User, UserRole, Profile, TenantDetail, ManagerDetail, Tenant


class AuthService:
    
    @staticmethod
    def create_user(username, email, password, role):
        """Create a new user with the given details"""
        user_role = UserRole.TENANT if role == 'tenant' else UserRole.MANAGER
        new_user = User(username=username, email=email, role=user_role)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        # Create role-specific profile
        AuthService._create_user_profile(new_user.id, role, username, email)
        
        return new_user
    
    @staticmethod
    def create_google_user(email, google_id, name, role):
        """Create a new user via Google OAuth"""
        username = name.replace(' ', '_').lower() or email.split('@')[0]
        user_role = UserRole.TENANT if role == 'tenant' else UserRole.MANAGER
        
        new_user = User(
            username=username, 
            email=email, 
            role=user_role,
            google_id=google_id,
            email_verified=True
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # Create role-specific profile
        AuthService._create_user_profile(new_user.id, role, username, email)
        
        return new_user
    
    @staticmethod
    def _create_user_profile(user_id, role, username, email):
        """Create user profile and role-specific details"""
        # Create basic profile with required fields
        profile = Profile(
            user_id=user_id,
            first_name=username.split('_')[0] if '_' in username else username,
            last_name=username.split('_')[1] if '_' in username else "User",
            phone_number="000-000-0000",  # Default phone number
            location="Not specified"  # Default location
        )
        db.session.add(profile)
        
        # Create role-specific details
        if role == 'tenant':
            tenant_details = TenantDetail(user_id=user_id)
            tenant = Tenant(
                cognito_id=f"user_{user_id}",  # Use cognito_id field instead of user_id
                name=username,
                email=email,
                phone_number="000-000-0000"  # Default phone number
            )
            db.session.add(tenant_details)
            db.session.add(tenant)
        else:  # manager
            manager_details = ManagerDetail(user_id=user_id)
            db.session.add(manager_details)
        
        db.session.commit()
    
    @staticmethod
    def update_user_profile(user_id, profile_data):
        """Update user profile information"""
        profile = Profile.query.filter_by(user_id=user_id).first()
        if not profile:
            profile = Profile(user_id=user_id)
            db.session.add(profile)
        
        # Update profile fields
        for key, value in profile_data.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        
        db.session.commit()
        return profile
    
    @staticmethod
    def deactivate_user(user_id):
        """Deactivate a user account"""
        user = User.query.get(user_id)
        if user:
            user.is_active = False
            db.session.commit()
        return user
    
    @staticmethod
    def activate_user(user_id):
        """Activate a user account"""
        user = User.query.get(user_id)
        if user:
            user.is_active = True
            db.session.commit()
        return user