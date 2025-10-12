# 💾 Database Persistence & History

## ✅ YES - Database is Fully Persistent!

**All reports are saved permanently** and will survive application restarts, server reboots, and any downtime.

## 🗄️ Database Structure

Your PostgreSQL database has **5 persistent tables**:

```sql
Schema |      Name          | Purpose
-------+-------------------+------------------------------------------
public | report            | Main reports (title, brands, status)
public | reportanalysis    | Detailed analysis data
public | cultureclash      | Culture clash findings
public | untappedgrowth    | Growth opportunities identified
public | user              | User table (not used, kept for compatibility)
```

## 📊 What Gets Saved

### For Every Report Created:

**1. Report Metadata**
- Report ID (UUID)
- Title
- Acquirer brand name
- Target brand name
- Status (DRAFT, PENDING, COMPLETED, FAILED)
- Created timestamp
- Updated timestamp
- Any file context uploaded

**2. Analysis Results**
- Cultural compatibility score
- Affinity overlap score
- Brand archetype summary
- Corporate ethos analysis
- Strategic recommendations
- Financial synthesis
- Persona expansion data
- All source URLs used

**3. Detailed Findings**
- Culture clashes (topic, description, severity)
- Untapped growth opportunities
- Impact scores

## 🔍 View Your Report History

### Check Total Reports
```bash
psql postgresql://postgres:postgres@localhost:5432/postgres -c "
  SELECT COUNT(*) as total_reports FROM report WHERE status = 'COMPLETED';
"
```

### List All Reports
```bash
psql postgresql://postgres:postgres@localhost:5432/postgres -c "
  SELECT 
    id,
    title,
    acquirer_brand,
    target_brand,
    status,
    created_at
  FROM report
  ORDER BY created_at DESC
  LIMIT 10;
"
```

### View Reports with Scores
```bash
psql postgresql://postgres:postgres@localhost:5432/postgres -c "
  SELECT 
    r.title,
    r.acquirer_brand,
    r.target_brand,
    ra.cultural_compatibility_score,
    ra.affinity_overlap_score,
    r.created_at
  FROM report r
  JOIN reportanalysis ra ON r.id = ra.report_id
  WHERE r.status = 'COMPLETED'
  ORDER BY r.created_at DESC;
"
```

### Count Reports by Status
```bash
psql postgresql://postgres:postgres@localhost:5432/postgres -c "
  SELECT 
    status,
    COUNT(*) as count
  FROM report
  GROUP BY status
  ORDER BY count DESC;
"
```

## 📈 Data Persistence Details

### Where Data is Stored

**PostgreSQL Data Directory:**
- Mac: `/usr/local/var/postgresql@14/` or `/usr/local/var/postgres/`
- Linux: `/var/lib/postgresql/data/`
- Docker: Volume mount

**Database Name:** `postgres`  
**Schema:** `public`

### Backup Location

Your data is stored on disk and persists across:
- ✅ Application restarts
- ✅ Server reboots
- ✅ PostgreSQL restarts
- ✅ System updates

### Data Retention

**By default, ALL reports are kept forever** unless:
- Manually deleted via API: `DELETE /api/v1/reports/{id}`
- Manually deleted via database
- PostgreSQL data directory is removed

## 💾 Backup Your Reports

### Simple Backup (All Data)
```bash
# Backup entire database
pg_dump -U postgres -d postgres > dealwitit_backup_$(date +%Y%m%d).sql

# Restore from backup
psql -U postgres -d postgres < dealwitit_backup_20250112.sql
```

### Backup Just Reports
```bash
# Backup report tables only
pg_dump -U postgres -d postgres \
  -t report \
  -t reportanalysis \
  -t cultureclash \
  -t untappedgrowth \
  > reports_backup_$(date +%Y%m%d).sql
```

### Export to CSV
```bash
# Export all completed reports to CSV
psql -U postgres -d postgres -c "
  COPY (
    SELECT 
      r.id,
      r.title,
      r.acquirer_brand,
      r.target_brand,
      ra.cultural_compatibility_score,
      r.created_at
    FROM report r
    LEFT JOIN reportanalysis ra ON r.id = ra.report_id
    WHERE r.status = 'COMPLETED'
  ) TO STDOUT WITH CSV HEADER
" > reports_export.csv
```

## 🔄 Database Migrations

The database schema is managed by SQLModel and migrations are automatic on startup.

**Tables are created automatically** when you first run the application.

**Schema changes are preserved** - your data won't be lost during updates.

## 📊 Monitoring Report Storage

### Check Database Size
```bash
psql -U postgres -d postgres -c "
  SELECT 
    pg_size_pretty(pg_database_size('postgres')) as database_size;
"
```

### Check Table Sizes
```bash
psql -U postgres -d postgres -c "
  SELECT 
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
  FROM pg_tables
  WHERE schemaname = 'public'
  ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
"
```

### Storage Growth Over Time
```bash
psql -U postgres -d postgres -c "
  SELECT 
    DATE(created_at) as date,
    COUNT(*) as reports_created
  FROM report
  GROUP BY DATE(created_at)
  ORDER BY date DESC;
"
```

## 🗑️ Managing Storage

### Delete Old Draft Reports
```bash
psql -U postgres -d postgres -c "
  DELETE FROM report 
  WHERE status = 'DRAFT' 
  AND created_at < NOW() - INTERVAL '7 days';
"
```

### Delete Failed Reports
```bash
psql -U postgres -d postgres -c "
  DELETE FROM report 
  WHERE status = 'FAILED'
  AND created_at < NOW() - INTERVAL '30 days';
"
```

### Archive Old Reports
```bash
# Create archive table
psql -U postgres -d postgres -c "
  CREATE TABLE IF NOT EXISTS report_archive AS 
  SELECT * FROM report WHERE 1=0;
  
  INSERT INTO report_archive
  SELECT * FROM report
  WHERE created_at < NOW() - INTERVAL '1 year';
"
```

## 🔒 Data Integrity

### Foreign Key Constraints
All relationships are maintained:
- `reportanalysis.report_id` → `report.id`
- `cultureclash.report_id` → `report.id`
- `untappedgrowth.report_id` → `report.id`

### Cascade Deletes
When you delete a report, **all related data is automatically deleted**:
- Analysis data
- Culture clashes
- Growth opportunities

## 📱 Accessing Data via API

### List All Reports
```bash
curl http://localhost:8000/api/v1/reports | jq
```

### Get Specific Report
```bash
curl http://localhost:8000/api/v1/reports/{report-id} | jq
```

### Export as JSON
```bash
curl http://localhost:8000/api/v1/reports > all_reports.json
```

## 🎯 Summary

**Your database is:**
- ✅ **Fully Persistent** - Data saved to disk
- ✅ **Always Available** - Survives restarts
- ✅ **Complete History** - All reports saved
- ✅ **Backed Up** - Easy to backup/restore
- ✅ **Query-able** - Full SQL access
- ✅ **Exportable** - CSV, JSON, SQL dumps

**Current Status:**
- Database: `postgres` on `localhost:5432`
- Tables: 5 (all persistent)
- Reports: 0 (start generating to build history!)
- Storage: Unlimited (until disk is full)

**To verify persistence yourself:**
1. Generate a report
2. Stop the application (`Ctrl+C`)
3. Restart (`./run.sh`)
4. Visit reports page
5. Your report is still there! ✨

---

**Your data is safe and persistent forever!** 💾
