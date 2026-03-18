"""
DWM Shared Library
==================
Shared code for all DWM Platform microservices.

Sub-packages:
  db/        - Database session, base model, engine factory
  models/    - SQLAlchemy ORM models (all services)
  schemas/   - Pydantic schemas: common, enums, pagination
  auth/      - JWT validation, get_current_user dependency
  events/    - Domain event outbox publisher, event types
  utils/     - Logging, error handling, misc utilities
"""
