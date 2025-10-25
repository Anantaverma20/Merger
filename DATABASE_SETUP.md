# Database Setup Instructions

## Quick Setup

You need to create the PostgreSQL database before running the application. Here are your options:

### Option 1: Using pgAdmin (Easiest)

1. Open pgAdmin
2. Connect to your PostgreSQL server
3. Right-click on "Databases" → "Create" → "Database"
   - Database name: `alloy_db`
   - Owner: `postgres` (or create a new user first)
4. Right-click on "Login/Group Roles" → "Create" → "Login/Group Role"
   - Name: `alloy_user`
   - Password: `alloy_password` (set in "Definition" tab)
   - Privileges: Check "Can login?" (in "Privileges" tab)
5. Right-click on `alloy_db` → "Properties" → "Security" tab
   - Add `alloy_user` with ALL privileges

### Option 2: Using SQL Commands

If you have access to psql or any SQL client, run:

```sql
CREATE USER alloy_user WITH PASSWORD 'alloy_password';
CREATE DATABASE alloy_db OWNER alloy_user;
GRANT ALL PRIVILEGES ON DATABASE alloy_db TO alloy_user;

-- Connect to alloy_db database, then run:
GRANT ALL ON SCHEMA public TO alloy_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO alloy_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO alloy_user;
```

### Option 3: Simplest (if you have superuser access)

Just create a database named `alloy_db` and the application will handle the rest if you update the `.env` file to use your superuser credentials.

## Verify Setup

After creating the database, make sure your `backend/.env` file contains:

```env
POSTGRES_DATABASE_URL=postgresql+asyncpg://alloy_user:alloy_password@localhost:5432/alloy_db
```

Or if using your existing PostgreSQL user:
```env
POSTGRES_DATABASE_URL=postgresql+asyncpg://YOUR_USER:YOUR_PASSWORD@localhost:5432/alloy_db
```

## Next Steps

Once the database is created, start the backend server:
```bash
cd backend
python -m uvicorn src.main:app --reload
```

The application will automatically create all necessary tables on first run.

