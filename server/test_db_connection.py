#!/usr/bin/env python3
"""
Database Connection Tester for Real Estate App
Tests different PostgreSQL connection strings and checks table existence
"""

import psycopg2
import os
from urllib.parse import urlparse

# Possible database configurations to test
DATABASE_CONFIGS = [
    {
        "name": "Current Flask Config",
        "url": "postgresql://postgres:password@localhost/real_app"
    },
    {
        "name": "Default PostgreSQL",
        "url": "postgresql://postgres:password@localhost/postgres"
    },
    {
        "name": "Real Estate App",
        "url": "postgresql://postgres:password@localhost/real_estate_app"
    },
    {
        "name": "Environment Variable",
        "url": os.getenv('DATABASE_URL', 'NOT_SET')
    }
]

def test_connection(config):
    """Test a database connection and check table structure"""
    print(f"\n[INFO] Testing: {config['name']}")
    print(f"URL: {config['url']}")
    
    if config['url'] == 'NOT_SET':
        print("[ERROR] Environment variable DATABASE_URL not set")
        return False
    
    try:
        # Connect to database
        conn = psycopg2.connect(config['url'])
        cursor = conn.cursor()
        print("✅ Connection successful!")
        
        # Check what tables exist
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        
        tables = [row[0] for row in cursor.fetchall()]
        print(f"📊 Found {len(tables)} tables: {', '.join(tables)}")
        
        # Check for Prisma tables (capitalized)
        prisma_tables = {'Property', 'Manager', 'Tenant', 'Location', 'Application', 'Lease', 'Payment'}
        found_prisma = set(tables) & prisma_tables
        
        # Check for Flask tables (lowercase)
        flask_tables = {'users', 'profiles', 'manager_details', 'tenant_details', 'properties', 'locations'}
        found_flask = set(tables) & flask_tables
        
        print(f"🏗️  Prisma tables found: {found_prisma}")
        print(f"🔧 Flask tables found: {found_flask}")
        
        # Determine database type
        if found_prisma:
            print("🎯 This appears to be a PRISMA database!")
            
            # Check Property table structure for Prisma
            if 'Property' in tables:
                cursor.execute("""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = 'Property'
                    ORDER BY ordinal_position;
                """)
                columns = cursor.fetchall()
                print(f"🏠 Property table columns: {[col[0] for col in columns[:5]]}...")
        
        elif found_flask:
            print("🔧 This appears to be a FLASK database!")
            
        else:
            print("❓ Unknown database schema")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.OperationalError as e:
        if "does not exist" in str(e):
            print(f"❌ Database does not exist: {e}")
        elif "Connection refused" in str(e):
            print(f"❌ Connection refused: {e}")
        elif "authentication failed" in str(e):
            print(f"❌ Authentication failed: {e}")
        else:
            print(f"❌ Connection error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    """Test all database configurations"""
    print("Real Estate App - Database Connection Tester")
    print("=" * 60)
    
    successful_connections = []
    
    for config in DATABASE_CONFIGS:
        if test_connection(config):
            successful_connections.append(config)
    
    print("\n" + "=" * 60)
    print("📋 SUMMARY")
    print("=" * 60)
    
    if successful_connections:
        print(f"✅ Found {len(successful_connections)} working database(s):")
        for i, config in enumerate(successful_connections, 1):
            print(f"   {i}. {config['name']}: {config['url']}")
        
        print("\n🎯 RECOMMENDATION:")
        if len(successful_connections) == 1:
            config = successful_connections[0]
            print(f"   Use: {config['url']}")
            print(f"   Set DATABASE_URL environment variable or update app_clean.py")
        else:
            print("   Multiple databases found. Choose the one with Prisma tables if available.")
    else:
        print("❌ No working database connections found!")
        print("\n💡 TROUBLESHOOTING:")
        print("   1. Make sure PostgreSQL is running")
        print("   2. Check your database name, username, and password")
        print("   3. Verify the database exists")
        print("   4. Check if you need to create the database first")
    
    print("\n🔧 NEXT STEPS:")
    print("   1. If you have a Prisma database, use that connection string")
    print("   2. If you only have Flask tables, we can migrate them to Prisma schema")
    print("   3. If no database exists, we can create one with the Prisma schema")

if __name__ == "__main__":
    main()