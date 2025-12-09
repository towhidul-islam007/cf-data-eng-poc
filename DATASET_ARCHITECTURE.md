# 📊 Dataset Architecture

## Clear Separation of Datasets

Your pipeline now uses **4 distinct BigQuery datasets**, each with a clear purpose:

```
┌─────────────────────────────────────────────────────────────┐
│  RAW Dataset (raw)                                           │
│  Owner: Airflow/Python                                       │
│  Purpose: Landing zone for untransformed data               │
│  Tables: raw_weather_data                                    │
│  Transformations: NONE - exact copy from source             │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  STAGING Dataset (staging)                                   │
│  Owner: DBT                                                  │
│  Purpose: Cleaned & standardized data                       │
│  Tables: stg_weather_observations                           │
│  Transformations: Cleaning, unit conversions, deduplication │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  INTERMEDIATE Dataset (intermediate)                         │
│  Owner: DBT                                                  │
│  Purpose: Business logic & derived metrics                  │
│  Tables: int_weather_metrics                                │
│  Transformations: Categories, scores, calculations          │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  ANALYTICS Dataset (analytics)                               │
│  Owner: DBT                                                  │
│  Purpose: Business-ready tables for analysis                │
│  Tables: fct_*, agg_*                                       │
│  Transformations: Aggregations, mart tables                 │
└─────────────────────────────────────────────────────────────┘
```

## Dataset Details

### 1. `raw` - Landing Zone
**Created by**: Airflow Python script  
**Purpose**: Store exact copy of source data  
**Access**: Read-only for DBT, Write for Airflow  

**Tables**:
- `raw_weather_data` - Untransformed API data

**Why separate?**
- Immutable audit trail
- Can reprocess without re-extracting
- Clear ownership (Airflow owns this)

### 2. `staging` - DBT Staging Layer
**Created by**: DBT  
**Purpose**: Clean and standardize  
**Access**: Managed by DBT  

**Tables**:
- `stg_weather_observations` - Cleaned weather data

**Transformations**:
- Unit conversions (Celsius ↔ Fahrenheit)
- Standardized column names
- Data type conversions
- Deduplication
- Basic quality filters

### 3. `intermediate` - DBT Intermediate Layer
**Created by**: DBT  
**Purpose**: Business logic  
**Access**: Managed by DBT  

**Tables**:
- `int_weather_metrics` - Enhanced with business rules

**Transformations**:
- Temperature categories (Hot, Warm, Cool, etc.)
- Comfort scores
- Wind categories
- Derived metrics

### 4. `analytics` - DBT Analytics Layer
**Created by**: DBT  
**Purpose**: End-user analytics  
**Access**: Read for BI tools, Write for DBT  

**Tables**:
- `fct_weather_current` - Current conditions
- `fct_weather_history` - Historical facts
- `agg_weather_daily` - Daily aggregates
- `agg_city_summary` - City summaries

**Transformations**:
- Aggregations
- Incremental updates
- Optimized for queries

## Data Flow

```
API Call
   ↓
Python Extractor
   ↓
raw.raw_weather_data (Airflow writes here)
   ↓
DBT reads from raw.*
   ↓
staging.stg_weather_observations (DBT creates this)
   ↓
intermediate.int_weather_metrics (DBT creates this)
   ↓
analytics.fct_* / agg_* (DBT creates these)
   ↓
Dashboards & Reports
```

## Why This Is NOT Redundant

### Question: "Why not just load directly to staging?"

**Answer**: Different purposes!

| Aspect | raw.raw_weather_data | staging.stg_weather_observations |
|--------|---------------------|----------------------------------|
| **Owner** | Airflow | DBT |
| **Purpose** | Landing zone | Cleaned data |
| **Transformations** | None | Many |
| **Can delete?** | No (audit) | Yes (rebuild from raw) |
| **Changes** | Only when source changes | Changes with business rules |
| **Who reads?** | Only DBT | Analysts, other models |

### Real-World Example

