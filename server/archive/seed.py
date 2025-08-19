#!/usr/bin/env python3
"""
Database seeding script for creating sample users
Run this after flask db upgrade to populate the database with test data
"""

from app import app
from models import db, User, Profile, TenantDetail, ManagerDetail, UserRole
from datetime import datetime, date
from decimal import Decimal

def create_seed_data():
    """Create seed data for the application"""
    
    with app.app_context():
        # Clear existing data (optional - comment out if you want to keep existing data)
        print("Clearing existing data...")
        TenantDetail.query.delete()
        ManagerDetail.query.delete()
        Profile.query.delete()
        User.query.delete()
        db.session.commit()
        
        print("Creating seed users...")
        
        # TENANT USERS
        # Tenant 1: John Doe
        tenant1 = User(
            username="john_doe",
            email="john.doe@email.com",
            role=UserRole.TENANT,
            is_active=True,
            email_verified=True
        )
        tenant1.set_password("password123")
        db.session.add(tenant1)
        db.session.flush()  # Get the ID without committing
        
        # John's Profile
        tenant1_profile = Profile(
            user_id=tenant1.id,
            first_name="John",
            last_name="Doe",
            phone_number="+1234567890",
            location="New York, NY",
            date_of_birth=date(1990, 5, 15),
            bio="Software developer looking for a comfortable living space."
        )
        db.session.add(tenant1_profile)
        
        # John's Tenant Details
        tenant1_details = TenantDetail(
            user_id=tenant1.id,
            lease_start_date=date(2024, 1, 1),
            lease_end_date=date(2024, 12, 31),
            monthly_rent=Decimal('1500.00'),
            security_deposit=Decimal('3000.00'),
            property_address="123 Main Street, Apt 4B",
            unit_number="4B",
            emergency_contact_name="Jane Doe",
            emergency_contact_phone="+1234567891"
        )
        db.session.add(tenant1_details)
        
        # Tenant 2: Sarah Wilson
        tenant2 = User(
            username="sarah_wilson",
            email="sarah.wilson@email.com",
            role=UserRole.TENANT,
            is_active=True,
            email_verified=True
        )
        tenant2.set_password("password123")
        db.session.add(tenant2)
        db.session.flush()
        
        # Sarah's Profile
        tenant2_profile = Profile(
            user_id=tenant2.id,
            first_name="Sarah",
            last_name="Wilson",
            phone_number="+1234567892",
            location="Brooklyn, NY",
            date_of_birth=date(1988, 9, 22),
            bio="Marketing professional seeking a modern apartment in Brooklyn."
        )
        db.session.add(tenant2_profile)
        
        # Sarah's Tenant Details
        tenant2_details = TenantDetail(
            user_id=tenant2.id,
            lease_start_date=date(2024, 3, 1),
            lease_end_date=date(2025, 2, 28),
            monthly_rent=Decimal('1800.00'),
            security_deposit=Decimal('3600.00'),
            property_address="456 Oak Avenue, Unit 2A",
            unit_number="2A",
            emergency_contact_name="Mike Wilson",
            emergency_contact_phone="+1234567893"
        )
        db.session.add(tenant2_details)
        
        # MANAGER USERS
        # Manager 1: David Smith
        manager1 = User(
            username="david_smith",
            email="david.smith@email.com",
            role=UserRole.MANAGER,
            is_active=True,
            email_verified=True
        )
        manager1.set_password("password123")
        db.session.add(manager1)
        db.session.flush()
        
        # David's Profile
        manager1_profile = Profile(
            user_id=manager1.id,
            first_name="David",
            last_name="Smith",
            phone_number="+1234567894",
            location="Manhattan, NY",
            date_of_birth=date(1975, 12, 8),
            bio="Experienced property manager with 15+ years in real estate management."
        )
        db.session.add(manager1_profile)
        
        # David's Manager Details
        manager1_details = ManagerDetail(
            user_id=manager1.id,
            company_name="Smith Property Management LLC",
            license_number="RE-2024-001",
            years_experience=15,
            specializations='["Residential Management", "Commercial Properties", "Maintenance Coordination"]',
            service_areas='["Manhattan", "Brooklyn", "Queens"]',
            hourly_rate=Decimal('75.00'),
            is_verified=True,
            verification_documents='["license_copy.pdf", "insurance_cert.pdf"]'
        )
        db.session.add(manager1_details)
        
        # Manager 2: Lisa Garcia
        manager2 = User(
            username="lisa_garcia",
            email="lisa.garcia@email.com",
            role=UserRole.MANAGER,
            is_active=True,
            email_verified=True
        )
        manager2.set_password("password123")
        db.session.add(manager2)
        db.session.flush()
        
        # Lisa's Profile
        manager2_profile = Profile(
            user_id=manager2.id,
            first_name="Lisa",
            last_name="Garcia",
            phone_number="+1234567895",
            location="Queens, NY",
            date_of_birth=date(1982, 7, 3),
            bio="Certified property manager specializing in luxury residential buildings."
        )
        db.session.add(manager2_profile)
        
        # Lisa's Manager Details
        manager2_details = ManagerDetail(
            user_id=manager2.id,
            company_name="Garcia Real Estate Services",
            license_number="RE-2024-002",
            years_experience=8,
            specializations='["Luxury Residential", "Tenant Relations", "Property Marketing"]',
            service_areas='["Queens", "Long Island", "Brooklyn"]',
            hourly_rate=Decimal('65.00'),
            is_verified=True,
            verification_documents='["license_copy.pdf", "certification.pdf"]'
        )
        db.session.add(manager2_details)
        
        # Commit all changes
        db.session.commit()
        
        print("✅ Seed data created successfully!")
        print("\nCreated users:")
        print("TENANTS:")
        print(f"  - {tenant1.username} ({tenant1.email}) - Password: password123")
        print(f"  - {tenant2.username} ({tenant2.email}) - Password: password123")
        print("MANAGERS:")
        print(f"  - {manager1.username} ({manager1.email}) - Password: password123")
        print(f"  - {manager2.username} ({manager2.email}) - Password: password123")
        print("\nAll users have the same password: password123")

def clear_data():
    """Clear all data from the database"""
    with app.app_context():
        print("Clearing all data...")
        TenantDetail.query.delete()
        ManagerDetail.query.delete()
        Profile.query.delete()
        User.query.delete()
        db.session.commit()
        print("✅ All data cleared!")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--clear":
        clear_data()
    else:
        create_seed_data()
        
    print("\nUsage:")
    print("  python seed.py        # Create seed data")
    print("  python seed.py --clear # Clear all data")