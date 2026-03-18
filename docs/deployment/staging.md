# Staging Deployment Guide

## Overview
Staging is automatically deployed when code merges to `main` via the GitLab CI/CD pipeline.

## Environment
- **URL**: https://staging.dwm.yourdomain.com
- **Trigger**: Automatic on `main` branch merge
- **Purpose**: Pre-production validation

## Environment Variables (Staging)
Set these in GitLab → Settings → CI/CD → Variables:

```
DATABASE_URL_STAGING     ← PostgreSQL connection string
JWT_SECRET_KEY_STAGING   ← Minimum 64 characters
STAGING_SSH_KEY          ← SSH private key for staging server
STAGING_SERVER           ← user@staging-server-ip
DOCKER_REGISTRY          ← Auto-set from $CI_REGISTRY
```

## Deployment Process (Automated)
1. Developer merges MR to `main`
2. CI/CD runs: validate → test → build → deploy_staging
3. Pipeline pulls latest Docker images
4. Runs Alembic migrations (`alembic upgrade head`)
5. Rolling restart of each service
6. Frontend updated last

## Manual Deployment (if needed)
```bash
ssh $STAGING_SERVER
cd /app/dwm-platform
docker-compose -f docker-compose.prod.yml pull
docker-compose -f docker-compose.prod.yml run --rm core alembic upgrade head
docker-compose -f docker-compose.prod.yml up -d
```

## Health Check
After deployment, verify all services are healthy:
```bash
for port in 8000 8001 8002 8003 8004; do
  curl -s https://staging.dwm.yourdomain.com/api/$port/health
done
```

## Rollback
```bash
docker-compose -f docker-compose.prod.yml up -d --scale core=0
docker pull $DOCKER_REGISTRY/core-service:PREVIOUS_SHA
docker-compose -f docker-compose.prod.yml up -d
```
