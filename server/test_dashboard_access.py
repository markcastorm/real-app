#!/usr/bin/env python3
"""
Test script to verify manager dashboard access and property display
"""

import requests
import json

BASE_URL = "http://localhost:5000"
MANAGER_EMAIL = "manager@test.com"
MANAGER_PASSWORD = "password123"

def test_manager_login():
    """Test manager login"""
    print("1. Testing manager login...")
    
    login_data = {
        "email": MANAGER_EMAIL,
        "password": MANAGER_PASSWORD
    }
    
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    if response.status_code == 200:
        data = response.json()
        token = data.get("access_token")
        user_info = data.get("user", {})
        print(f"+ Manager login successful!")
        print(f"  - User ID: {user_info.get('id')}")
        print(f"  - Role: {user_info.get('role')}")
        print(f"  - Token: {token[:20]}...")
        return token, user_info
    else:
        print(f"- Login failed: {response.status_code}")
        print(f"  Response: {response.text}")
        return None, None

def test_manager_properties(token, user_info):
    """Test fetching manager properties"""
    print("\n2. Testing manager properties API...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test the manager properties endpoint
    response = requests.get(f"{BASE_URL}/managers/properties", headers=headers)
    
    if response.status_code == 200:
        properties = response.json()
        print(f"+ Properties API successful!")
        print(f"  - Found {len(properties)} properties")
        
        for i, prop in enumerate(properties, 1):
            print(f"  {i}. {prop.get('name', 'Unnamed Property')}")
            print(f"     - Price: ${prop.get('pricePerMonth', 0)}/month")
            print(f"     - Location: {prop.get('location', {}).get('city', 'Unknown')}, {prop.get('location', {}).get('state', 'Unknown')}")
            print(f"     - Beds/Baths: {prop.get('beds', 0)}/{prop.get('baths', 0)}")
            print(f"     - Image: {prop.get('photoUrls', ['No image'])[0] if prop.get('photoUrls') else 'No image'}")
            print()
        
        return len(properties) > 0
    else:
        print(f"- Properties API failed: {response.status_code}")
        print(f"  Response: {response.text}")
        return False

def test_health_check():
    """Test server health"""
    print("0. Testing server health...")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("+ Server is healthy!")
            return True
        else:
            print(f"- Server unhealthy: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"- Server not accessible: {e}")
        return False

def main():
    """Main test function"""
    print("Testing Manager Dashboard Access")
    print("=" * 50)
    
    # Test 1: Server health
    if not test_health_check():
        print("ERROR: Server is not running! Please start it with: python app_clean.py")
        return
    
    # Test 2: Manager login
    token, user_info = test_manager_login()
    if not token:
        print("ERROR: Cannot proceed without valid login")
        return
    
    # Test 3: Manager properties
    has_properties = test_manager_properties(token, user_info)
    
    print("=" * 50)
    if has_properties:
        print("SUCCESS! Your manager dashboard should show beautiful property cards!")
        print("\nNext Steps:")
        print("1. Open your browser and go to: http://localhost:3001")
        print("2. Navigate to the login page")
        print("3. Login with:")
        print(f"   Email: {MANAGER_EMAIL}")
        print(f"   Password: {MANAGER_PASSWORD}")
        print("4. Go to the Manager Dashboard → Properties")
        print("5. You should see 6 beautiful property cards with real images!")
        print("\nEach card should display:")
        print("- Property photos from /public/properties/")
        print("- Property names, descriptions, and prices")
        print("- Location information")
        print("- Bed/bath counts")
        print("- Ratings and reviews")
        print("- Modern BASECLUB styling")
    else:
        print("ERROR: No properties found. There might be an issue with the data or API.")

if __name__ == "__main__":
    main()