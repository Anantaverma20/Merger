"""
Helper script to create PostgreSQL database using psycopg2.
This bypasses the need for psql command line access.
"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import getpass
import sys

def create_database():
    """Create the DealWitIt database and user."""
    
    # Default PostgreSQL connection (adjust if needed)
    print("Connecting to PostgreSQL...")
    print("Note: You may need to adjust host, port, or credentials if your setup differs")
    print()
    
    # Get PostgreSQL password from user
    pg_user = input("Enter PostgreSQL superuser name [postgres]: ").strip() or "postgres"
    pg_password = getpass.getpass(f"Enter password for user '{pg_user}': ")
    
    # Connect to default postgres database
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user=pg_user,
            password=pg_password,
            database="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        print("Connected to PostgreSQL successfully!")
        
        # Check if user exists
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname='alloy_user'")
        user_exists = cursor.fetchone()
        
        if not user_exists:
            print("Creating user 'alloy_user'...")
            cursor.execute("CREATE USER alloy_user WITH PASSWORD 'alloy_password'")
            print("✓ User created")
        else:
            print("✓ User 'alloy_user' already exists")
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname='alloy_db'")
        db_exists = cursor.fetchone()
        
        if not db_exists:
            print("Creating database 'alloy_db'...")
            cursor.execute("CREATE DATABASE alloy_db OWNER alloy_user")
            print("✓ Database created")
        else:
            print("✓ Database 'alloy_db' already exists")
        
        cursor.close()
        conn.close()
        
        # Connect to the new database to set up permissions
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user=pg_user,
            password=pg_password,
            database="alloy_db"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        print("Setting up permissions...")
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE alloy_db TO alloy_user")
        cursor.execute("GRANT ALL ON SCHEMA public TO alloy_user")
        cursor.execute("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO alloy_user")
        cursor.execute("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO alloy_user")
        
        cursor.close()
        conn.close()
        
        print("\n[SUCCESS] Database setup complete!")
        print("\nDatabase Details:")
        print("  Database: alloy_db")
        print("  User: alloy_user")
        print("  Password: alloy_password")
        print("  Host: localhost")
        print("  Port: 5432")
        print("\nConnection String for backend/.env:")
        print("  POSTGRES_DATABASE_URL=postgresql+asyncpg://alloy_user:alloy_password@localhost:5432/alloy_db")
        print("\nThe application will automatically create tables on first run.")
        
    except psycopg2.Error as e:
        print(f"\n[ERROR] {e}")
        print("\nTroubleshooting:")
        print("1. Make sure PostgreSQL is running")
        print("2. Check if the password is correct")
        print("3. Make sure PostgreSQL is accepting connections on localhost:5432")
        return False
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("DealWitIt Database Setup")
    print("=" * 60)
    print()
    create_database()

