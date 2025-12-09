# Weather Analytics DBT Project

## 📊 Project Overview

This DBT project transforms raw weather data from the OpenWeatherMap API into analytics-ready tables for business intelligence and data analysis.

## 🏗️ Architecture

```
Raw Data (BigQuery staging schema)
    ↓
Staging Models (stg_*)
    ↓
Intermediate Models (int_*)
    ↓
Marts (fct_*, agg_*)
    ↓
Analytics & Dashboards
```

## 📁 Project Structure

```
dbt_project/
├── models/
│   ├── staging/              # Raw data cleanup
│   │   ├── stg_weather_observations.sql
│   │   └── schema.yml
│   ├── intermediate/         # Business logic transformations
│   │   └── int_weather_metrics.sql
│   └── marts/               # Analytics-ready tables
│       ├── core/            # Core fact tables
│       │   ├── fct_weather_current.sql
│       │   └── fct_weather_history.sql
│       └── aggregates/      # Aggregated views
│           ├── agg_weather_daily.sql
│           └── agg_city_summary.sql
├── macros/                  # Custom SQL functions
├── tests/                   # Data quality tests
├── seeds/                   # Reference data
├── dbt_project.yml         # Project configuration
└── profiles.yml            # Connection settings
```

## 🎯 Data Models

### Staging Layer

#### `stg_weather_observations`
- **Purpose**: Clean and standardize raw weather data
- **Materialization**: View
- **Key Transformations**:
  - Generate unique observation IDs
  - Convert temperatures (Celsius ↔ Fahrenheit)
  - Convert wind speed (m/s ↔ km/h)
  - Standardize city names
  - Add freshness flags

### Intermediate Layer

#### `int_weather_metrics`
- **Purpose**: Calculate derived metrics and categorizations
- **Materialization**: View
- **Key Transformations**:
  - Temperature categories (Freezing, Cold, Cool, Comfortable, Warm, Hot)
  - Humidity categories (Dry, Comfortable, Humid)
  - Wind categories (Calm, Light, Moderate, Strong, Gale)
  - Visibility categories (Poor, Moderate, Good, Excellent)
  - Comfort score (0-100)
  - Heat index calculation

### Marts Layer

#### Core Models

**`fct_weather_current`**
- **Purpose**: Current weather conditions for each city
- **Materialization**: Table
- **Partitioning**: By observation_timestamp (daily)
- **Clustering**: By city_name
- **Use Cases**: Real-time dashboards, current conditions

**`fct_weather_history`**
- **Purpose**: Historical weather observations
- **Materialization**: Incremental
- **Partitioning**: By observation_timestamp (daily)
- **Clustering**: By city_name, observation_timestamp
- **Use Cases**: Trend analysis, historical comparisons

#### Aggregate Models

**`agg_weather_daily`**
- **Purpose**: Daily statistics per city
- **Materialization**: Table
- **Partitioning**: By observation_date (monthly)
- **Key Metrics**:
  - Average/min/max temperature
  - Average humidity, pressure, wind
  - Dominant weather condition
  - Data quality indicators

**`agg_city_summary`**
- **Purpose**: Overall city statistics
- **Materialization**: Table
- **Key Metrics**:
  - All-time temperature ranges
  - Most common weather patterns
  - Average comfort scores
  - Data coverage statistics

## 🚀 Getting Started

### 1. Install DBT

```bash
pip install dbt-core dbt-bigquery
```

### 2. Install Dependencies

```bash
cd dbt_project
dbt deps
```

### 3. Configure Profile

Edit `profiles.yml` or set environment variables:

```bash
export GCP_PROJECT_ID=your-project-id
export BQ_ANALYTICS_DATASET=analytics
export GCP_LOCATION=US
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
```

### 4. Test Connection

```bash
dbt debug
```

### 5. Run Models

```bash
# Run all models
dbt run

# Run specific model
dbt run --models stg_weather_observations

# Run by tag
dbt run --models tag:staging
dbt run --models tag:marts
```

## 🧪 Testing

```bash
# Run all tests
dbt test

# Test specific model
dbt test --models stg_weather_observations

# Test sources
dbt test --models source:raw_data
```

## 📚 Documentation

```bash
# Generate documentation
dbt docs generate

# Serve documentation site
dbt docs serve
```

Access at: http://localhost:8080

## 🔄 Incremental Models

`fct_weather_history` is incremental. To do a full refresh:

```bash
dbt run --models fct_weather_history --full-refresh
```

## 🎨 Materialization Strategy

| Layer | Materialization | Reason |
|-------|----------------|--------|
| Staging | View | Lightweight, always fresh |
| Intermediate | View | Fast transformations, no duplication |
| Marts (Core) | Table | Fast queries for end users |
| Marts (History) | Incremental | Efficient for large datasets |
| Marts (Aggregates) | Table | Pre-aggregated for speed |

## 📊 Sample Queries

### Current Weather

```sql
SELECT 
    city_name,
    temperature_celsius,
    weather_condition,
    comfort_score
FROM analytics.fct_weather_current
ORDER BY comfort_score DESC;
```

### Daily Trends

```sql
SELECT 
    observation_date,
    city_name,
    avg_temperature_celsius,
    dominant_weather_condition
FROM analytics.agg_weather_daily
WHERE city_name = 'NEW YORK'
ORDER BY observation_date DESC
LIMIT 7;
```

### City Comparison

```sql
SELECT 
    city_name,
    avg_temperature_celsius,
    avg_comfort_score,
    most_common_weather
FROM analytics.agg_city_summary
ORDER BY avg_comfort_score DESC;
```

## 🏷️ Tags

Use tags to run related models:

```bash
dbt run --models tag:staging    # Run all staging models
dbt run --models tag:marts      # Run all mart models
dbt run --models tag:weather    # Run weather-related models
```

## 🎯 Best Practices

1. **Always run staging first**: `dbt run --models tag:staging`
2. **Test after major changes**: `dbt test`
3. **Document new models**: Add descriptions in schema.yml
4. **Use incremental wisely**: Only for large fact tables
5. **Monitor performance**: Use BigQuery console

## 🐛 Troubleshooting

### Models not running
```bash
dbt debug  # Check connection
dbt ls     # List all models
```

### Test failures
```bash
dbt test --select test_name  # Run specific test
dbt test --store-failures     # Store failed rows
```

### Schema not found
```bash
# Ensure datasets exist in BigQuery
# Check profiles.yml configuration
```

## 📈 Performance Tips

1. **Use partitioning**: All fact tables are partitioned
2. **Use clustering**: Added on frequently filtered columns
3. **Incremental models**: For large historical data
4. **Limit in dev**: `dbt run --models +model_name --limit 1000`

## 🔗 Integration with Airflow

This DBT project is designed to run as part of the Airflow pipeline:

```python
# In Airflow DAG
dbt_run = BashOperator(
    task_id='dbt_run',
    bash_command='cd /path/to/dbt_project && dbt run'
)
```

## 📝 Version History

- v1.0.0 - Initial release
  - Staging, intermediate, and mart models
  - Daily aggregations
  - Current weather facts
  - Incremental history table

## 🤝 Contributing

When adding new models:
1. Follow the three-layer architecture
2. Add tests in schema.yml
3. Document all columns
4. Use appropriate materialization
5. Add relevant tags

## 📧 Contact

For questions or issues with this DBT project, refer to the main project README.