```sql
-- Raw table (exactly as received from API)
SELECT * FROM raw.raw_weather_data LIMIT 1;
-- Result:
-- city_name: "new york"  (lowercase, as received)
-- temperature: 12.5      (Celsius only)
-- timestamp: "2024-12-09T10:00:00"  (string)

-- Staging table (cleaned & standardized)
SELECT * FROM staging.stg_weather_observations LIMIT 1;
-- Result:
-- city_name: "NEW YORK"  (standardized to uppercase)
-- temperature_celsius: 12.5
-- temperature_fahrenheit: 54.5  (converted)
-- observation_timestamp: 2024-12-09 10:00:00 UTC  (timestamp type)
-- is_current: true  (derived flag)
```

## Benefits of This Architecture

### 1. **Auditability**
```sql
-- Compare what came in vs what went out
SELECT 
    COUNT(*) as raw_count 
FROM raw.raw_weather_data 
WHERE DATE(extracted_at) = CURRENT_DATE();  -- 100 rows

SELECT 
    COUNT(*) as staging_count 
FROM staging.stg_weather_observations 
WHERE DATE(extracted_timestamp) = CURRENT_DATE();  -- 95 rows

-- You filtered 5 bad records, can audit why
```

### 2. **Reprocessing**
```sql
-- Made a mistake in DBT transformation?
-- Just re-run DBT, no need to re-extract from API!
dbt run --full-refresh
```

### 3. **Multiple Views**
```sql
-- Can create different staging views from same raw
CREATE VIEW staging.stg_weather_current AS
SELECT * FROM raw.raw_weather_data WHERE is_current;

CREATE VIEW staging.stg_weather_historical AS  
SELECT * FROM raw.raw_weather_data WHERE NOT is_current;
```

### 4. **Clear Ownership**
- **Data Engineers** manage `raw.*` (Airflow)
- **Analytics Engineers** manage `staging.*`, `intermediate.*`, `analytics.*` (DBT)
- No confusion about who owns what

## Configuration

### Environment Variables

```bash
# .env file
BQ_RAW_DATASET=raw
BQ_STAGING_DATASET=staging
BQ_INTERMEDIATE_DATASET=intermediate
BQ_ANALYTICS_DATASET=analytics
```

### DBT Configuration

```yaml
# dbt_project.yml
models:
  weather_analytics:
    staging:
      +schema: staging
    intermediate:
      +schema: intermediate
    marts:
      +schema: analytics
```

## Best Practices

### DO ✅
- Keep raw data immutable
- Only load to `raw` from Airflow
- Only transform in DBT
- Use clear naming (raw, staging, intermediate, analytics)
- Document the purpose of each layer

### DON'T ❌
- Transform data before loading to `raw`
- Write to `raw` from DBT
- Delete from `raw` (keep for audit)
- Mix transformed and untransformed data in same dataset
- Skip the raw layer

### Talking Points

**"We have 4 distinct datasets, each with a clear purpose:"**

1. **`raw`** - "This is our landing zone. Airflow dumps data here exactly as it comes from the API. No transformations."

2. **`staging`** - "DBT reads from raw and creates cleaned, standardized tables here. This is where we fix data types, convert units, and standardize names."

3. **`intermediate`** - "Business logic lives here. We calculate metrics, categorize data, and add derived fields."

4. **`analytics`** - "These are the tables our analysts and dashboards use. Aggregated, optimized, ready to query."

**"Why not just one dataset?"**

"Great question! Separation gives us:
- **Audit trail** - can always see what came in vs what went out
- **Reprocessing** - don't need to call the API again if we change transformation logic  
- **Clear ownership** - Airflow owns raw, DBT owns everything else
- **Flexibility** - can create multiple staging views from same raw data"

## Summary

```
raw          → Airflow writes, DBT reads  → Untransformed landing
staging      → DBT writes, DBT reads      → Cleaned & standardized
intermediate → DBT writes, DBT reads      → Business logic
analytics    → DBT writes, Users read     → Analytics-ready
```

