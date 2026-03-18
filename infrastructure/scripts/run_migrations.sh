#!/bin/bash
# Run Alembic database migrations
# Usage: ./infrastructure/scripts/run_migrations.sh [--downgrade] [revision]

set -e

DIRECTION=${1:-upgrade}
REVISION=${2:-head}

echo "=== Running Migrations: $DIRECTION $REVISION ==="

cd backend
alembic -c migrations/alembic.ini $DIRECTION $REVISION

echo "✓ Migrations complete"

# Print current migration state
echo ""
echo "Current migration:"
alembic -c migrations/alembic.ini current
