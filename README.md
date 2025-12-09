# From Zero to Data Engineer: Build Your First Data Pipeline

A comprehensive demo project showcasing a modern data engineering pipeline using **Python**, **Apache Airflow**, **DBT**, and **Google BigQuery**.

## ⚡ Quick Start (TL;DR)

```bash
# 1. Install Docker Desktop (if not installed)

# 2. Start the pipeline
docker-compose up -d

# 3. Wait 90 seconds, then open: http://localhost:8080
#    Login: admin / admin

# 4. Trigger a DAG and watch it run!
```

## 🎯 Project Overview

This project demonstrates a complete end-to-end data pipeline that:

1. **Extracts** weather data from an API (with mock data fallback)
2. **Loads** raw data to BigQuery `raw` dataset
3. **Transforms** data using DBT (`staging` → `intermediate` → `analytics`)
4. **Orchestrates** everything with Apache Airflow (Docker Compose)
5. **Validates** data quality at every step

**Tech Stack:** Python | Airflow | DBT | BigQuery | Docker | PostgreSQL

## 📁 Project Structure

```
cf-data-eng-poc/
├── docker-compose.yml             # Docker services configuration
├── Dockerfile                     # Custom Airflow image
├── .env                           # Environment variables (create from .env.example)
├── requirements-docker.txt        # Python dependencies
│
├── src/                           # Source code (mounted to container)
│   ├── dags/                      # Airflow DAG definitions
│   │   ├── weather_pipeline_dag.py
│   │   └── simple_demo_dag.py
│   ├── extractors/                # Data extraction modules
│   │   ├── base_extractor.py
│   │   ├── weather_extractor.py
│   │   └── csv_extractor.py
│   ├── loaders/                   # Data loading modules
│   │   └── bigquery_loader.py
│   └── config.py                  # Configuration
│
├── dbt_project/                   # DBT transformations
│   ├── models/
│   │   ├── staging/               # Cleaned data
│   │   ├── intermediate/          # Business logic
│   │   └── marts/                 # Analytics tables
│   ├── dbt_project.yml
│   └── profiles.yml
│
├── data/                          # Local data storage
│   ├── raw/
│   └── processed/
│
├── airflow/                       # Airflow metadata (auto-created)
│   ├── logs/
│   └── plugins/
│
└── docs/                          # Documentation
    ├── COMPLETE_DEMO_GUIDE.md
    ├── DATASET_ARCHITECTURE.md
    └── README.md (this file)
```

## 🚀 Quick Start with Docker

This project uses **Docker Compose** for easy setup and deployment.

### Prerequisites

- **Docker Desktop** installed and running
  - Download: https://www.docker.com/products/docker-desktop
  - Minimum: 4GB RAM, 2 CPUs allocated to Docker
- **Google Cloud Platform** account (for BigQuery)
- **Service Account Key** for BigQuery access

### Setup Steps

#### 1. Clone and Configure

```bash
# Navigate to project directory
cd /Users/towhidul/work/cf-data-eng-poc

# Copy environment template (if not exists)
cp .env.example .env

# Edit .env with your settings
nano .env
```

**Required environment variables:**
```bash
GCP_PROJECT_ID=your-project-id
BQ_RAW_DATASET=raw
BQ_STAGING_DATASET=staging
BQ_INTERMEDIATE_DATASET=intermediate
BQ_ANALYTICS_DATASET=analytics
GOOGLE_APPLICATION_CREDENTIALS=./your-service-account-key.json
```

#### 2. Add Google Cloud Credentials

```bash
# Place your service account key in the project root
cp /path/to/your-service-account.json ./sa_di_airflow.json
```

#### 3. Start Airflow

```bash
# Start all services (one command!)
docker-compose up -d

# Wait 60-90 seconds for initialization
```

#### 4. Access Airflow UI

Open browser: **http://localhost:8080**

**Login credentials:**
- Username: `admin`
- Password: `admin`

You should see 2 DAGs:
- `simple_demo_pipeline`
- `weather_data_pipeline`

### Stop Airflow

