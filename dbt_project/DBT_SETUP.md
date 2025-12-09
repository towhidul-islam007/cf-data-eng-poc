# 🎨 DBT Setup Guide for Demo

## Quick Start with Docker

### 1. Add DBT to Docker Compose

The DBT project is already included in your Docker setup! It will be mounted at `/opt/airflow/dbt_project`.

### 2. Install DBT Dependencies

```bash
# Execute in the Airflow container
docker-compose exec airflow-webserver bash

# Inside container:
cd /opt/airflow/dbt_project
dbt deps  # Install dbt_utils and dbt_expectations packages
```

### 3. Initialize DBT Project

```bash
# Still inside container
dbt debug  # Test connection to BigQuery
```

Expected output:
```
All checks passed!
```

### 4. Run DBT Models

```bash
# Run all models
dbt run

# Or run specific layers
dbt run --models tag:staging
dbt run --models tag:intermediate  
dbt run --models tag:marts
```

### 5. Run Tests

```bash
dbt test
```

### 6. Generate Documentation

```bash
dbt docs generate
dbt docs serve --port 8081
```

Access at: http://localhost:8081

## Integration with Airflow DAG

Your `weather_pipeline_dag.py` already has DBT tasks configured:

```python
with TaskGroup('dbt_transformations', dag=dag) as dbt_group:
    dbt_deps = BashOperator(
        task_id='dbt_deps',
        bash_command='cd /opt/airflow/dbt_project && dbt deps',
    )
    
    dbt_run = BashOperator(
        task_id='dbt_run',
        bash_command='cd /opt/airflow/dbt_project && dbt run',
    )
    
    dbt_test = BashOperator(
        task_id='dbt_test',
        bash_command='cd /opt/airflow/dbt_project && dbt test',
    )
    
    dbt_deps >> dbt_run >> dbt_test
```

Update the path if needed:

```python
bash_command='cd /opt/airflow/dbt_project && dbt run',
```

## DBT Project Structure

```
dbt_project/
├── dbt_project.yml           # Project configuration
├── profiles.yml              # BigQuery connection
├── packages.yml              # Dependencies
├── models/
│   ├── staging/             # Layer 1: Clean raw data
│   │   ├── stg_weather_observations.sql
│   │   └── schema.yml
│   ├── intermediate/        # Layer 2: Business logic
│   │   └── int_weather_metrics.sql
│   └── marts/              # Layer 3: Analytics tables
│       ├── core/
│       │   ├── fct_weather_current.sql
│       │   └── fct_weather_history.sql
│       └── aggregates/
│           ├── agg_weather_daily.sql
│           └── agg_city_summary.sql
└── macros/                 # Custom functions
```

## Data Flow

```
Raw BigQuery Table (staging.raw_weather_data)
    ↓
[DBT Staging Layer]
stg_weather_observations (view)
    ↓
[DBT Intermediate Layer]
int_weather_metrics (view)
    ↓
[DBT Marts Layer]
├── fct_weather_current (table)
├── fct_weather_history (incremental table)
├── agg_weather_daily (table)
└── agg_city_summary (table)
```

## What Each Model Does

### Staging: `stg_weather_observations`
- Cleans raw data
- Converts units (Celsius ↔ Fahrenheit, m/s ↔ km/h)
- Standardizes column names
- Adds unique IDs
- Filters out invalid data

### Intermediate: `int_weather_metrics`
- Calculates temperature categories
- Computes comfort scores
- Categorizes weather conditions
- Adds wind direction (N, NE, E, etc.)
- Visibility categories

### Marts - Core Facts:

**`fct_weather_current`**
- Latest weather for each city
- Partitioned by day
- Fast queries for dashboards

**`fct_weather_history`**
- All historical observations
- Incremental updates
- Efficient for large datasets

### Marts - Aggregates:

**`agg_weather_daily`**
- Daily statistics per city
- Min/max/avg temperature
- Weather patterns
- Data quality metrics

**`agg_city_summary`**
- Overall city statistics
- All-time records
- Average conditions
- Data coverage

## Running DBT for Demo

### Before Demo

