"""rls_policies

Revision ID: 0003
Revises: 0002
Create Date: 2026-03-16 12:10:00.000000

"""
from alembic import op

revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None

def upgrade() -> None:
    tables = [
        "organization_unit", "position", "user_account", "person", "assignment"
        # In a full implementation, this list would include all tenant-aware tables
    ]
    
    for table in tables:
        # Enable RLS
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;")
        # Create policy
        op.execute(f"""
            CREATE POLICY tenant_isolation_policy ON {table}
            USING (tenant_id = nullif(current_setting('app.tenant_id', true), '')::uuid);
        """)

def downgrade() -> None:
    tables = [
        "organization_unit", "position", "user_account", "person", "assignment"
    ]
    for table in tables:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_policy ON {table};")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY;")
