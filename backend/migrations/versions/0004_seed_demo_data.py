"""seed_demo_data

Revision ID: 0004
Revises: 0003
Create Date: 2026-03-16 12:15:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid
import datetime

revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None

def upgrade() -> None:
    tenant_id = uuid.UUID('11111111-1111-1111-1111-111111111111')
    org_id = uuid.uuid4()
    pos_id = uuid.uuid4()
    person_id = uuid.uuid4()
    user_id = uuid.uuid4()
    now = datetime.datetime.utcnow()
    date_now = now.date()

    op.execute(f"SET LOCAL app.tenant_id = '{tenant_id}';")

    op.execute(f"""
        INSERT INTO organization_unit (org_unit_id, code, name, type, tenant_id, created_at, updated_at, active_flag, version_no)
        VALUES ('{org_id}', 'GLOBAL', 'Global HQ', 'GLOBAL', '{tenant_id}', '{now}', '{now}', true, 1)
    """)

    op.execute(f"""
        INSERT INTO position (position_id, code, name, scope_type, org_unit_id, tenant_id, created_at, updated_at, active_flag, version_no)
        VALUES ('{pos_id}', 'CEO', 'Chief Executive Officer', 'LOCAL', '{org_id}', '{tenant_id}', '{now}', '{now}', true, 1)
    """)

    op.execute(f"""
        INSERT INTO person (person_id, employee_code, full_name, email, employment_type, home_org_unit_id, status, tenant_id, created_at, updated_at, active_flag, version_no)
        VALUES ('{person_id}', 'EMP001', 'Admin Person', 'admin@dwm.local', 'EMPLOYEE', '{org_id}', 'ACTIVE', '{tenant_id}', '{now}', '{now}', true, 1)
    """)

    op.execute(f"""
        INSERT INTO assignment (assignment_id, person_id, position_id, assignment_type, primary_flag, effective_from, status, tenant_id, created_at, updated_at, active_flag, version_no)
        VALUES ('{uuid.uuid4()}', '{person_id}', '{pos_id}', 'PRIMARY', true, '{date_now}', 'ACTIVE', '{tenant_id}', '{now}', '{now}', true, 1)
    """)
    
    bcrypt_hash = "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjIQG8.U5O"
    
    op.execute(f"""
        INSERT INTO user_account (user_account_id, username, email, password_hash, role, position_id, status, tenant_id, created_at, updated_at, active_flag, version_no)
        VALUES ('{user_id}', 'admin', 'admin@dwm.local', '{bcrypt_hash}', 'PLATFORM_ADMIN', '{pos_id}', 'ACTIVE', '{tenant_id}', '{now}', '{now}', true, 1)
    """)

def downgrade() -> None:
    tenant_id = '11111111-1111-1111-1111-111111111111'
    op.execute(f"SET LOCAL app.tenant_id = '{tenant_id}';")
    op.execute(f"DELETE FROM user_account WHERE tenant_id = '{tenant_id}';")
    op.execute(f"DELETE FROM assignment WHERE tenant_id = '{tenant_id}';")
    op.execute(f"DELETE FROM person WHERE tenant_id = '{tenant_id}';")
    op.execute(f"DELETE FROM position WHERE tenant_id = '{tenant_id}';")
    op.execute(f"DELETE FROM organization_unit WHERE tenant_id = '{tenant_id}';")
