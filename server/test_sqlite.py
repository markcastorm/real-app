#!/usr/bin/env python3
"""
Test SQLite database connection and basic operations
"""

import sqlite3
import os

def test_sqlite():
    """Test SQLite database directly"""
    db_path = os.path.join(os.path.dirname(__file__), 'real_estate.db')
    print(f"Testing SQLite database: {db_path}")
    
    try:
        # Connect to SQLite
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Test basic operations
        print("[SUCCESS] Connected to SQLite!")
        
        # List tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"Tables found: {tables}")
        
        # Test Prisma tables
        if 'Property' in tables:
            print("[SUCCESS] Prisma schema detected!")
            
            # Test inserting a location
            cursor.execute("""
                INSERT OR IGNORE INTO "Location" 
                (address, city, state, country, postalCode) 
                VALUES ('123 Test St', 'Test City', 'Test State', 'USA', '12345')
            """)
            
            # Test inserting a manager
            cursor.execute("""
                INSERT OR IGNORE INTO "Manager" 
                (cognitoId, name, email, phoneNumber) 
                VALUES ('test_manager_123', 'Test Manager', 'manager@test.com', '555-0123')
            """)
            
            conn.commit()
            print("[SUCCESS] Test data inserted!")
        
        # Test Flask user tables
        if 'users' in tables:
            print("[SUCCESS] Flask auth tables detected!")
            
            # Test inserting a user
            cursor.execute("""
                INSERT OR IGNORE INTO users 
                (username, email, password_hash, role) 
                VALUES ('testuser', 'test@example.com', 'hash123', 'MANAGER')
            """)
            
            conn.commit()
            print("[SUCCESS] Test user inserted!")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"[ERROR] SQLite test failed: {e}")
        return False

if __name__ == "__main__":
    test_sqlite()