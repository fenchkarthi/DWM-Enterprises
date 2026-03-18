#!/bin/bash
# One command to set up local development environment
# Usage: ./infrastructure/scripts/setup_local.sh

set -e

echo "=== DWM Platform — Local Setup ==="

# Check dependencies
command -v docker >/dev/null 2>&1 || { echo "❌ Docker required. Install Docker Desktop."; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "❌ Python 3.12+ required."; exit 1; }
command -v node >/dev/null 2>&1 || { echo "❌ Node.js 20+ required."; exit 1; }

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1-2)
echo "✓ Docker: $(docker --version | cut -d' ' -f3)"
echo "✓ Python: $PYTHON_VERSION"
echo "✓ Node: $(node --version)"

# Copy env files
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ Created .env — edit with your values if needed"
else
    echo "ℹ .env already exists, skipping copy"
fi

if [ ! -f frontend/.env.local ]; then
    cp frontend/.env.example frontend/.env.local
    echo "✓ Created frontend/.env.local"
fi

# Install Python shared library
echo ""
echo "Installing backend dependencies..."
cd backend && pip install -e shared/ -q && cd ..
echo "✓ Installed dwm_shared"

# Install frontend dependencies
echo ""
echo "Installing frontend dependencies..."
cd frontend && npm install --silent && cd ..
echo "✓ Frontend dependencies installed"

# Start PostgreSQL + Redis
echo ""
echo "Starting PostgreSQL + Redis..."
docker-compose -f infrastructure/docker/docker-compose.yml up postgres redis -d
echo "Waiting for PostgreSQL to be ready..."
sleep 5

# Wait for PostgreSQL
MAX_RETRIES=10
RETRY=0
until docker-compose -f infrastructure/docker/docker-compose.yml exec -T postgres pg_isready -U dwm_user -d dwm_db >/dev/null 2>&1; do
    RETRY=$((RETRY+1))
    if [ $RETRY -eq $MAX_RETRIES ]; then
        echo "❌ PostgreSQL failed to start"
        exit 1
    fi
    echo "Waiting... ($RETRY/$MAX_RETRIES)"
    sleep 2
done
echo "✓ PostgreSQL ready"

echo ""
echo "=== Setup Complete! ==="
echo ""
echo "  Start backend:  make dev-backend"
echo "  Start frontend: make dev-frontend"
echo "  Start all:      make dev"
echo ""
echo "  Default login: admin@demo.com / Admin@123"
echo ""
echo "  Run migrations:  make migrate"
echo "  Seed demo data:  make seed"
echo "  Run tests:       make test"
