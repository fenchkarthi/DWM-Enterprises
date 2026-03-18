# Production Deployment Guide

## Overview
Production deployments are **always manual**. Triggered via GitLab CI/CD pipeline
by clicking the `deploy_production` job after staging is validated.

## Environment
- **URL**: https://app.dwm.yourdomain.com
- **Trigger**: Manual button in GitLab pipeline (after `main` merge + staging validation)
- **Purpose**: Live system used by customers

## Pre-Deployment Checklist
- [ ] Staging deployment succeeded and is stable
- [ ] All QA tests passed on staging
- [ ] Database migration tested on staging (no data loss)
- [ ] Rollback plan confirmed
- [ ] Team lead approval obtained
- [ ] Deployment window communicated to users (if needed)

## Deployment Steps
1. Open GitLab CI/CD → Pipelines
2. Find the pipeline for the `main` commit you want to deploy
3. Click the ▶ button next to `deploy_production`
4. Monitor the job output
5. Verify health checks after completion

## Environment Variables (Production)
Set these in GitLab → Settings → CI/CD → Variables (Protected + Masked):

```
DATABASE_URL_PROD        ← PostgreSQL connection string (Azure)
JWT_SECRET_KEY_PROD      ← Different from staging, minimum 64 characters
PROD_SSH_KEY             ← SSH private key for production server
PROD_SERVER              ← user@prod-server-ip
AZURE_POSTGRESQL_HOST    ← Azure PostgreSQL host
AZURE_REDIS_URL          ← Azure Cache for Redis connection string
```

## Post-Deployment Verification
```bash
# Check all services health
curl https://app.dwm.yourdomain.com/health

# Check database migration applied
ssh $PROD_SERVER "docker exec dwm-core alembic current"

# Smoke test: login
curl -X POST https://app.dwm.yourdomain.com/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@demo.com","password":"Admin@123"}'
```

## Rollback Procedure
```bash
ssh $PROD_SERVER
cd /app/dwm-platform

# Pull specific previous version
IMAGE_TAG=<PREVIOUS_COMMIT_SHA>
docker-compose -f docker-compose.prod.yml pull
IMAGE_TAG=$IMAGE_TAG docker-compose -f docker-compose.prod.yml up -d
```

> **If migration needs rollback:**
> ```bash
> docker exec dwm-core alembic downgrade -1
> ```

## Monitoring
- Application logs: `docker-compose logs -f --tail=100`
- Azure Monitor: Check Application Insights dashboard
- Error alerts: Configured in GitLab → Operations → Alert Management
