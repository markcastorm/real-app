#!/usr/bin/env python3
"""
Debug the Property model query directly
"""

import os
import sys

# Add the server directory to path
sys.path.append(os.path.dirname(__file__))

from models import db, Property, Manager
from app_clean import create_app

def test_property_query():
    """Test querying properties directly"""
    app = create_app()
    
    with app.app_context():
        print("Testing Property model query...")
        
        try:
            # Test 1: Get all properties
            print("\n1. Getting all properties:")
            all_properties = Property.query.all()
            print(f"Found {len(all_properties)} properties")
            
            for prop in all_properties[:3]:  # Show first 3
                print(f"  - {prop.name} (Manager ID: {prop.manager_cognito_id})")
            
            # Test 2: Get manager
            print("\n2. Getting manager with ID 2:")
            manager = Manager.query.filter_by(cognito_id='2').first()
            if manager:
                print(f"  Manager found: {manager.name} (Cognito ID: {manager.cognito_id})")
            else:
                print("  Manager not found!")
            
            # Test 3: Query properties by manager_cognito_id
            print("\n3. Querying properties by manager_cognito_id='2':")
            manager_properties = Property.query.filter_by(manager_cognito_id='2').all()
            print(f"Found {len(manager_properties)} properties for manager")
            
            # Test 3b: Query properties by manager_id
            print("\n3b. Querying properties by manager_id=2:")
            try:
                manager_id_properties = Property.query.filter_by(manager_id=2).all()
                print(f"Found {len(manager_id_properties)} properties by manager_id")
                if manager_id_properties:
                    first_prop = manager_id_properties[0]
                    print(f"  First property: {first_prop.name} (manager_id: {getattr(first_prop, 'manager_id', 'NOT FOUND')})")
            except Exception as e:
                print(f"Error querying by manager_id: {e}")
            
            for prop in manager_properties[:3]:
                print(f"  - {prop.name}")
            
            # Test 4: Try to convert to dict
            print("\n4. Converting properties to dict:")
            if manager_properties:
                prop_dict = manager_properties[0].to_dict()
                print(f"  First property dict keys: {list(prop_dict.keys())}")
                print(f"  Property name: {prop_dict.get('name')}")
                print(f"  Price: {prop_dict.get('price_per_month')}")
            
            return True
            
        except Exception as e:
            print(f"ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    test_property_query()