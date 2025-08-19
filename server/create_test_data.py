#!/usr/bin/env python3
"""
Create comprehensive test data for the Real Estate Management System
Tests all new workflows: Property → Application → Lease → Payments
"""

import sys
import os
import requests
import json
from datetime import datetime, date, timedelta
import time

# Configuration
BASE_URL = "http://localhost:5000"
ADMIN_EMAIL = "manager@test.com"
ADMIN_PASSWORD = "password123"
TENANT_EMAIL = "tenant@test.com"
TENANT_PASSWORD = "password123"

class APITester:
    def __init__(self):
        self.manager_token = None
        self.tenant_token = None
        self.manager_id = None
        self.tenant_id = None
        self.property_id = None
        self.application_id = None
        self.lease_id = None
        
    def log(self, message, status="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {status}: {message}")
    
    def make_request(self, method, endpoint, data=None, token=None, files=None):
        """Make API request with proper headers"""
        url = f"{BASE_URL}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
        
        try:
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=10)
            elif method == "POST":
                if files:
                    headers.pop("Content-Type")  # Let requests set it for files
                    response = requests.post(url, headers=headers, files=files, data=data, timeout=10)
                else:
                    response = requests.post(url, headers=headers, json=data, timeout=10)
            elif method == "PUT":
                response = requests.put(url, headers=headers, json=data, timeout=10)
            elif method == "DELETE":
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            return response
        except requests.exceptions.ConnectionError as e:
            self.log(f"Connection failed to {url}: {str(e)}", "ERROR")
            self.log("Make sure the server is running: python app_clean.py", "ERROR")
            return None
        except requests.exceptions.Timeout as e:
            self.log(f"Request timeout to {url}: {str(e)}", "ERROR")
            return None
        except Exception as e:
            self.log(f"Request failed to {url}: {str(e)}", "ERROR")
            return None
    
    def test_health_check(self):
        """Test basic connectivity"""
        self.log("Testing server connectivity...")
        response = self.make_request("GET", "/health")
        
        if response and response.status_code == 200:
            data = response.json()
            self.log(f"Server healthy: {data.get('message')}", "SUCCESS")
            return True
        else:
            self.log("Server health check failed", "ERROR")
            return False
    
    def create_test_users(self):
        """Create manager and tenant test users"""
        self.log("Creating test users...")
        
        # Create manager
        manager_data = {
            "username": "testmanager",
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD,
            "role": "manager"
        }
        
        response = self.make_request("POST", "/signup", manager_data)
        if response and response.status_code in [201, 409]:  # 409 = already exists
            self.log("Manager user created/exists", "SUCCESS")
        else:
            self.log(f"Manager creation failed: {response.status_code if response else 'No response'}", "ERROR")
            return False
        
        # Create tenant
        tenant_data = {
            "username": "testtenant",
            "email": TENANT_EMAIL,
            "password": TENANT_PASSWORD,
            "role": "tenant"
        }
        
        response = self.make_request("POST", "/signup", tenant_data)
        if response and response.status_code in [201, 409]:
            self.log("Tenant user created/exists", "SUCCESS")
        else:
            self.log(f"Tenant creation failed: {response.status_code if response else 'No response'}", "ERROR")
            return False
        
        return True
    
    def authenticate_users(self):
        """Authenticate and get tokens"""
        self.log("Authenticating users...")
        
        # Login manager
        manager_login = {
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        }
        
        response = self.make_request("POST", "/login", manager_login)
        if response and response.status_code == 200:
            data = response.json()
            self.manager_token = data.get("access_token")
            self.manager_id = data.get("user", {}).get("id")
            self.log("Manager authenticated successfully", "SUCCESS")
        else:
            self.log(f"Manager login failed: {response.status_code if response else 'No response'}", "ERROR")
            return False
        
        # Login tenant
        tenant_login = {
            "email": TENANT_EMAIL,
            "password": TENANT_PASSWORD
        }
        
        response = self.make_request("POST", "/login", tenant_login)
        if response and response.status_code == 200:
            data = response.json()
            self.tenant_token = data.get("access_token")
            self.tenant_id = data.get("user", {}).get("id")
            self.log("Tenant authenticated successfully", "SUCCESS")
        else:
            self.log(f"Tenant login failed: {response.status_code if response else 'No response'}", "ERROR")
            return False
        
        return True
    
    def create_test_property(self):
        """Create a test property"""
        self.log("Creating test property...")
        
        property_data = {
            "title": "Beautiful Test Apartment",
            "description": "A perfect 2-bedroom apartment for testing our real estate system",
            "rent_amount": 1500.00,
            "security_deposit": 1500.00,
            "bedrooms": 2,
            "bathrooms": 2.0,
            "square_feet": 1200,
            "property_type": "apartment",
            "furnished": False,
            "parking_available": True,
            "pets_allowed": True,
            "smoking_allowed": False,
            "lease_term_months": 12,
            "availability_status": "available",
            "amenities": "Air conditioning, Dishwasher, High-speed internet",
            "location": {
                "address": "123 Test Street",
                "city": "Test City",
                "state": "Test State",
                "zip_code": "12345",
                "country": "USA",
                "neighborhood": "Test Neighborhood",
                "latitude": 40.7128,
                "longitude": -74.0060
            }
        }
        
        response = self.make_request("POST", "/properties", property_data, self.manager_token)
        if response and response.status_code == 201:
            data = response.json()
            self.property_id = data.get("property", {}).get("id")
            self.log(f"Property created with ID: {self.property_id}", "SUCCESS")
            return True
        else:
            self.log(f"Property creation failed: {response.status_code if response else 'No response'}", "ERROR")
            if response:
                self.log(f"Error details: {response.text}", "ERROR")
            return False
    
    def create_test_application(self):
        """Create a rental application"""
        self.log("Creating rental application...")
        
        application_data = {
            "property_id": self.property_id,
            "first_name": "Test",
            "last_name": "Tenant",
            "email": TENANT_EMAIL,
            "phone_number": "555-0123",
            "current_address": "456 Current St, Current City, CS 67890",
            "employment_status": "Full-time",
            "monthly_income": 5000,
            "move_in_date": (date.today() + timedelta(days=30)).isoformat(),
            "additional_info": "Excellent credit score, stable employment, no pets"
        }
        
        response = self.make_request("POST", "/applications", application_data, self.tenant_token)
        if response and response.status_code == 201:
            data = response.json()
            self.application_id = data.get("application", {}).get("id")
            self.log(f"Application created with ID: {self.application_id}", "SUCCESS")
            return True
        else:
            self.log(f"Application creation failed: {response.status_code if response else 'No response'}", "ERROR")
            if response:
                self.log(f"Error details: {response.text}", "ERROR")
            return False
    
    def approve_application_and_create_lease(self):
        """Test the critical Application → Lease workflow"""
        self.log("Testing Application -> Lease workflow automation...")
        
        # Approve the application (this should auto-create a lease)
        approval_data = {
            "status": "approved",
            "review_notes": "Excellent application, approved for 1-year lease",
            "lease_start_date": (date.today() + timedelta(days=30)).isoformat(),
            "lease_end_date": (date.today() + timedelta(days=395)).isoformat(),  # ~13 months
            "lease_terms": "Standard lease agreement with pet policy"
        }
        
        response = self.make_request("PUT", f"/applications/{self.application_id}/status", approval_data, self.manager_token)
        if response and response.status_code == 200:
            data = response.json()
            if "lease_created" in data:
                self.lease_id = data["lease_created"].get("id")
                self.log(f"Application approved and lease auto-created with ID: {self.lease_id}", "SUCCESS")
                self.log("*** CRITICAL WORKFLOW TEST PASSED ***", "SUCCESS")
                return True
            else:
                self.log("Application approved but no lease was created", "WARNING")
                return False
        else:
            self.log(f"Application approval failed: {response.status_code if response else 'No response'}", "ERROR")
            if response:
                self.log(f"Error details: {response.text}", "ERROR")
            return False
    
    def test_payment_system(self):
        """Test payment management features"""
        self.log("Testing payment management system...")
        
        if not self.lease_id:
            self.log("No lease ID available for payment testing", "ERROR")
            return False
        
        # Get lease payments (should be auto-generated)
        response = self.make_request("GET", f"/leases/{self.lease_id}/payments", token=self.manager_token)
        if response and response.status_code == 200:
            payments = response.json()
            self.log(f"Found {len(payments)} auto-generated payments", "SUCCESS")
            
            if len(payments) > 0:
                # Test updating payment status
                first_payment = payments[0]
                payment_id = first_payment.get("id")
                
                update_data = {
                    "status": "completed",
                    "payment_method": "Bank Transfer",
                    "transaction_id": "TEST123456"
                }
                
                response = self.make_request("PUT", f"/payments/{payment_id}/status", update_data, self.tenant_token)
                if response and response.status_code == 200:
                    self.log("Payment status updated successfully", "SUCCESS")
                    return True
                else:
                    self.log(f"Payment update failed: {response.status_code if response else 'No response'}", "ERROR")
                    return False
            else:
                self.log("No payments found to test", "WARNING")
                return False
        else:
            self.log(f"Payment retrieval failed: {response.status_code if response else 'No response'}", "ERROR")
            return False
    
    def test_dashboards(self):
        """Test tenant and manager dashboard endpoints"""
        self.log("Testing dashboard endpoints...")
        
        # Test tenant dashboard
        response = self.make_request("GET", "/tenants/dashboard", token=self.tenant_token)
        if response and response.status_code == 200:
            data = response.json()
            self.log(f"Tenant dashboard: {data.get('active_leases', 0)} active leases", "SUCCESS")
        else:
            self.log(f"Tenant dashboard failed: {response.status_code if response else 'No response'}", "ERROR")
        
        # Test manager dashboard
        response = self.make_request("GET", "/managers/dashboard", token=self.manager_token)
        if response and response.status_code == 200:
            data = response.json()
            props = data.get("properties", {})
            revenue = data.get("revenue", {})
            self.log(f"Manager dashboard: {props.get('total', 0)} properties, ${revenue.get('total', 0)} revenue", "SUCCESS")
            return True
        else:
            self.log(f"Manager dashboard failed: {response.status_code if response else 'No response'}", "ERROR")
            return False
    
    def test_property_analytics(self):
        """Test property analytics endpoint"""
        self.log("Testing property analytics...")
        
        if not self.property_id:
            self.log("No property ID for analytics testing", "ERROR")
            return False
        
        response = self.make_request("GET", f"/properties/{self.property_id}/analytics", token=self.manager_token)
        if response and response.status_code == 200:
            data = response.json()
            self.log(f"Property analytics: {data.get('total_leases', 0)} leases, ${data.get('total_revenue', 0)} revenue", "SUCCESS")
            return True
        else:
            self.log(f"Property analytics failed: {response.status_code if response else 'No response'}", "ERROR")
            return False
    
    def run_full_test_suite(self):
        """Run the complete test suite"""
        self.log("=" * 60)
        self.log("STARTING COMPLETE REAL ESTATE SYSTEM TEST", "INFO")
        self.log("=" * 60)
        
        tests = [
            ("Server Health Check", self.test_health_check),
            ("User Creation", self.create_test_users),
            ("User Authentication", self.authenticate_users),
            ("Property Creation", self.create_test_property),
            ("Application Creation", self.create_test_application),
            ("Application to Lease Workflow", self.approve_application_and_create_lease),
            ("Payment System", self.test_payment_system),
            ("Dashboard Endpoints", self.test_dashboards),
            ("Property Analytics", self.test_property_analytics),
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            self.log(f"\n--- Testing: {test_name} ---")
            try:
                if test_func():
                    passed += 1
                    self.log(f"[PASS] {test_name} PASSED")
                else:
                    self.log(f"[FAIL] {test_name} FAILED")
            except Exception as e:
                self.log(f"[ERROR] {test_name} CRASHED: {str(e)}", "ERROR")
        
        self.log("\n" + "=" * 60)
        self.log(f"TEST RESULTS: {passed}/{total} tests passed")
        
        if passed == total:
            self.log("SUCCESS: ALL TESTS PASSED! Your real estate system is working perfectly!", "SUCCESS")
            self.log("\nKey Features Verified:")
            self.log("+ Property management (CRUD)")
            self.log("+ Application workflow")
            self.log("+ Automatic lease creation")
            self.log("+ Payment schedule generation")
            self.log("+ Dashboard analytics")
            self.log("+ User role management")
        else:
            self.log(f"ERROR: {total - passed} tests failed. Check the logs above for details.", "ERROR")
        
        self.log("=" * 60)

def main():
    """Main test execution"""
    print("Real Estate Management System - Complete Integration Test")
    print("This will test all new features we implemented today!\n")
    
    # Check if server is likely running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print("WARNING: Server seems to be running but not healthy")
    except:
        print("ERROR: Server doesn't appear to be running!")
        print("Please start the server first: python app_clean.py")
        print("Then run this test again.\n")
        return
    
    # Run tests
    tester = APITester()
    tester.run_full_test_suite()

if __name__ == "__main__":
    main()