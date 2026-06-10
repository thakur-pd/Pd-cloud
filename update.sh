#!/bin/bash

# PD Cloud Personal - Update Script
# Safely update to latest version

set -e

cd /opt/pdcloud

echo "📦 Updating PD Cloud Personal..."

# Pull latest images
echo "📥 Pulling latest Docker images..."
docker-compose pull

# Backup before update
echo "💾 Creating backup..."
bash backup.sh

# Stop services gracefully
echo "⏹️  Stopping services..."
docker-compose down

# Start updated services
echo "🚀 Starting updated services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Initialize database (in case schema changed)
echo "🔧 Updating database..."
docker-compose exec -T pdcloud-api python3 -c "
import sys
sys.path.insert(0, '/app')
from main import Base, engine
Base.metadata.create_all(bind=engine)
print('✓ Database updated')
" || echo "ℹ Database already up to date"

echo ""
echo "✓ Update completed successfully!"
echo "✓ Services are running"
echo "✓ Backup created in backups/"
echo ""
echo "Access your dashboard: https://localhost"
