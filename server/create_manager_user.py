#!/usr/bin/env python3
"""
Create the manager user for authentication
"""

import requests
import json

BASE_URL = "http://localhost:5000"
MANAGER_EMAIL = "manager@test.com"
MANAGER_PASSWORD = "password123"

def create_manager_user():
    """Create manager user via signup endpoint"""
    print("Creating manager user...")
    
    signup_data = {
        "username": "testmanager",
        "email": MANAGER_EMAIL,
        "password": MANAGER_PASSWORD,
        "role": "manager"
    }
    
    response = requests.post(f"{BASE_URL}/signup", json=signup_data)
    
    if response.status_code == 201:
        print("+ Manager user created successfully!")
        data = response.json()
        print(f"  - User ID: {data.get('user', {}).get('id')}")
        print(f"  - Email: {data.get('user', {}).get('email')}")
        print(f"  - Role: {data.get('user', {}).get('role')}")
        return True
    elif response.status_code == 409:
        print("+ Manager user already exists!")
        return True
    else:
        print(f"- Failed to create manager user: {response.status_code}")
        print(f"  Response: {response.text}")
        return False

def test_manager_login():
    """Test the login"""
    print("\nTesting manager login...")
    
    login_data = {
        "email": MANAGER_EMAIL,
        "password": MANAGER_PASSWORD
    }
    
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    
    if response.status_code == 200:
        data = response.json()
        print("+ Manager login successful!")
        print(f"  - User ID: {data.get('user', {}).get('id')}")
        print(f"  - Role: {data.get('user', {}).get('role')}")
        return True
    else:
        print(f"- Manager login failed: {response.status_code}")
        print(f"  Response: {response.text}")
        return False

def main():
    print("Creating Manager User for Dashboard Testing")
    print("=" * 50)
    
    # Create manager user
    if create_manager_user():
        # Test login
        if test_manager_login():
            print("\n" + "=" * 50)
            print("SUCCESS! Manager user is ready!")
            print(f"Email: {MANAGER_EMAIL}")
            print(f"Password: {MANAGER_PASSWORD}")
            print("\nNow run: python test_dashboard_access.py")
        else:
            print("ERROR: User created but login failed")
    else:
        print("ERROR: Failed to create manager user")

if __name__ == "__main__":
    main()