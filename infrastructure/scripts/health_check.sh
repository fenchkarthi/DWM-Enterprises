#!/bin/bash
# Health check for all DWM Platform services
# Usage: ./infrastructure/scripts/health_check.sh [base-url]

BASE_URL=${1:-http://localhost}

SERVICES=(
    "8000:Gateway"
    "8001:Core"
    "8002:Standards"
    "8003:Operations"
    "8004:Governance"
)

echo "=== DWM Platform Health Check ==="
echo "Base URL: $BASE_URL"
echo ""

ALL_OK=true

for entry in "${SERVICES[@]}"; do
    PORT="${entry%%:*}"
    NAME="${entry##*:}"

    RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL:$PORT/health" 2>/dev/null || echo "000")

    if [ "$RESPONSE" == "200" ]; then
        echo "✓ $NAME (port $PORT) — OK"
    else
        echo "✗ $NAME (port $PORT) — HTTP $RESPONSE"
        ALL_OK=false
    fi
done

echo ""
if [ "$ALL_OK" == "true" ]; then
    echo "✅ All services healthy"
    exit 0
else
    echo "❌ One or more services are unhealthy"
    exit 1
fi
