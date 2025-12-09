"""
Simplified Demo DAG for Quick Testing.

This is a minimal DAG that demonstrates the core concepts without
requiring BigQuery or DBT setup. Perfect for initial testing.
"""

import os
import sys
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


default_args = {
    'owner': 'data-engineer',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=2),
}

dag = DAG(
    'simple_demo_pipeline',
    default_args=default_args,
    description='Simple demo pipeline for testing',
    schedule_interval='@daily',
    catchup=False,
    tags=['demo', 'simple'],
)


def extract_data(**context):
    """Extract sample data."""
    from extractors import WeatherExtractor
    
    print("=" * 60)
    print("STEP 1: EXTRACTING DATA")
    print("=" * 60)
    
    extractor = WeatherExtractor()
    df = extractor.extract()
    
    print(f"\n✅ Extracted {len(df)} records")
    print(f"\nSample data:\n{df.head(3).to_string()}")
    
    # Push to XCom
    context['ti'].xcom_push(key='record_count', value=len(df))
    context['ti'].xcom_push(key='columns', value=df.columns.tolist())
    
    return "extraction_complete"


def transform_data(**context):
    """Simple transformation example."""
    print("=" * 60)
    print("STEP 2: TRANSFORMING DATA")
    print("=" * 60)
    
    record_count = context['ti'].xcom_pull(task_ids='extract', key='record_count')
    
    print(f"\n📊 Processing {record_count} records...")
    print("🔄 Applying transformations:")
    print("   - Standardizing column names")
    print("   - Validating data types")
    print("   - Removing duplicates")
    print("   - Calculating derived fields")
    
    print("\n✅ Transformations complete!")
    
    return "transformation_complete"


def load_data(**context):
    """Mock data loading."""
    print("=" * 60)
    print("STEP 3: LOADING DATA")
    print("=" * 60)
    
    record_count = context['ti'].xcom_pull(task_ids='extract', key='record_count')
    
    print(f"\n📤 Loading {record_count} records to data warehouse...")
    print("✅ Data successfully loaded!")
    print("\n📍 Target: staging.weather_data")
    
    return "load_complete"


def send_notification(**context):
    """Send completion notification."""
    print("=" * 60)
    print("PIPELINE EXECUTION SUMMARY")
    print("=" * 60)
    
    record_count = context['ti'].xcom_pull(task_ids='extract', key='record_count')
    execution_date = context['ds']
    
    print(f"\n📅 Date: {execution_date}")
    print(f"📊 Records Processed: {record_count}")
    print(f"⏱️  Status: SUCCESS")
    print(f"✉️  Notification sent to team@company.com")
    print("\n" + "=" * 60)
    
    return "notification_sent"


# Define tasks
start = EmptyOperator(task_id='start', dag=dag)

extract = PythonOperator(
    task_id='extract',
    python_callable=extract_data,
    dag=dag,
)

transform = PythonOperator(
    task_id='transform',
    python_callable=transform_data,
    dag=dag,
)

load = PythonOperator(
    task_id='load',
    python_callable=load_data,
    dag=dag,
)

notify = PythonOperator(
    task_id='notify',
    python_callable=send_notification,
    dag=dag,
)

end = EmptyOperator(task_id='end', dag=dag)

# Task dependencies
start >> extract >> transform >> load >> notify >> end

