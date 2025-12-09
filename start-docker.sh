#!/bin/bash

# Quick start script for Docker Compose Airflow

set -e

echo "🐳 Starting Airflow with Docker Compose..."
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "Please start Docker Desktop and try again."
    exit 1
fi

echo "✅ Docker is running"

# Check if .env exists, if not create from example
if [ ! -f .env ]; then
    echo ""
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo "⚠️  Please edit .env file with your settings if needed"
fi

# Create required directories
echo ""
echo "📁 Creating directories..."
mkdir -p airflow/logs
mkdir -p airflow/plugins
mkdir -p airflow/config
mkdir -p data/raw
mkdir -p data/processed
mkdir -p src/dags
mkdir -p src/extractors
mkdir -p src/loaders
echo "✅ Directories created"

# Set proper permissions
echo ""
echo "🔐 Setting permissions..."
echo "AIRFLOW_UID=$(id -u)" >> .env
sudo chown -R $(id -u):0 airflow/logs data/ src/ 2>/dev/null || chown -R $(id -u):0 airflow/logs data/ src/
echo "✅ Permissions set"

# Start services
echo ""
echo "🚀 Starting Docker Compose services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to initialize (this may take 30-60 seconds)..."
sleep 10

# Check status
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "✅ Airflow is starting up!"
echo ""
echo "📍 Access the Airflow UI:"
echo "   URL: http://localhost:8080"
echo "   Username: admin"
echo "   Password: admin"
echo ""
echo "💡 Useful commands:"
echo "   View logs: docker-compose logs -f"
echo "   Stop: docker-compose down"
echo "   Restart: docker-compose restart"
echo ""
echo "⏱️  Please wait 30-60 seconds before accessing the UI for full initialization."

