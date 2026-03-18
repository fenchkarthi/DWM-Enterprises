#!/bin/bash
# Seed demo data for local development
# Usage: ./infrastructure/scripts/seed_data.sh [--reset]

set -e

if [ "$1" == "--reset" ]; then
    echo "⚠ Resetting demo data..."
    cd backend && python -m migrations.seed --reset && cd ..
else
    echo "=== Seeding Demo Data ==="
    cd backend && python -m migrations.seed && cd ..
fi

echo "✓ Demo data seeded"
echo ""
echo "Demo tenant: DWM Demo Org"
echo "Login: admin@demo.com / Admin@123"
