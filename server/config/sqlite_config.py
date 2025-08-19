"""
SQLite Configuration for Real Estate App
Temporary solution for immediate testing while PostgreSQL is set up
"""

import os
from sqlalchemy import create_engine, text

def create_sqlite_database():
    """Create SQLite database with Prisma-compatible schema"""
    
    # SQLite database file
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'real_estate.db')
    database_url = f"sqlite:///{db_path}"
    
    print(f"Creating SQLite database at: {db_path}")
    
    # Create engine
    engine = create_engine(database_url)
    
    # Create tables with Prisma schema (SQLite compatible)
    schema_sql = """
    -- Location table (Prisma compatible)
    CREATE TABLE IF NOT EXISTS "Location" (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        address TEXT NOT NULL,
        city TEXT NOT NULL,
        state TEXT NOT NULL,
        country TEXT NOT NULL DEFAULT 'USA',
        postalCode TEXT NOT NULL,
        coordinates TEXT
    );
    
    -- Manager table (Prisma compatible)
    CREATE TABLE IF NOT EXISTS "Manager" (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cognitoId TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        phoneNumber TEXT NOT NULL
    );
    
    -- Tenant table (Prisma compatible)
    CREATE TABLE IF NOT EXISTS "Tenant" (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cognitoId TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        phoneNumber TEXT NOT NULL
    );
    
    -- Property table (Prisma compatible)
    CREATE TABLE IF NOT EXISTS "Property" (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT NOT NULL,
        pricePerMonth REAL NOT NULL,
        securityDeposit REAL NOT NULL,
        applicationFee REAL NOT NULL,
        photoUrls TEXT,
        amenities TEXT,
        highlights TEXT,
        isPetsAllowed BOOLEAN DEFAULT 0,
        isParkingIncluded BOOLEAN DEFAULT 0,
        beds INTEGER NOT NULL,
        baths REAL NOT NULL,
        squareFeet INTEGER NOT NULL,
        propertyType TEXT NOT NULL,
        postedDate DATETIME DEFAULT CURRENT_TIMESTAMP,
        averageRating REAL DEFAULT 0,
        numberOfReviews INTEGER DEFAULT 0,
        locationId INTEGER NOT NULL,
        managerCognitoId TEXT NOT NULL,
        FOREIGN KEY (locationId) REFERENCES "Location" (id),
        FOREIGN KEY (managerCognitoId) REFERENCES "Manager" (cognitoId)
    );
    
    -- Application table (Prisma compatible)
    CREATE TABLE IF NOT EXISTS "Application" (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        applicationDate DATETIME NOT NULL,
        status TEXT NOT NULL DEFAULT 'Pending',
        propertyId INTEGER NOT NULL,
        tenantCognitoId TEXT NOT NULL,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        phoneNumber TEXT NOT NULL,
        message TEXT,
        leaseId INTEGER UNIQUE,
        FOREIGN KEY (propertyId) REFERENCES "Property" (id),
        FOREIGN KEY (tenantCognitoId) REFERENCES "Tenant" (cognitoId),
        FOREIGN KEY (leaseId) REFERENCES "Lease" (id)
    );
    
    -- Lease table (Prisma compatible)
    CREATE TABLE IF NOT EXISTS "Lease" (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        startDate DATETIME NOT NULL,
        endDate DATETIME NOT NULL,
        rent REAL NOT NULL,
        deposit REAL NOT NULL,
        propertyId INTEGER NOT NULL,
        tenantCognitoId TEXT NOT NULL,
        FOREIGN KEY (propertyId) REFERENCES "Property" (id),
        FOREIGN KEY (tenantCognitoId) REFERENCES "Tenant" (cognitoId)
    );
    
    -- Payment table (Prisma compatible)
    CREATE TABLE IF NOT EXISTS "Payment" (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amountDue REAL NOT NULL,
        amountPaid REAL NOT NULL,
        dueDate DATETIME NOT NULL,
        paymentDate DATETIME NOT NULL,
        paymentStatus TEXT NOT NULL DEFAULT 'Pending',
        leaseId INTEGER NOT NULL,
        FOREIGN KEY (leaseId) REFERENCES "Lease" (id)
    );
    
    -- Keep Flask user tables for authentication
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT,
        role TEXT NOT NULL DEFAULT 'TENANT',
        is_active BOOLEAN DEFAULT 1,
        email_verified BOOLEAN DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        google_id TEXT UNIQUE
    );
    
    CREATE TABLE IF NOT EXISTS profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        first_name TEXT,
        last_name TEXT,
        phone_number TEXT,
        location TEXT,
        image TEXT,
        date_of_birth DATE,
        bio TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    );
    
    CREATE TABLE IF NOT EXISTS manager_details (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        company_name TEXT,
        license_number TEXT,
        years_experience INTEGER,
        specializations TEXT,
        service_areas TEXT,
        hourly_rate REAL,
        is_verified BOOLEAN DEFAULT 0,
        verification_documents TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    );
    
    CREATE TABLE IF NOT EXISTS tenant_details (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        lease_start_date DATE,
        lease_end_date DATE,
        monthly_rent REAL,
        security_deposit REAL,
        property_address TEXT,
        unit_number TEXT,
        emergency_contact_name TEXT,
        emergency_contact_phone TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    );
    """
    
    # Execute schema creation
    with engine.connect() as conn:
        for statement in schema_sql.split(';'):
            if statement.strip():
                conn.execute(text(statement))
        conn.commit()
    
    print("[SUCCESS] SQLite database created successfully!")
    print(f"Database location: {db_path}")
    return database_url

if __name__ == "__main__":
    create_sqlite_database()