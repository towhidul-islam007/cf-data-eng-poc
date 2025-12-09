"""
Configuration module for the data pipeline.
Loads environment variables and provides configuration settings.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project Paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Create directories if they don't exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Google Cloud Configuration
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "your-project-id")
GCP_DATASET_ID = os.getenv("GCP_DATASET_ID", "data_pipeline_demo")
GCP_LOCATION = os.getenv("GCP_LOCATION", "US")
GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

# BigQuery Configuration
BQ_RAW_DATASET = os.getenv("BQ_RAW_DATASET", "raw")                # Raw landing zone from Airflow
BQ_STAGING_DATASET = os.getenv("BQ_STAGING_DATASET", "staging")    # DBT staging models  
BQ_INTERMEDIATE_DATASET = os.getenv("BQ_INTERMEDIATE_DATASET", "intermediate")  # DBT intermediate models
BQ_ANALYTICS_DATASET = os.getenv("BQ_ANALYTICS_DATASET", "analytics")  # DBT analytics marts

# API Configuration
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
WEATHER_API_BASE_URL = os.getenv("WEATHER_API_BASE_URL", "https://api.openweathermap.org/data/2.5")

# Sample Cities for Weather Data
CITIES = [
    {"name": "New York", "lat": 40.7128, "lon": -74.0060},
    {"name": "London", "lat": 51.5074, "lon": -0.1278},
    {"name": "Tokyo", "lat": 35.6762, "lon": 139.6503},
    {"name": "Sydney", "lat": -33.8688, "lon": 151.2093},
    {"name": "Paris", "lat": 48.8566, "lon": 2.3522},
]

# Data Pipeline Configuration
EXTRACTION_BATCH_SIZE = 100
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds

