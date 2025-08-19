#!/usr/bin/env python3
"""
Create dummy property data for testing the property display
Uses images from client/public/properties folder
"""

import sys
import os
import sqlite3
from datetime import datetime, date
import json

# Add the server directory to path to import models
sys.path.append(os.path.dirname(__file__))

def get_db_connection():
    """Get SQLite database connection"""
    db_path = os.path.join(os.path.dirname(__file__), 'real_estate.db')
    return sqlite3.connect(db_path)

def create_sample_manager():
    """Create a sample manager if not exists"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if manager exists
    cursor.execute("SELECT cognitoId FROM Manager WHERE email = ?", ("manager@test.com",))
    if cursor.fetchone():
        print("Sample manager already exists")
        conn.close()
        return "user_manager123"
    
    # Create manager
    manager_data = (
        "user_manager123",  # cognitoId
        "Property Manager",  # name
        "manager@test.com",  # email
        "+1-555-0100"       # phoneNumber
    )
    
    cursor.execute("""
        INSERT INTO Manager (cognitoId, name, email, phoneNumber)
        VALUES (?, ?, ?, ?)
    """, manager_data)
    
    conn.commit()
    conn.close()
    print("+ Sample manager created")
    return "user_manager123"

def create_sample_locations():
    """Create sample locations for properties"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    locations = [
        ("123 Sunset Boulevard", "Los Angeles", "California", "90028", "USA", "34.0969,-118.3267", 34.0969, -118.3267),
        ("456 Ocean Drive", "Miami Beach", "Florida", "33139", "USA", "25.7753,-80.1348", 25.7753, -80.1348),
        ("789 Broadway Street", "New York", "New York", "10012", "USA", "40.7282,-73.9942", 40.7282, -73.9942),
        ("321 Golden Gate Ave", "San Francisco", "California", "94102", "USA", "37.7849,-122.4094", 37.7849, -122.4094),
        ("654 Peachtree Street", "Atlanta", "Georgia", "30309", "USA", "33.7850,-84.3733", 33.7850, -84.3733),
        ("987 Lake Shore Drive", "Chicago", "Illinois", "60611", "USA", "41.8969,-87.6180", 41.8969, -87.6180),
        ("147 Paradise Island", "Key West", "Florida", "33040", "USA", "24.5557,-81.7826", 24.5557, -81.7826),
        ("258 Mountain View Road", "Boulder", "Colorado", "80302", "USA", "40.0150,-105.2705", 40.0150, -105.2705),
        ("369 Riverfront Plaza", "Portland", "Oregon", "97209", "USA", "45.5152,-122.6784", 45.5152, -122.6784),
        ("741 Desert Oasis Lane", "Scottsdale", "Arizona", "85251", "USA", "33.4734,-111.8755", 33.4734, -111.8755)
    ]
    
    location_ids = []
    now = datetime.now().isoformat()
    
    for location in locations:
        cursor.execute("""
            INSERT INTO Location (address, city, state, postalCode, country, coordinates, latitude, longitude, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, location + (now, now))
        location_ids.append(cursor.lastrowid)
    
    conn.commit()
    conn.close()
    print(f"+ Created {len(locations)} sample locations")
    return location_ids

def create_dummy_properties(manager_cognito_id, location_ids):
    """Create dummy properties using available images"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Available property images from client/public/properties
    property_images = [
        "1725626430.8717325.jpg",
        "1730107820.2749767.jpg", 
        "1730122666.1572583.jpg",
        "1730125213.8060741.jpg",
        "1731668278.269769.jpg",
        "1736167822.648065.jpg"
    ]
    
    # Property data templates
    properties = [
        {
            "name": "Luxury Sunset Villa",
            "description": "A stunning 3-bedroom villa with panoramic sunset views, modern amenities, and a beautiful pool. Perfect for those seeking luxury and comfort in a prime location.",
            "pricePerMonth": 2500.00,
            "securityDeposit": 2500.00,
            "applicationFee": 100.00,
            "beds": 3,
            "baths": 2.5,
            "squareFeet": 2200,
            "propertyType": "Villa",
            "isPetsAllowed": True,
            "isParkingIncluded": True,
            "amenities": "Pool, Garden, High-speed WiFi, Air Conditioning, Modern Kitchen, Balcony",
            "highlights": "Sunset Views, Private Pool, Garden",
            "averageRating": 4.8,
            "numberOfReviews": 47
        },
        {
            "name": "Modern Ocean View Apartment",
            "description": "Contemporary 2-bedroom apartment with breathtaking ocean views. Features floor-to-ceiling windows, modern appliances, and access to building amenities.",
            "pricePerMonth": 1800.00,
            "securityDeposit": 1800.00,
            "applicationFee": 75.00,
            "beds": 2,
            "baths": 2.0,
            "squareFeet": 1400,
            "propertyType": "Apartment",
            "isPetsAllowed": False,
            "isParkingIncluded": True,
            "amenities": "Ocean View, Gym, Concierge, High-speed WiFi, Air Conditioning, Balcony",
            "highlights": "Ocean Views, Modern Design, Building Amenities",
            "averageRating": 4.6,
            "numberOfReviews": 23
        },
        {
            "name": "Downtown Loft Studio",
            "description": "Stylish loft-style studio in the heart of downtown. High ceilings, exposed brick, and walking distance to restaurants, shops, and entertainment.",
            "pricePerMonth": 1200.00,
            "securityDeposit": 1200.00,
            "applicationFee": 50.00,
            "beds": 1,
            "baths": 1.0,
            "squareFeet": 800,
            "propertyType": "Apartment",
            "isPetsAllowed": True,
            "isParkingIncluded": False,
            "amenities": "High Ceilings, Exposed Brick, High-speed WiFi, Air Conditioning, Walk-in Closet",
            "highlights": "Downtown Location, Loft Style, Walking Distance to Everything",
            "averageRating": 4.4,
            "numberOfReviews": 31
        },
        {
            "name": "Family Suburban House",
            "description": "Spacious 4-bedroom family home in quiet suburban neighborhood. Large yard, garage, and excellent schools nearby. Perfect for families.",
            "pricePerMonth": 2200.00,
            "securityDeposit": 2200.00,
            "applicationFee": 90.00,
            "beds": 4,
            "baths": 3.0,
            "squareFeet": 2800,
            "propertyType": "House",
            "isPetsAllowed": True,
            "isParkingIncluded": True,
            "amenities": "Large Yard, Garage, High-speed WiFi, Air Conditioning, Fireplace, Deck",
            "highlights": "Family Friendly, Large Yard, Great Schools",
            "averageRating": 4.9,
            "numberOfReviews": 18
        },
        {
            "name": "Cozy Mountain Cabin",
            "description": "Charming 2-bedroom cabin nestled in the mountains. Featuring a stone fireplace, wooden beams, and stunning mountain views. Perfect getaway retreat.",
            "pricePerMonth": 1600.00,
            "securityDeposit": 1600.00,
            "applicationFee": 80.00,
            "beds": 2,
            "baths": 1.5,
            "squareFeet": 1100,
            "propertyType": "House",
            "isPetsAllowed": True,
            "isParkingIncluded": True,
            "amenities": "Fireplace, Mountain Views, Wooden Deck, High-speed WiFi, Heating System",
            "highlights": "Mountain Views, Fireplace, Peaceful Setting",
            "averageRating": 4.7,
            "numberOfReviews": 25
        },
        {
            "name": "Urban Penthouse Suite",
            "description": "Exclusive penthouse with city skyline views, rooftop terrace, and premium finishes throughout. The ultimate in luxury urban living.",
            "pricePerMonth": 3500.00,
            "securityDeposit": 3500.00,
            "applicationFee": 150.00,
            "beds": 3,
            "baths": 3.5,
            "squareFeet": 2500,
            "propertyType": "Apartment",
            "isPetsAllowed": False,
            "isParkingIncluded": True,
            "amenities": "Rooftop Terrace, City Views, Premium Finishes, High-speed WiFi, Air Conditioning, Elevator Access",
            "highlights": "Penthouse Level, City Views, Rooftop Terrace",
            "averageRating": 4.9,
            "numberOfReviews": 12
        }
    ]
    
    created_properties = []
    
    for i, property_data in enumerate(properties):
        # Use corresponding image (cycle through available images)
        image_url = f"/properties/{property_images[i % len(property_images)]}"
        photo_urls = json.dumps([image_url])  # Store as JSON array
        
        # Use corresponding location
        location_id = location_ids[i % len(location_ids)]
        
        # Convert amenities to JSON format
        amenities_json = json.dumps(property_data["amenities"].split(", "))
        highlights_json = json.dumps(property_data["highlights"].split(", "))
        
        # Insert property
        cursor.execute("""
            INSERT INTO Property (
                name, description, pricePerMonth, securityDeposit, applicationFee,
                photoUrls, amenities, highlights, isPetsAllowed, isParkingIncluded,
                beds, baths, squareFeet, propertyType, postedDate,
                averageRating, numberOfReviews, locationId, managerCognitoId
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            property_data["name"],
            property_data["description"],
            property_data["pricePerMonth"],
            property_data["securityDeposit"],
            property_data["applicationFee"],
            photo_urls,
            amenities_json,
            highlights_json,
            property_data["isPetsAllowed"],
            property_data["isParkingIncluded"],
            property_data["beds"],
            property_data["baths"],
            property_data["squareFeet"],
            property_data["propertyType"],
            datetime.now().isoformat(),
            property_data["averageRating"],
            property_data["numberOfReviews"],
            location_id,
            manager_cognito_id
        ))
        
        property_id = cursor.lastrowid
        created_properties.append({
            "id": property_id,
            "name": property_data["name"],
            "image": image_url
        })
    
    conn.commit()
    conn.close()
    
    print(f"+ Created {len(created_properties)} dummy properties:")
    for prop in created_properties:
        print(f"  - {prop['name']} (ID: {prop['id']}) - Image: {prop['image']}")
    
    return created_properties

def main():
    """Main function to create dummy data"""
    print("Creating Dummy Property Data")
    print("=" * 50)
    
    try:
        # Step 1: Create sample manager
        print("1. Creating sample manager...")
        manager_id = create_sample_manager()
        
        # Step 2: Create sample locations
        print("2. Creating sample locations...")
        location_ids = create_sample_locations()
        
        # Step 3: Create dummy properties
        print("3. Creating dummy properties with images...")
        properties = create_dummy_properties(manager_id, location_ids)
        
        print("\n" + "=" * 50)
        print("SUCCESS! Dummy property data created successfully!")
        print(f"Manager ID: {manager_id}")
        print(f"Properties created: {len(properties)}")
        print("\nYou can now:")
        print("1. Start your server: python app_clean.py")
        print("2. Login as manager@test.com (password: password123)")
        print("3. Visit the manager dashboard to see your beautiful property cards!")
        print("4. Each property has real images from /public/properties/")
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()