```bash
# Stop services (keeps data)
docker-compose down

# Stop and remove all data (fresh start)
docker-compose down -v
```

### Useful Docker Commands

```bash
# View logs (all services)
docker-compose logs -f

# View specific service logs
docker-compose logs -f airflow-scheduler
docker-compose logs -f airflow-webserver

# Check service status
docker-compose ps

# Restart a service
docker-compose restart airflow-scheduler

# Execute commands in container
docker-compose exec airflow-webserver bash

# Rebuild after code changes
docker-compose up -d --build
```

## 🎯 Why Docker?

- ✅ **One-command setup** - No manual Airflow initialization
- ✅ **Production-ready** - Uses PostgreSQL database
- ✅ **Consistent** - Same environment everywhere
- ✅ **Isolated** - No conflicts with your system
- ✅ **Easy cleanup** - `docker-compose down -v`
- ✅ **Includes DBT** - All dependencies pre-installed

## 📊 Available DAGs

### 1. Simple Demo Pipeline (`simple_demo_dag.py`)

Perfect for initial testing without BigQuery setup.

**Features:**
- ✅ Mock data extraction
- ✅ Simple transformations
- ✅ Console logging
- ✅ No external dependencies

**Use case:** Quick demo, learning Airflow basics

**How to run:**
1. Open Airflow UI: http://localhost:8080
2. Find `simple_demo_pipeline`
3. Click play button ▶️ to trigger
4. Watch tasks execute in real-time

### 2. Weather Data Pipeline (`weather_pipeline_dag.py`)

Complete production-ready pipeline with BigQuery and DBT.

**Features:**
- 🌤️ Weather data extraction (API with mock fallback)
- 📊 BigQuery raw dataset loading
- 🎨 DBT transformations (4 layers)
- ✅ Data quality checks
- 📈 Monitoring and alerts

**Schedule:** Every 6 hours (can be triggered manually)

**Pipeline Flow:**
```
Extract → Validate → Load to raw.weather_data → 
DBT (staging → intermediate → analytics) → Quality Checks → Summary
```

**DBT Models Created:**
- `staging.stg_weather_observations` - Cleaned data
- `intermediate.int_weather_metrics` - Metrics & categories
- `analytics.fct_weather_current` - Current weather facts
- `analytics.fct_weather_history` - Historical facts
- `analytics.agg_weather_daily` - Daily aggregates
- `analytics.agg_city_summary` - City summaries

**How to run:**
1. Ensure BigQuery credentials are configured
2. Open Airflow UI: http://localhost:8080
3. Find `weather_data_pipeline`
4. Click play button ▶️ to trigger
5. Monitor DBT tasks in the pipeline

## 🏗️ Architecture Overview

### Data Flow

```
┌─────────────────────────────────────────┐
│  Weather API / CSV Files                │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Python Extractors                      │
│  (WeatherExtractor, CSVExtractor)       │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  BigQuery: raw.weather_data             │
│  (Untransformed landing zone)           │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  DBT Transformations                    │
│  staging → intermediate → analytics     │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Analytics Tables                       │
│  (fct_*, agg_*)                         │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Dashboards & Reports                   │
└─────────────────────────────────────────┘
```

### BigQuery Datasets

| Dataset | Purpose | Owner | Example Tables |
|---------|---------|-------|----------------|
| `raw` | Landing zone | Airflow | `weather_data` |
| `staging` | Cleaned data | DBT | `stg_weather_observations` |
| `intermediate` | Business logic | DBT | `int_weather_metrics` |
| `analytics` | Analytics-ready | DBT | `fct_weather_current`, `agg_weather_daily` |

For detailed architecture explanation, see [DATASET_ARCHITECTURE.md](DATASET_ARCHITECTURE.md)

## 🔧 Components

### Data Extractors (`src/extractors/`)

**WeatherExtractor** - Extracts weather data from OpenWeatherMap API
- Automatic retry logic
- Mock data mode (works without API key)
- Metadata tracking
- Multiple output formats

**CSVExtractor** - Loads data from CSV files
- Multi-file support
- Custom delimiters
- Encoding options

