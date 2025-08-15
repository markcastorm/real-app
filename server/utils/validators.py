from .helpers import validate_email, validate_phone


def validate_user_data(data):
    """Validate user registration/update data"""
    errors = []
    
    # Required fields for registration
    if 'username' in data:
        username = data.get('username', '').strip()
        if not username:
            errors.append("Username is required")
        elif len(username) < 3:
            errors.append("Username must be at least 3 characters long")
        elif len(username) > 80:
            errors.append("Username must be less than 80 characters")
    
    if 'email' in data:
        email = data.get('email', '').strip()
        if not email:
            errors.append("Email is required")
        elif not validate_email(email):
            errors.append("Invalid email format")
    
    if 'password' in data:
        password = data.get('password', '')
        if not password:
            errors.append("Password is required")
        elif len(password) < 6:
            errors.append("Password must be at least 6 characters long")
    
    if 'role' in data:
        role = data.get('role')
        if role not in ['tenant', 'manager']:
            errors.append("Role must be either 'tenant' or 'manager'")
    
    # Optional fields validation
    if 'phone' in data and data['phone']:
        if not validate_phone(data['phone']):
            errors.append("Invalid phone number format")
    
    return errors


def validate_property_data(data):
    """Validate property creation/update data"""
    errors = []
    
    # Required fields
    required_fields = ['title', 'property_type', 'bedrooms', 'bathrooms', 'rent_amount']
    for field in required_fields:
        if not data.get(field):
            errors.append(f"{field.replace('_', ' ').title()} is required")
    
    # Validate property type
    valid_types = ['apartment', 'house', 'condo', 'townhouse', 'studio', 'loft', 'duplex']
    if data.get('property_type') and data['property_type'] not in valid_types:
        errors.append("Invalid property type")
    
    # Validate numeric fields
    try:
        bedrooms = int(data.get('bedrooms', 0))
        if bedrooms < 0 or bedrooms > 20:
            errors.append("Bedrooms must be between 0 and 20")
    except (ValueError, TypeError):
        errors.append("Bedrooms must be a valid number")
    
    try:
        bathrooms = float(data.get('bathrooms', 0))
        if bathrooms < 0 or bathrooms > 20:
            errors.append("Bathrooms must be between 0 and 20")
    except (ValueError, TypeError):
        errors.append("Bathrooms must be a valid number")
    
    try:
        rent_amount = float(data.get('rent_amount', 0))
        if rent_amount <= 0 or rent_amount > 50000:
            errors.append("Rent amount must be between $1 and $50,000")
    except (ValueError, TypeError):
        errors.append("Rent amount must be a valid number")
    
    # Validate optional numeric fields
    if data.get('square_feet'):
        try:
            sq_ft = int(data['square_feet'])
            if sq_ft < 0 or sq_ft > 20000:
                errors.append("Square feet must be between 0 and 20,000")
        except (ValueError, TypeError):
            errors.append("Square feet must be a valid number")
    
    if data.get('security_deposit'):
        try:
            deposit = float(data['security_deposit'])
            if deposit < 0:
                errors.append("Security deposit cannot be negative")
        except (ValueError, TypeError):
            errors.append("Security deposit must be a valid number")
    
    # Validate location data
    location_required = ['address', 'city', 'state', 'zip_code']
    for field in location_required:
        if not data.get(field):
            errors.append(f"{field.replace('_', ' ').title()} is required")
    
    return errors


def validate_application_data(data):
    """Validate rental application data"""
    errors = []
    
    # Required fields
    if not data.get('property_id'):
        errors.append("Property ID is required")
    
    if not data.get('tenant_id'):
        errors.append("Tenant ID is required")
    
    # Validate move-in date
    if data.get('move_in_date'):
        try:
            from datetime import datetime
            move_in_date = datetime.strptime(data['move_in_date'], '%Y-%m-%d')
            if move_in_date < datetime.now():
                errors.append("Move-in date cannot be in the past")
        except ValueError:
            errors.append("Invalid move-in date format (use YYYY-MM-DD)")
    
    return errors