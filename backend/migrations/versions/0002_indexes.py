"""indexes

Revision ID: 0002
Revises: 0001
Create Date: 2026-03-16 12:05:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Partial indexes for active records
    op.execute(
        "CREATE INDEX ix_org_unit_active ON organization_unit(tenant_id, org_unit_id) WHERE active_flag = true;"
    )
    op.execute(
        "CREATE INDEX ix_position_active ON position(tenant_id, position_id) WHERE active_flag = true;"
    )
    op.execute(
        "CREATE INDEX ix_person_active ON person(tenant_id, person_id) WHERE active_flag = true;"
    )

def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_org_unit_active;")
    op.execute("DROP INDEX IF EXISTS ix_position_active;")
    op.execute("DROP INDEX IF EXISTS ix_person_active;")