**BaseExtractor** - Parent class for all extractors
- Validation framework
- Metadata management
- File saving utilities

### Data Loaders (`src/loaders/`)

**BigQueryLoader** - Loads data to Google BigQuery
- Auto dataset creation
- Partitioning and clustering
- Schema inference
- Multiple write modes

### DBT Models (`dbt_project/models/`)

**Staging** - Clean and standardize raw data
- Unit conversions (Celsius ↔ Fahrenheit)
- Standardized column names
- Data quality filters

**Intermediate** - Business logic and derived metrics
- Temperature categories
- Comfort scores
- Wind categorization

**Marts** - Analytics-ready tables
- Current weather facts
- Historical data (incremental)
- Daily aggregates
- City summaries

## 🧪 Testing the Pipeline

### Test Individual Components

```bash
# Test weather extractor
docker-compose exec airflow-webserver python -m extractors.weather_extractor

# Test BigQuery loader (requires credentials)
docker-compose exec airflow-webserver python -m loaders.bigquery_loader
```

### Test Airflow DAGs

```bash
# Validate DAG syntax
docker-compose exec airflow-webserver python /opt/airflow/dags/dags/simple_demo_dag.py

# List all DAGs
docker-compose exec airflow-webserver airflow dags list

# Test specific task
docker-compose exec airflow-webserver airflow tasks test simple_demo_pipeline extract 2024-01-01
```

### Test DBT Models

```bash
# Install DBT dependencies
docker-compose exec airflow-webserver bash -c "cd /opt/airflow/dbt_project && dbt deps"

# Test DBT connection
docker-compose exec airflow-webserver bash -c "cd /opt/airflow/dbt_project && dbt debug"

# Compile DBT models
docker-compose exec airflow-webserver bash -c "cd /opt/airflow/dbt_project && dbt compile"

# Run DBT models
docker-compose exec airflow-webserver bash -c "cd /opt/airflow/dbt_project && dbt run"

# Run DBT tests
docker-compose exec airflow-webserver bash -c "cd /opt/airflow/dbt_project && dbt test"
```

## 🎓 For Demo Presentations

This project is perfect for demonstrating modern data engineering concepts.

**Recommended Demo Flow:**

1. **Architecture Overview** (5 min)
   - Show the data flow diagram
   - Explain raw → staging → intermediate → analytics
   - Discuss why each layer exists

2. **Live Pipeline Demo** (15 min)
   - Start Docker: `docker-compose up -d`
   - Open Airflow UI: http://localhost:8080
   - Trigger `simple_demo_pipeline` (no dependencies)
   - Show real-time task execution
   - View logs for each task

3. **Production Pipeline** (10 min)
   - Show `weather_data_pipeline` structure
   - Explain DBT integration
   - Demonstrate data quality checks
   - Show BigQuery datasets (if available)

4. **Code Walkthrough** (10 min)
   - Show an extractor (`weather_extractor.py`)
   - Show a DBT model (`stg_weather_observations.sql`)
   - Explain transformations and business logic

5. **Best Practices Discussion** (10 min)
   - Separation of concerns (EL vs T)
   - Data quality testing
   - Version control for data
   - Production deployment

For detailed demo guide, see [COMPLETE_DEMO_GUIDE.md](COMPLETE_DEMO_GUIDE.md)

## 📚 Documentation

- **README.md** (this file) - Overview and quick start
- **COMPLETE_DEMO_GUIDE.md** - Full demo presentation guide
- **DATASET_ARCHITECTURE.md** - Detailed architecture explanation
- **dbt_project/README.md** - DBT models documentation
- **dbt_project/DBT_SETUP.md** - DBT setup and usage

## 🛠️ Customization

### Add a New Extractor

```python
# src/extractors/my_extractor.py
from extractors.base_extractor import BaseExtractor

class MyExtractor(BaseExtractor):
    def extract(self):
        # Your extraction logic
        df = pd.DataFrame(your_data)
        return df
```

### Add New DBT Model

```sql
-- dbt_project/models/staging/stg_my_data.sql
{{ config(materialized='view') }}

SELECT
    id,
    name,
    CURRENT_TIMESTAMP() as loaded_at
FROM {{ source('raw', 'my_data') }}
```

### Modify Pipeline Schedule

```python
# In DAG definition
dag = DAG(
    'my_pipeline',
    schedule_interval='@daily',  # or '0 0 * * *'
    catchup=False,
)
```

## 🔍 Troubleshooting

### Docker Issues

**Services won't start**
```bash
# Check Docker is running
docker info

# Check logs
docker-compose logs

# Fresh start
docker-compose down -v
docker-compose up -d
```

**Port 8080 already in use**
```bash
# Find what's using the port
lsof -i :8080

# Kill the process or change port in docker-compose.yml
ports:
  - "8081:8080"  # Use 8081 instead
```

### Airflow Issues

**DAGs not appearing**
```bash
# Check DAG syntax
docker-compose exec airflow-webserver python /opt/airflow/dags/dags/your_dag.py

# Check scheduler logs
docker-compose logs airflow-scheduler

# Restart scheduler
docker-compose restart airflow-scheduler
```

**Import errors in DAGs**
```bash
# Rebuild containers
docker-compose up -d --build

# Check Python path
docker-compose exec airflow-webserver python -c "import sys; print(sys.path)"
```

### BigQuery Issues

**Authentication errors**
```bash
# Verify credentials file exists
ls -la ./sa_di_airflow.json

# Check it's mounted in container
docker-compose exec airflow-webserver ls -la /opt/airflow/sa_di_airflow.json

# Verify environment variable
docker-compose exec airflow-webserver printenv GOOGLE_APPLICATION_CREDENTIALS
```

**Permission errors**
- Ensure service account has these roles:
  - BigQuery Data Editor
  - BigQuery Job User
- Check GCP project ID is correct in `.env`

### DBT Issues

**DBT packages not installed**
```bash
# Install DBT dependencies
docker-compose exec airflow-webserver bash -c "cd /opt/airflow/dbt_project && dbt deps"
```

**DBT connection fails**
```bash
# Debug DBT connection
docker-compose exec airflow-webserver bash -c "cd /opt/airflow/dbt_project && dbt debug"
```

**Models won't compile**
```bash
# Check syntax
docker-compose exec airflow-webserver bash -c "cd /opt/airflow/dbt_project && dbt compile"

# View compiled SQL
cat dbt_project/target/compiled/weather_analytics/models/staging/stg_weather_observations.sql
```

## 📈 What's Included

✅ **Complete Data Pipeline**
- **Python Extractors**: Weather API + CSV with retry logic and mock mode
- **BigQuery Loader**: Automated partitioning and clustering
- **Airflow**: 2 production DAGs (simple demo + full pipeline)
- **DBT**: 6 models across 3 layers (staging → intermediate → analytics)
- **Data Quality**: Tests at every layer

✅ **Production-Ready Features**
- **Docker Compose**: One-command deployment
- **PostgreSQL**: Production database (not SQLite)
- **Environment Config**: `.env` file for all settings
- **Logging**: Comprehensive logging at every step
- **Error Handling**: Retry logic, graceful failures
- **Auto-Initialization**: DBT packages installed on startup

✅ **Best Practices Demonstrated**
- **Medallion Architecture**: raw → staging → intermediate → analytics (4 datasets)
- **Separation of Concerns**: EL (Airflow) vs T (DBT)
- **Modular Code**: Reusable extractors, loaders, transformations
- **Version Control**: All code and transformations in Git
- **Testing**: Unit tests, data quality tests, DBT tests
- **Documentation**: Comprehensive docs and in-code comments

✅ **DBT Project Included**
- **6 Models**: 1 staging, 1 intermediate, 4 marts (2 facts + 2 aggregates)
- **Incremental Loading**: `fct_weather_history` with incremental strategy
- **Data Quality Tests**: 15+ tests using dbt_utils and dbt_expectations
- **Partitioning**: All fact tables partitioned by date
- **Clustering**: Optimized for common query patterns
- **Documentation**: Auto-generated with lineage graphs

