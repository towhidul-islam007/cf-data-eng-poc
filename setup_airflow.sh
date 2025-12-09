#!/bin/bash

# Setup script for Airflow initialization
# This script helps set up Airflow for the first time

set -e

echo "🚀 Setting up Airflow for the demo pipeline..."
echo ""

# Set Airflow home to current directory
export AIRFLOW_HOME=$(pwd)/airflow
echo "✅ AIRFLOW_HOME set to: $AIRFLOW_HOME"

# Create necessary directories
mkdir -p $AIRFLOW_HOME/dags
mkdir -p $AIRFLOW_HOME/logs
mkdir -p $AIRFLOW_HOME/plugins
mkdir -p data/raw
mkdir -p data/processed

echo "✅ Created Airflow directories"

# Initialize Airflow database
echo ""
echo "📦 Initializing Airflow database..."
airflow db init

# Create symbolic link to dags folder
ln -sf $(pwd)/src/* $AIRFLOW_HOME/dags/
echo "✅ Linked DAG files to Airflow"

# Create admin user
echo ""
echo "👤 Creating admin user..."
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com \
    --password admin

echo ""
echo "✅ Airflow setup complete!"
echo ""
echo "Next steps:"
echo "1. Start the webserver: airflow webserver --port 8080"
echo "2. In a new terminal, start the scheduler: airflow scheduler"
echo "3. Access the UI at: http://localhost:8080"
echo "4. Login with username: admin, password: admin"
echo ""
echo "Happy data engineering! 🎉"