```bash
# Test everything works
docker-compose exec airflow-webserver bash -c "
cd /opt/airflow/dbt_project && 
dbt deps && 
dbt debug && 
dbt run --models tag:staging
"
```

### During Demo

1. **Show DBT Project Structure**
   ```bash
   docker-compose exec airflow-webserver ls -la /opt/airflow/dbt_project/models
   ```

2. **Run DBT in Airflow**
   - Trigger `weather_data_pipeline` DAG
   - Show DBT tasks executing
   - View logs

3. **Show Results in BigQuery**
   ```sql
   SELECT * FROM analytics.fct_weather_current LIMIT 10;
   SELECT * FROM analytics.agg_city_summary;
   ```

4. **Show DBT Documentation**
   ```bash
   docker-compose exec airflow-webserver bash -c "
   cd /opt/airflow/dbt_project && 
   dbt docs generate &&
   echo 'Docs generated! Run: dbt docs serve --port 8081'
   "
   ```

## Common DBT Commands

```bash
# List all models
dbt ls

# Run specific model
dbt run --models stg_weather_observations

# Run model and all downstream
dbt run --models stg_weather_observations+

# Run model and all upstream
dbt run --models +fct_weather_current

# Full refresh incremental model
dbt run --models fct_weather_history --full-refresh

# Run and test
dbt build  # Runs models and tests together

# Compile without running
dbt compile --models fct_weather_current

# Show compiled SQL
dbt show --models stg_weather_observations
```

## Testing

```bash
# Run all tests
dbt test

# Test specific model
dbt test --models stg_weather_observations

# Test with failures stored
dbt test --store-failures

# Test sources
dbt test --models source:raw_data
```

## Troubleshooting

### Connection Issues

```bash
# Debug connection
dbt debug

# Check environment variables
echo $GCP_PROJECT_ID
echo $GOOGLE_APPLICATION_CREDENTIALS
```

### Models Not Found

```bash
# List all models
dbt ls

# Check DAG
dbt compile
```

### BigQuery Permissions

Ensure service account has:
- BigQuery Data Editor
- BigQuery Job User

### Incremental Model Issues

```bash
# Force full refresh
dbt run --models fct_weather_history --full-refresh
```

## Demo Talking Points

### Why DBT?

1. **SQL-Based**: Analysts can write transformations
2. **Version Controlled**: All code in Git
3. **Testable**: Built-in data quality tests
4. **Documented**: Auto-generated documentation
5. **Modular**: Reusable models and macros
6. **Incremental**: Efficient for large data

### Key Features to Show

1. **Jinja templating** in SQL
2. **Refs** for model dependencies
3. **Tests** in schema.yml
4. **Materialization strategies** (view, table, incremental)
5. **Partitioning and clustering** for BigQuery
6. **Documentation** with descriptions

## Sample Queries for Demo

### Show Staging Results

```sql
SELECT * 
FROM staging.stg_weather_observations 
WHERE is_current = true
LIMIT 5;
```

### Show Metrics

```sql
SELECT 
    city_name,
    temperature_celsius,
    temperature_category,
    comfort_score,
    weather_condition
FROM intermediate.int_weather_metrics
WHERE is_current = true;
```

### Show Current Weather

```sql
SELECT 
    city_name,
    temperature_celsius,
    temperature_fahrenheit,
    weather_condition,
    comfort_score
FROM analytics.fct_weather_current
ORDER BY comfort_score DESC;
```

### Show Daily Aggregates

```sql
SELECT 
    observation_date,
    city_name,
    avg_temperature_celsius,
    min_temperature_celsius,
    max_temperature_celsius,
    dominant_weather_condition
FROM analytics.agg_weather_daily
WHERE city_name = 'NEW YORK'
ORDER BY observation_date DESC
LIMIT 7;
```

## Next Steps

1. **Add more models** for specific use cases
2. **Create snapshots** for slowly changing dimensions
3. **Add macros** for reusable logic
4. **Integrate with BI tools** (Looker, Tableau)
5. **Set up CI/CD** for DBT deployments

---

**Your DBT project is ready for the demo!** 🎨✨