## 🚀 Extending the Project

### 1. Add More Data Sources

**Create Custom Extractors:**
```python
# src/extractors/stock_extractor.py
from extractors.base_extractor import BaseExtractor

class StockExtractor(BaseExtractor):
    def extract(self):
        # Fetch stock data from Yahoo Finance, Alpha Vantage, etc.
        return df
```

**Other ideas:**
- Database extractor (PostgreSQL, MySQL)
- REST API extractor (generic)
- File storage extractor (S3, GCS)
- Streaming data (Kafka consumer)

### 2. Enhance DBT Models

**Add More Transformations:**
- Time-series analysis models
- Forecasting/predictions using SQL ML
- Advanced aggregations (moving averages, percentiles)
- Custom business metrics

**Already Included:**
- ✅ 6 DBT models (staging → intermediate → marts)
- ✅ Data quality tests
- ✅ Incremental models (`fct_weather_history`)
- ✅ Partitioning and clustering

**What You Can Add:**
- Snapshots for historical tracking
- Custom macros for reusable logic
- More data quality tests
- DBT documentation site deployment

### 3. Implement Monitoring & Alerts

**Airflow Alerts:**
```python
# Add to DAG
default_args = {
    'email': ['data-team@company.com'],
    'email_on_failure': True,
    'email_on_retry': False,
}
```

**Data Quality:**
- Integrate Great Expectations
- Add DBT test alerts
- Create data quality dashboards
- Set up anomaly detection

**Monitoring Stack:**
- Prometheus + Grafana for metrics
- ELK stack for logs
- Custom Airflow sensors

### 4. CI/CD Pipeline

**GitHub Actions Example:**
```yaml
name: Data Pipeline CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Test DAGs
        run: |
          python -m pytest tests/
          python src/dags/weather_pipeline_dag.py
      - name: Test DBT
        run: |
          cd dbt_project
          dbt deps
          dbt compile
          dbt test
```

**What to Automate:**
- DAG syntax validation
- DBT model compilation
- Unit tests for extractors/loaders
- Integration tests
- Deployment to production

### 5. BI & Analytics Integration

**Connect to BI Tools:**
- **Looker/Tableau**: Connect to BigQuery analytics tables
- **Metabase**: Open-source alternative
- **Google Data Studio**: Free and integrated with BigQuery
- **Apache Superset**: Self-hosted option

**Sample Dashboards:**
- Real-time weather conditions
- Temperature trends over time
- City comparisons
- Comfort score heatmaps

### 6. Production Deployment

**Deploy to Cloud:**
- **Google Cloud Composer**: Managed Airflow
- **AWS MWAA**: Managed Airflow on AWS
- **Astronomer**: Airflow platform
- **Kubernetes**: Self-managed with Helm charts

**Infrastructure as Code:**
- Terraform for GCP resources
- Kubernetes manifests
- Helm charts for Airflow

### 7. Advanced Features

**Data Lineage:**
- DBT docs already provide lineage
- Add Apache Atlas for cross-tool lineage
- Implement data catalog

**Data Governance:**
- Tag PII/sensitive data
- Implement data retention policies
- Add audit logging
- Column-level security

**Performance Optimization:**
- Implement incremental loading for all extractors
- Add DBT incremental strategies
- Optimize BigQuery queries
- Add caching layers

## 📝 Resources

- [Apache Airflow Documentation](https://airflow.apache.org/docs/)
- [DBT Documentation](https://docs.getdbt.com/)
- [BigQuery Documentation](https://cloud.google.com/bigquery/docs)
- [OpenWeatherMap API](https://openweathermap.org/api)

## 🤝 Contributing

This is a demo project for educational purposes. Feel free to:
- Fork and modify
- Add new extractors
- Improve documentation
- Share feedback

## 📄 License

MIT License - Feel free to use for educational and commercial purposes.

## 👨‍💻 Author

Created for the "From Zero to Data Engineer" demo presentation.

---

**Happy Data Engineering! 🚀**

