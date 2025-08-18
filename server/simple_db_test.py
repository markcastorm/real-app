#!/usr/bin/env python3
"""
Simple Database Connection Tester for Real Estate App
"""

import psycopg2
import os

# Database configurations to test
configs = [
    ("Current Flask Config", "postgresql://postgres:password@localhost/real_app"),
    ("Real Estate App", "postgresql://postgres:password@localhost/real_estate_app"),
    ("Default PostgreSQL", "postgresql://postgres:password@localhost/postgres"),
]

def test_db(name, url):
    """Test database connection"""
    print(f"\nTesting: {name}")
    print(f"URL: {url}")
    
    try:
        conn = psycopg2.connect(url)
        cursor = conn.cursor()
        print("[SUCCESS] Connected!")
        
        # Get table list
        cursor.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public' ORDER BY table_name;
        """)
        tables = [row[0] for row in cursor.fetchall()]
        print(f"Tables ({len(tables)}): {', '.join(tables[:10])}")
        
        # Check for key tables
        if 'Property' in tables:
            print("[PRISMA] Found Prisma schema (Property table)")
        elif 'properties' in tables:
            print("[FLASK] Found Flask schema (properties table)")
        else:
            print("[UNKNOWN] Unknown schema")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

def main():
    print("Database Connection Test")
    print("=" * 40)
    
    working = []
    for name, url in configs:
        if test_db(name, url):
            working.append((name, url))
    
    print(f"\n{'='*40}")
    print("SUMMARY:")
    if working:
        print(f"Found {len(working)} working database(s):")
        for name, url in working:
            print(f"  - {name}: {url}")
    else:
        print("No working databases found!")
        print("\nTroubleshooting:")
        print("1. Make sure PostgreSQL is running")
        print("2. Check database credentials")
        print("3. Verify database exists")

if __name__ == "__main__":
    main()