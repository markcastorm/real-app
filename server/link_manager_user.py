#!/usr/bin/env python3
"""
Link the User and Manager records for authentication
"""

import sqlite3
import os

def get_db_connection():
    """Get SQLite database connection"""
    db_path = os.path.join(os.path.dirname(__file__), 'real_estate.db')
    return sqlite3.connect(db_path)

def link_manager_user():
    """Link the manager user to the manager record"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get the user record
    cursor.execute("SELECT id, email FROM users WHERE email = ?", ("manager@test.com",))
    user_record = cursor.fetchone()
    
    if not user_record:
        print("ERROR: Manager user not found in users table")
        conn.close()
        return False
        
    user_id = user_record[0]
    print(f"Found user record: ID={user_id}, Email={user_record[1]}")
    
    # Update the Manager record to use the user ID as cognito_id
    # Since our JWT uses user IDs, we'll update the cognito_id to match
    cursor.execute("""
        UPDATE Manager 
        SET cognitoId = ? 
        WHERE cognitoId = 'user_manager123'
    """, (str(user_id),))
    
    if cursor.rowcount > 0:
        print(f"+ Updated Manager record: cognito_id set to '{user_id}'")
        
        # Also update properties to use the new cognito_id
        cursor.execute("""
            UPDATE Property 
            SET managerCognitoId = ? 
            WHERE managerCognitoId = 'user_manager123'
        """, (str(user_id),))
        
        print(f"+ Updated {cursor.rowcount} properties to use new manager cognito_id")
        
        conn.commit()
        conn.close()
        return True
    else:
        print("ERROR: Manager record not found or not updated")
        conn.close()
        return False

def verify_linkage():
    """Verify the linkage worked"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check manager record
    cursor.execute("SELECT * FROM Manager WHERE email = ?", ("manager@test.com",))
    manager = cursor.fetchone()
    
    if manager:
        print(f"Manager record: ID={manager[0]}, CognitoID={manager[1]}, Email={manager[2]}")
        
        # Check properties
        cursor.execute("SELECT COUNT(*) FROM Property WHERE managerCognitoId = ?", (manager[1],))
        property_count = cursor.fetchone()[0]
        print(f"Properties linked to manager: {property_count}")
        
        conn.close()
        return property_count > 0
    else:
        print("ERROR: Manager record not found")
        conn.close()
        return False

def main():
    print("Linking Manager User to Authentication System")
    print("=" * 50)
    
    if link_manager_user():
        print("\nVerifying linkage...")
        if verify_linkage():
            print("\n" + "=" * 50)
            print("SUCCESS! Manager and properties are now linked!")
            print("The manager can now access their properties via the API.")
        else:
            print("ERROR: Linkage verification failed")
    else:
        print("ERROR: Failed to link manager user")

if __name__ == "__main__":
    main()