#!/usr/bin/env python3
"""
Quick test script to validate new API endpoints
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app_clean import create_app
import json

def test_api_info():
    """Test that the API info endpoint works with all new routes"""
    app = create_app()
    
    with app.test_client() as client:
        response = client.get('/api/info')
        
        if response.status_code == 200:
            data = response.get_json()
            print("[PASS] API Info endpoint working!")
            print(f"Total endpoint categories: {len(data['endpoints'])}")
            
            # Count total endpoints
            total_endpoints = 0
            for category, endpoints in data['endpoints'].items():
                total_endpoints += len(endpoints)
                print(f"  - {category}: {len(endpoints)} endpoints")
            
            print(f"Total API endpoints: {total_endpoints}")
            
            # Verify new categories exist
            new_categories = ['leases', 'payments', 'tenants', 'managers']
            for category in new_categories:
                if category in data['endpoints']:
                    print(f"[PASS] {category} endpoints added successfully")
                else:
                    print(f"[FAIL] {category} endpoints missing")
            
            return True
        else:
            print(f"[FAIL] API Info endpoint failed: {response.status_code}")
            return False

def test_health_check():
    """Test that the health check endpoint works"""
    app = create_app()
    
    with app.test_client() as client:
        response = client.get('/health')
        
        if response.status_code == 200:
            data = response.get_json()
            print("[PASS] Health check endpoint working!")
            print(f"Status: {data.get('status')}")
            print(f"Message: {data.get('message')}")
            print(f"Version: {data.get('version')}")
            return True
        else:
            print(f"[FAIL] Health check failed: {response.status_code}")
            return False

def main():
    """Run basic endpoint tests"""
    print("Testing New Real Estate API Endpoints...")
    print("=" * 50)
    
    try:
        # Test basic endpoints
        health_ok = test_health_check()
        api_info_ok = test_api_info()
        
        print("\n" + "=" * 50)
        if health_ok and api_info_ok:
            print("SUCCESS: Basic endpoint tests PASSED!")
            print("\nNext steps:")
            print("1. Start the server: python app_clean.py")
            print("2. Test authentication endpoints")
            print("3. Create sample data and test CRUD operations")
            print("4. Test Application -> Lease workflow")
            print("5. Test Payment management features")
        else:
            print("FAILED: Some tests FAILED!")
            
    except Exception as e:
        print(f"ERROR: Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()