"""
Script to create sample property data for testing
"""
from app_clean import create_app
from models.database import db
from models.property import Property, Location
from models.manager import Manager
from models.user import User
from datetime import datetime
import json

def create_sample_data():
    app = create_app()
    
    with app.app_context():
        # Create some sample locations
        locations_data = [
            {
                "address": "123 Main St",
                "city": "New York",
                "state": "NY",
                "zip_code": "10001",
                "latitude": 40.7589,
                "longitude": -73.9851
            },
            {
                "address": "456 Oak Ave",
                "city": "Los Angeles", 
                "state": "CA",
                "zip_code": "90210",
                "latitude": 34.0522,
                "longitude": -118.2437
            },
            {
                "address": "789 Pine St",
                "city": "Chicago",
                "state": "IL", 
                "zip_code": "60601",
                "latitude": 41.8781,
                "longitude": -87.6298
            }
        ]
        
        locations = []
        for loc_data in locations_data:
            location = Location(**loc_data)
            db.session.add(location)
            locations.append(location)
        
        db.session.flush()  # Get IDs
        
        # Create sample manager user if none exists
        manager_user = User.query.filter_by(role='manager').first()
        if not manager_user:
            manager_user = User(
                username="sample_manager",
                email="manager@example.com",
                role="manager",
                is_active=True,
                email_verified=True
            )
            manager_user.set_password("password123")
            db.session.add(manager_user)
            db.session.flush()
        
        # Create sample manager
        manager = Manager.query.filter_by(user_id=manager_user.id).first()
        if not manager:
            manager = Manager(
                user_id=manager_user.id,
                name="Sample Manager",
                email="manager@example.com",
                phone_number="555-0123"
            )
            db.session.add(manager)
            db.session.flush()
        
        # Create sample properties
        properties_data = [
            {
                "title": "Modern Downtown Apartment",
                "description": "Beautiful modern apartment in the heart of downtown with stunning city views.",
                "property_type": "apartment",
                "bedrooms": 2,
                "bathrooms": 2.0,
                "square_feet": 1200,
                "rent_amount": 2500.00,
                "security_deposit": 2500.00,
                "furnished": True,
                "parking_available": True,
                "pets_allowed": False,
                "amenities": json.dumps(["gym", "pool", "concierge"]),
                "images": json.dumps(["/placeholder.jpg"])
            },
            {
                "title": "Spacious Family House",
                "description": "Perfect family home with large backyard and quiet neighborhood.",
                "property_type": "house",
                "bedrooms": 4,
                "bathrooms": 3.0,
                "square_feet": 2400,
                "rent_amount": 3200.00,
                "security_deposit": 3200.00,
                "furnished": False,
                "parking_available": True,
                "pets_allowed": True,
                "amenities": json.dumps(["garage", "garden", "fireplace"]),
                "images": json.dumps(["/placeholder.jpg"])
            },
            {
                "title": "Luxury Condo with Views",
                "description": "High-end condominium with panoramic views and premium amenities.",
                "property_type": "condo",
                "bedrooms": 3,
                "bathrooms": 2.5,
                "square_feet": 1800,
                "rent_amount": 4000.00,
                "security_deposit": 4000.00,
                "furnished": True,
                "parking_available": True,
                "pets_allowed": False,
                "amenities": json.dumps(["rooftop", "spa", "valet"]),
                "images": json.dumps(["/placeholder.jpg"])
            }
        ]
        
        for i, prop_data in enumerate(properties_data):
            # Check if property already exists
            existing = Property.query.filter_by(title=prop_data["title"]).first()
            if not existing:
                property = Property(
                    manager_id=manager.id,
                    location_id=locations[i].id,
                    **prop_data
                )
                db.session.add(property)
        
        db.session.commit()
        print("✅ Sample data created successfully!")
        print(f"- Created {len(locations)} locations")
        print(f"- Created 1 sample manager")
        print(f"- Created {len(properties_data)} properties")

if __name__ == "__main__":
    create_sample_data()