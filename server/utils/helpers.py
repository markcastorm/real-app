import re
import uuid
import os
from datetime import datetime


def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_phone(phone):
    """Validate phone number format"""
    # Remove all non-digit characters
    cleaned = re.sub(r'\D', '', phone)
    # Check if it's a valid US phone number (10 digits)
    return len(cleaned) == 10


def generate_unique_filename(original_filename):
    """Generate a unique filename to prevent conflicts"""
    if not original_filename:
        return None
    
    # Get file extension
    file_ext = os.path.splitext(original_filename)[1]
    
    # Generate unique filename
    unique_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    return f"{timestamp}_{unique_id}{file_ext}"


def format_currency(amount):
    """Format amount as currency"""
    if amount is None:
        return None
    return f"${amount:,.2f}"


def parse_amenities(amenities_string):
    """Parse amenities from string or list"""
    if isinstance(amenities_string, list):
        return amenities_string
    
    if isinstance(amenities_string, str):
        # Try to parse as JSON first
        try:
            import json
            return json.loads(amenities_string)
        except (json.JSONDecodeError, ValueError):
            # Fall back to comma-separated values
            return [item.strip() for item in amenities_string.split(',') if item.strip()]
    
    return []


def sanitize_search_query(query):
    """Sanitize search query to prevent SQL injection"""
    if not query:
        return ""
    
    # Remove special characters that could be used for SQL injection
    sanitized = re.sub(r'[^\w\s-]', '', query)
    
    # Limit length
    return sanitized[:100].strip()


def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in miles"""
    if not all([lat1, lon1, lat2, lon2]):
        return None
    
    import math
    
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Radius of earth in miles
    r = 3956
    
    return c * r