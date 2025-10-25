-- DealWitIt Database Setup Script
-- Run this script as a PostgreSQL superuser (e.g., postgres user)

-- Create the database
CREATE DATABASE alloy_db;

-- Create the user
CREATE USER alloy_user WITH PASSWORD 'alloy_password';

-- Grant all privileges on the database to the user
GRANT ALL PRIVILEGES ON DATABASE alloy_db TO alloy_user;

-- Connect to the database and grant schema privileges
\c alloy_db

-- Grant usage on schema
GRANT ALL ON SCHEMA public TO alloy_user;

-- Grant privileges on all tables in the schema (for future tables)
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO alloy_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO alloy_user;

-- Note: The application will automatically create the tables on first run

