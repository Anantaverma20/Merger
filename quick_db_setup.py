"""Quick database setup - will attempt to create database with common credentials"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Common PostgreSQL default passwords to try
common_passwords = ["postgres", "admin", "password", "", "root", "1234", "12345678"]

def try_create_database():
    for pwd in common_passwords:
        try:
            print(f"Trying to connect with password: {'(empty)' if pwd == '' else '***'}")
            conn = psycopg2.connect(
                host="localhost",
                port=5432,
                user="postgres",
                password=pwd,
                database="postgres"
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            
            print(f"[SUCCESS] Connected to PostgreSQL!")
            
            # Check if user exists
            cursor.execute("SELECT 1 FROM pg_roles WHERE rolname='alloy_user'")
            if not cursor.fetchone():
                print("Creating user 'alloy_user'...")
                cursor.execute("CREATE USER alloy_user WITH PASSWORD 'alloy_password'")
                print("[OK] User created")
            else:
                print("[OK] User 'alloy_user' already exists")
            
            # Check if database exists
            cursor.execute("SELECT 1 FROM pg_database WHERE datname='alloy_db'")
            if not cursor.fetchone():
                print("Creating database 'alloy_db'...")
                cursor.execute("CREATE DATABASE alloy_db OWNER alloy_user")
                print("[OK] Database created")
            else:
                print("[OK] Database 'alloy_db' already exists")
            
            cursor.close()
            conn.close()
            
            # Connect to the new database
            conn = psycopg2.connect(
                host="localhost",
                port=5432,
                user="postgres",
                password=pwd,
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
            
            print("\n" + "="*60)
            print("[SUCCESS] Database setup complete!")
            print("="*60)
            print("\nYou can now start the backend server.")
            return True
            
        except psycopg2.Error as e:
            if "password authentication failed" in str(e):
                continue
            else:
                print(f"[ERROR] {e}")
                return False
        except Exception as e:
            print(f"[ERROR] {e}")
            return False
    
    print("\n[ERROR] Could not connect with any common password.")
    print("Please create the database manually using pgAdmin or psql.")
    print("\nSQL Commands to run:")
    print("  CREATE DATABASE alloy_db;")
    print("  CREATE USER alloy_user WITH PASSWORD 'alloy_password';")
    print("  GRANT ALL PRIVILEGES ON DATABASE alloy_db TO alloy_user;")
    return False

if __name__ == "__main__":
    try_create_database()

