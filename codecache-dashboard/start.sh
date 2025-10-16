#!/bin/bash

# CodeCache Dashboard Startup Script
# This script helps you get started quickly with the dashboard

echo "🚀 Starting CodeCache Dashboard..."
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p logs
mkdir -p backend/logs
echo "✅ Directories created"
echo ""

# Start the services
echo "🐳 Starting Docker containers..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are running
echo "🔍 Checking service status..."
if docker-compose ps | grep -q "Up"; then
    echo "✅ Services are running!"
    echo ""
    echo "🌐 Dashboard is available at: http://localhost:3000"
    echo "🔧 Backend API is available at: http://localhost:5000"
    echo "📊 Health check: http://localhost:5000/api/health"
    echo ""
    echo "📋 Useful commands:"
    echo "   View logs: docker-compose logs -f"
    echo "   Stop services: docker-compose down"
    echo "   Restart services: docker-compose restart"
    echo ""
    echo "🎉 CodeCache Dashboard is ready!"
else
    echo "❌ Services failed to start. Check logs with: docker-compose logs"
    exit 1
fi

